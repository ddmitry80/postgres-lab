[Задачник](../README.md) / [Модуль 06](README.md)

# 06-10. Сборка Point-in-Time признаков кредитного скоринга без утечки данных из будущего

**Уровень:** `Medium+`

Команда кредитного скоринга банка собирает историческую обучающую выборку по поданным заявкам на кредит из таблицы `loan_applications`: номер заявки `app_id`, идентификатор заемщика `client_id`, точный момент подачи заявки `applied_at` и запрошенная сумма в рублях `requested_rub`.

К каждой заявке нужно подтянуть два признака строго по состоянию хранилища на секунду `applied_at`, чтобы исключить утечку сведений из будущего:

1. Внешние отчеты бюро кредитных историй лежат в таблице `bureau_credit_reports`: идентификатор записи `report_id`, клиент `client_id`, отчетная дата периода `report_period`, фактическое время загрузки файла в хранилище `ingested_at` и показатель долговой нагрузки `pti_pct`. Бюро присылает выгрузки с транспортной задержкой, а иногда досылает ретроспективные корректировки за тот же или более старый `report_period` с новым временем `ingested_at`. Для заявки, поданной в момент `applied_at`, разрешено рассматривать только те записи клиента, которые уже физически загрузились в хранилище не позже подачи заявки (`ingested_at <= applied_at`). Среди доступных к этому моменту записей выбирается строка с самой свежей отчетной датой `report_period`; если за этот `report_period` к моменту `applied_at` уже загружено несколько версий, берется запись с наибольшим `ingested_at`, а при полном совпадении времени загрузки - с наибольшим `report_id`.
2. Внутренний зарплатный грейд клиента хранится в SCD2-таблице `payroll_grade_scd2`: идентификатор версии `ver_id`, клиент `client_id`, код доходного сегмента `income_band` и полуоткрытый интервал действия `[valid_from, valid_to)`, где `valid_to IS NULL` означает открытую текущую версию, а интервалы одного клиента не пересекаются. Для заявки берется значение `income_band`, действовавшее в момент `applied_at`.

Все заявки из `loan_applications` обязаны остаться в итоговой выборке. Если на момент `applied_at` для клиента еще не существовало подходящего отчета бюро или действующего зарплатного грейда, в соответствующих колонках выводится `NULL`.

Для каждой заявки выведите:

- `app_id` - идентификатор кредитной заявки;
- `client_id` - идентификатор клиента;
- `applied_at` - момент подачи заявки;
- `income_band` - зарплатный грейд клиента на момент `applied_at` (или `NULL`);
- `bureau_period` - выбранная отчетная дата `report_period` из доступных отчетов бюро (или `NULL`);
- `pti_pct` - показатель долговой нагрузки `pti_pct` из выбранного отчета бюро (или `NULL`).

Отсортируйте результат по возрастанию `app_id`.

```sql
DROP TABLE IF EXISTS loan_applications CASCADE;
DROP TABLE IF EXISTS bureau_credit_reports CASCADE;
DROP TABLE IF EXISTS payroll_grade_scd2 CASCADE;

CREATE TABLE loan_applications (
    app_id        INT PRIMARY KEY,
    client_id     INT NOT NULL,
    applied_at    TIMESTAMP NOT NULL,
    requested_rub BIGINT NOT NULL
);

CREATE TABLE bureau_credit_reports (
    report_id     INT PRIMARY KEY,
    client_id     INT NOT NULL,
    report_period DATE NOT NULL,
    ingested_at   TIMESTAMP NOT NULL,
    pti_pct       NUMERIC(5,2) NOT NULL
);

CREATE TABLE payroll_grade_scd2 (
    ver_id      INT PRIMARY KEY,
    client_id   INT NOT NULL,
    income_band VARCHAR(16) NOT NULL,
    valid_from  TIMESTAMP NOT NULL,
    valid_to    TIMESTAMP,
    CHECK (valid_to IS NULL OR valid_to > valid_from)
);

INSERT INTO loan_applications (app_id, client_id, applied_at, requested_rub)
VALUES
    (101, 10, '2026-04-02 10:00:00',  850000),
    (102, 10, '2026-04-05 15:30:00', 1200000),
    (103, 20, '2026-04-10 09:00:00',  500000),
    (104, 30, '2026-04-12 18:20:00',  300000),
    (105, 40, '2026-04-14 11:00:00',  950000);

INSERT INTO bureau_credit_reports
    (report_id, client_id, report_period, ingested_at, pti_pct)
VALUES
    (1, 10, '2026-01-31', '2026-02-03 09:00:00', 38.50),
    (2, 10, '2026-02-28', '2026-03-04 11:00:00', 41.20),
    (3, 10, '2026-02-28', '2026-03-18 16:40:00', 36.80),
    (4, 10, '2026-01-31', '2026-03-25 14:15:00', 35.00),
    (5, 10, '2026-03-31', '2026-04-04 12:00:00', 29.40),
    (6, 20, '2026-03-31', '2026-04-10 09:00:00', 48.10),
    (7, 20, '2026-03-31', '2026-04-10 09:00:00', 46.50),
    (8, 40, '2026-03-31', '2026-04-14 11:05:00', 22.00);

INSERT INTO payroll_grade_scd2
    (ver_id, client_id, income_band, valid_from, valid_to)
VALUES
    (1, 10, 'MIDDLE', '2025-10-01 00:00:00', '2026-04-02 10:00:00'),
    (2, 10, 'SENIOR', '2026-04-02 10:00:00', NULL),
    (3, 20, 'JUNIOR', '2026-04-15 00:00:00', NULL),
    (4, 40, 'LEAD',   '2026-01-10 00:00:00', '2026-05-01 00:00:00');
```

**Ожидаемый результат:**

```text
 app_id | client_id |     applied_at      | income_band | bureau_period | pti_pct
--------+-----------+---------------------+-------------+---------------+---------
    101 |        10 | 2026-04-02 10:00:00 | SENIOR      | 2026-02-28    |   36.80
    102 |        10 | 2026-04-05 15:30:00 | SENIOR      | 2026-03-31    |   29.40
    103 |        20 | 2026-04-10 09:00:00 | NULL        | 2026-03-31    |   46.50
    104 |        30 | 2026-04-12 18:20:00 | NULL        | NULL          |    NULL
    105 |        40 | 2026-04-14 11:00:00 | LEAD        | NULL          |    NULL
```

---

[<- 06-09](06-09-pro-rata-daily-billing-across-scd2-changes.md) | [Оглавление модуля](README.md) | [06-11 ->](06-11-scd2-compaction-collapse-redundant-versions.md)

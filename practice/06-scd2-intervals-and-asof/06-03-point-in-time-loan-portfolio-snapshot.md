[Задачник](../README.md) / [Модуль 06](README.md)

# 06-03. Исторические срезы кредитного портфеля на конец отчетных месяцев

**Уровень:** `Medium-`

Команда банковской риск-отчетности готовит помесячную динамику действующего кредитного портфеля на фиксированные контрольные даты. Календарь отчетных дат хранится в таблице `report_month_ends` (поле `snapshot_date`).

История изменений кредитных договоров ведется в таблице `loan_portfolio_scd2`: идентификатор версии `version_id`, номер кредитного договора `loan_id`, статус `loan_status` (`'ACTIVE'`, `'OVERDUE'` или `'CLOSED'`), остаток основного долга в рублях `principal_rub` и границы действия версии `valid_from` и `valid_to`. Интервалы полуоткрытые `[valid_from, valid_to)`: версия действует начиная с даты `valid_from` включительно и перестает действовать в день `valid_to` (у текущей открытой версии `valid_to` равен `NULL`).

На каждую дату `snapshot_date` из `report_month_ends` отберите версии договоров, которые действовали в этот календарный день. В открытый кредитный портфель включаются только договоры в статусах `'ACTIVE'` (обслуживается в графике) и `'OVERDUE'` (вышел на просрочку); погашенные договоры со статусом `'CLOSED'` из портфеля исключаются. Если на какую-либо отчетную дату (например, до выдачи первого кредита) открытых договоров еще не существовало, сама дата `snapshot_date` обязательно сохраняется в отчете с нулевыми показателями.

Для каждой даты `snapshot_date` выведите:
- `snapshot_date` - контрольную отчетную дату;
- `open_loans_cnt` - общее число открытых договоров в статусах `'ACTIVE'` и `'OVERDUE'`;
- `overdue_loans_cnt` - число просроченных договоров в статусе `'OVERDUE'`;
- `portfolio_rub` - суммарный остаток основного долга `principal_rub` по открытым договорам `'ACTIVE'` и `'OVERDUE'` (`0`, если открытых договоров на дату нет).

Отсортируйте результат по возрастанию `snapshot_date`.

```sql
DROP TABLE IF EXISTS loan_portfolio_scd2, report_month_ends CASCADE;

CREATE TABLE report_month_ends (
    snapshot_date DATE PRIMARY KEY
);

CREATE TABLE loan_portfolio_scd2 (
    version_id    INT PRIMARY KEY,
    loan_id       INT NOT NULL,
    loan_status   VARCHAR(16) NOT NULL,
    principal_rub BIGINT NOT NULL,
    valid_from    DATE NOT NULL,
    valid_to      DATE
);

INSERT INTO report_month_ends (snapshot_date) VALUES
    ('2026-01-31'),
    ('2026-02-28'),
    ('2026-03-31'),
    ('2026-04-30');

INSERT INTO loan_portfolio_scd2
    (version_id, loan_id, loan_status, principal_rub, valid_from, valid_to)
VALUES
    (1, 1001, 'ACTIVE',  500000, '2026-02-05', '2026-02-28'),
    (2, 1001, 'OVERDUE', 450000, '2026-02-28', '2026-04-10'),
    (3, 1001, 'CLOSED',       0, '2026-04-10', NULL),
    (4, 1002, 'ACTIVE',  800000, '2026-02-12', '2026-03-20'),
    (5, 1002, 'CLOSED',       0, '2026-03-20', NULL),
    (6, 1003, 'ACTIVE',  600000, '2026-03-01', '2026-03-31'),
    (7, 1003, 'ACTIVE',  520000, '2026-03-31', NULL),
    (8, 1004, 'ACTIVE',  520000, '2026-03-10', '2026-04-15'),
    (9, 1004, 'OVERDUE', 520000, '2026-04-15', NULL);
```

**Ожидаемый результат:**

```text
 snapshot_date | open_loans_cnt | overdue_loans_cnt | portfolio_rub
---------------+----------------+-------------------+---------------
 2026-01-31    |              0 |                 0 |             0
 2026-02-28    |              2 |                 1 |       1250000
 2026-03-31    |              3 |                 1 |       1490000
 2026-04-30    |              2 |                 1 |       1040000
```

---

[<- 06-02](06-02-build-tariff-scd2-from-changelog.md) | [Оглавление модуля](README.md) | [06-04 ->](06-04-fx-asof-customs-declarations.md)

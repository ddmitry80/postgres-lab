[Задачник](../README.md) / [Модуль 01](README.md)

# 01-08. Сетка ежемесячной выручки открытых филиалов без пропусков

**Уровень:** `Medium`

Финансовый дашборд строит помесячную динамику продаж региональной сети и падает с ошибкой графика, если у какого-то филиала пропущен месяц без сделок. Календарная ось отчета задана таблицей `report_months` (поле `month_start` всегда хранит первое число месяца), список подразделений лежит в `branches`, а подписанные корпоративные договоры - в `b2b_contracts`.

Сформируйте плотную сетку по каждой паре открытого филиала (`is_open = true`) и месяца из `report_months`. Закрытые филиалы (`is_open = false`) в отчет не входят, даже если в базе остались их прошлые контракты. Для каждой ячейки сетки посчитайте количество договоров `contracts_cnt`, дата подписания `signed_date` которых попадает в соответствующий календарный месяц, и их общую сумму `revenue_sum` (`0`, если в этом месяце филиал ничего не подписал).

Выведите `branch_id`, `city`, `month_start`, `contracts_cnt`, `revenue_sum`. Отсортируйте строки по возрастанию `branch_id`, а внутри филиала - по возрастанию `month_start`.

```sql
DROP TABLE IF EXISTS b2b_contracts, branches, report_months CASCADE;

CREATE TABLE report_months (
    month_start DATE PRIMARY KEY
);

CREATE TABLE branches (
    branch_id INT PRIMARY KEY,
    city      VARCHAR(32) NOT NULL,
    is_open   BOOLEAN NOT NULL
);

CREATE TABLE b2b_contracts (
    contract_id  INT PRIMARY KEY,
    branch_id    INT NOT NULL REFERENCES branches(branch_id),
    signed_date  DATE NOT NULL,
    contract_sum INT NOT NULL
);

INSERT INTO report_months (month_start) VALUES
    ('2026-09-01'),
    ('2026-10-01');

INSERT INTO branches (branch_id, city, is_open) VALUES
    (1, 'Kazan',  TRUE),
    (2, 'Perm',   TRUE),
    (3, 'Samara', FALSE),
    (4, 'Tomsk',  TRUE);

INSERT INTO b2b_contracts (
    contract_id, branch_id, signed_date, contract_sum
) VALUES
    (101, 1, '2026-09-05', 150000),
    (102, 1, '2026-09-30', 250000),
    (103, 1, '2026-10-12', 180000),
    (104, 1, '2026-08-25', 300000),
    (105, 2, '2026-10-01', 210000),
    (106, 2, '2026-10-20', 90000),
    (107, 3, '2026-09-15', 120000);
```

**Ожидаемый результат:**

```text
 branch_id | city  | month_start | contracts_cnt | revenue_sum
-----------+-------+-------------+---------------+-------------
         1 | Kazan | 2026-09-01  |             2 |      400000
         1 | Kazan | 2026-10-01  |             1 |      180000
         2 | Perm  | 2026-09-01  |             0 |           0
         2 | Perm  | 2026-10-01  |             2 |      300000
         4 | Tomsk | 2026-09-01  |             0 |           0
         4 | Tomsk | 2026-10-01  |             0 |           0
```

---

[<- 01-07](01-07-linehaul-hub-layovers.md) | [Оглавление модуля](README.md) | [01-09 ->](01-09-marts-mandatory-dq-checks.md) | [По слоям: 02-05 ->](../02-conditional-aggregation-and-cohorts/02-05-loan-application-entry-funnel.md)

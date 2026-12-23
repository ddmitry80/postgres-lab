[Задачник](../README.md) / [Модуль 02](README.md)

# 02-07. Накопленный LTV месячных когорт подписочного сервиса (M0, M1, M2)

**Уровень:** `Medium`

Подписочный сервис хранит месяц привлечения каждого клиента в таблице `customer_cohorts` (поле `cohort_month` всегда записано первым числом месяца) и выставленные счета в таблице `subscription_invoices` (поле `paid_month` также хранит первое число месяца). Часть клиентов остается на бесплатном тарифе без единого счета, в одном месяце у клиента может быть несколько счетов, а неоплаченные попытки списания отмечены флагом `is_paid = false`.

Для каждой когорты `cohort_month` рассчитайте общее число клиентов `cohort_users` и средний накопленный доход с одного клиента всей когорты (в знаменателе участвуют все клиенты когорты, включая ничего не заплативших, а в числителе - только счета с `is_paid = true`):

- `ltv_m0` - за месяц привлечения (разница между `paid_month` и `cohort_month` составляет `0` календарных месяцев);
- `ltv_m1` - накопленно за месяцы с `0` по `1` включительно от месяца привлечения;
- `ltv_m2` - накопленно за месяцы с `0` по `2` включительно от месяца привлечения (платежи за 3-й и последующие месяцы сюда не входят; учитывайте смену календарного года между декабрем и январем).

Округлите `ltv_m0`, `ltv_m1`, `ltv_m2` до 2 знаков после запятой (при отсутствии оплаченных счетов за период выведите `0.00`). Выведите столбцы `cohort_month`, `cohort_users`, `ltv_m0`, `ltv_m1`, `ltv_m2` и отсортируйте строки по возрастанию `cohort_month`.

```sql
DROP TABLE IF EXISTS subscription_invoices, customer_cohorts CASCADE;

CREATE TABLE customer_cohorts (
    customer_id  INT PRIMARY KEY,
    cohort_month DATE NOT NULL
);

CREATE TABLE subscription_invoices (
    invoice_id  INT PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customer_cohorts(customer_id),
    paid_month  DATE NOT NULL,
    amount      NUMERIC(10, 2) NOT NULL,
    is_paid     BOOLEAN NOT NULL
);

INSERT INTO customer_cohorts (customer_id, cohort_month) VALUES
    (1, '2025-11-01'),
    (2, '2025-11-01'),
    (3, '2025-11-01'),
    (4, '2025-12-01'),
    (5, '2025-12-01'),
    (6, '2026-01-01');

INSERT INTO subscription_invoices (
    invoice_id, customer_id, paid_month, amount, is_paid
) VALUES
    (1,  1, '2025-11-01', 30.00, true),
    (2,  1, '2025-12-01', 30.00, true),
    (3,  1, '2026-01-01', 30.00, true),
    (4,  1, '2026-02-01', 30.00, true),
    (5,  2, '2025-11-01', 15.00, true),
    (6,  2, '2025-11-01', 15.00, true),
    (7,  2, '2025-12-01', 15.00, false),
    (8,  4, '2025-12-01', 50.00, true),
    (9,  4, '2026-02-01', 40.00, true),
    (10, 5, '2026-01-01', 25.00, true),
    (11, 6, '2026-01-01', 20.00, false);
```

**Ожидаемый результат:**

```text
 cohort_month | cohort_users | ltv_m0 | ltv_m1 | ltv_m2
--------------+--------------+--------+--------+--------
 2025-11-01   |            3 |  20.00 |  30.00 |  40.00
 2025-12-01   |            2 |  25.00 |  37.50 |  57.50
 2026-01-01   |            1 |   0.00 |   0.00 |   0.00
```

---

[<- 02-06](02-06-app-cohort-retention.md) | [Оглавление модуля](README.md) | [02-08 ->](02-08-clean-ab-test-metrics.md)

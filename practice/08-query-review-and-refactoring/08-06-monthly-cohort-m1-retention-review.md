[Задачник](../README.md) / [Модуль 08](README.md)

# 08-06. Ревью отчета месячного удержания регистраций (M1)

**Уровень:** `Medium`

Продуктовая команда мобильного сервиса считает месячное удержание `M1` по когортам регистраций `app_signups` и таблице оплат `paid_orders`. Когорта пользователя `cohort_month` определяется первым числом месяца его регистрации (тип `DATE`, например `'2025-12-01'`). Пользователь считается удержанным в `M1`, если он совершил хотя бы одну оплату в следующем календарном месяце после месяца регистрации.

По каждой когорте из `app_signups` выведите `cohort_month`, число зарегистрированных пользователей `cohort_users_cnt`, число уникальных удержанных пользователей `m1_retained_users` (включая `0`, если никто из когорты в `M1` не платил) и долю удержания `m1_retention_pct` в процентах с округлением до `1` знака после запятой. Отсортируйте строки по возрастанию `cohort_month`.

Стажер подготовил запрос ниже, но его выдача расходится с бизнес-требованиями. На ревью пришлите короткое объяснение своими словами, в чем именно ошибся стажер, и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS paid_orders, app_signups CASCADE;

CREATE TABLE app_signups (
    user_id     INT PRIMARY KEY,
    signup_date DATE NOT NULL
);

CREATE TABLE paid_orders (
    order_id  INT PRIMARY KEY,
    user_id   INT NOT NULL REFERENCES app_signups(user_id),
    paid_date DATE NOT NULL
);

INSERT INTO app_signups (user_id, signup_date) VALUES
    (1, '2025-11-04'),
    (2, '2025-11-18'),
    (3, '2025-11-29'),
    (4, '2025-12-05'),
    (5, '2025-12-14'),
    (6, '2025-12-27'),
    (7, '2026-01-09'),
    (8, '2026-01-21');

INSERT INTO paid_orders (order_id, user_id, paid_date) VALUES
    (1, 1, '2025-12-02'),
    (2, 1, '2025-12-15'),
    (3, 1, '2025-12-28'),
    (4, 2, '2025-11-19'),
    (5, 4, '2026-01-10'),
    (6, 5, '2026-01-22'),
    (7, 6, '2027-01-08'),
    (8, 7, '2026-01-10'),
    (9, 7, '2026-03-03');
```

**Запрос стажера:**

```sql
SELECT
    CAST(DATE_TRUNC('month', s.signup_date) AS DATE) AS cohort_month,
    COUNT(s.user_id) AS cohort_users_cnt,
    COUNT(p.user_id) AS m1_retained_users,
    COUNT(p.user_id) * 100 / COUNT(s.user_id) AS m1_retention_pct
FROM app_signups AS s
LEFT JOIN paid_orders AS p
    ON p.user_id = s.user_id
   AND EXTRACT(MONTH FROM p.paid_date)
       - EXTRACT(MONTH FROM s.signup_date) = 1
GROUP BY CAST(DATE_TRUNC('month', s.signup_date) AS DATE)
ORDER BY cohort_month;
```

**Ожидаемый результат:**

```text
 cohort_month | cohort_users_cnt | m1_retained_users | m1_retention_pct
--------------+------------------+-------------------+------------------
 2025-11-01   |                3 |                 1 |             33.3
 2025-12-01   |                3 |                 2 |             66.7
 2026-01-01   |                2 |                 0 |              0.0
```

---

[<- 08-05](08-05-orders-customer-segment-scd2-review.md) | [Оглавление модуля](README.md) | [08-07 ->](08-07-delivery-jsonb-manifests-review.md)

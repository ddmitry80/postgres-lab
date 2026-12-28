[Задачник](../README.md) / [Модуль 08](README.md)

# 08-05. Ревью обогащения заказов историческим сегментом клиента

**Уровень:** `Medium`

Аналитики маркетплейса считают выручку в разрезе клиентского сегмента, который действовал у покупателя ровно в момент оформления заказа `ordered_at`. В справочнике `dim_customer_segments` история сегментов хранится по полуоткрытому правилу: версия действует с `valid_from` включительно и строго до `valid_to`, а у текущей открытой версии поле `valid_to` пустое (`NULL`). Если покупателя еще не успели завести в справочник или на момент заказа для него нет подходящей версии, заказу полагается сегмент `'UNASSIGNED'`.

Выведите сводку по сегментам `segment_code`, у которых был хотя бы один заказ: `segment_code`, количество заказов `orders_cnt` и сумму выручки `revenue_rub`. Отсортируйте строки по убыванию `revenue_rub`, а при равенстве - по возрастанию `segment_code`.

Стажер подготовил запрос ниже, но его выдача расходится с бизнес-требованиями. На ревью пришлите короткое объяснение своими словами, в чем именно ошибся стажер, и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS orders, dim_customer_segments CASCADE;

CREATE TABLE dim_customer_segments (
    version_id   INT PRIMARY KEY,
    customer_id  INT NOT NULL,
    segment_code VARCHAR(16) NOT NULL,
    valid_from   TIMESTAMP NOT NULL,
    valid_to     TIMESTAMP
);

CREATE TABLE orders (
    order_id     INT PRIMARY KEY,
    customer_id  INT NOT NULL,
    ordered_at   TIMESTAMP NOT NULL,
    order_amount NUMERIC(10,2) NOT NULL
);

INSERT INTO dim_customer_segments (
    version_id, customer_id, segment_code, valid_from, valid_to
) VALUES
    (1, 10, 'NEWBIE',     '2026-01-01 00:00:00', '2026-02-01 12:00:00'),
    (2, 10, 'REGULAR',    '2026-02-01 12:00:00', '2026-03-15 00:00:00'),
    (3, 10, 'VIP',        '2026-03-15 00:00:00', NULL),
    (4, 20, 'NEWBIE',     '2026-01-10 00:00:00', '2026-02-20 09:00:00'),
    (5, 20, 'REGULAR',    '2026-02-20 09:00:00', NULL),
    (6, 30, 'CHURN_RISK', '2026-01-01 00:00:00', NULL);

INSERT INTO orders (order_id, customer_id, ordered_at, order_amount) VALUES
    (101, 10, '2026-01-15 10:30:00', 1500.00),
    (102, 10, '2026-02-01 12:00:00', 2500.00),
    (103, 10, '2026-03-20 16:00:00', 4000.00),
    (104, 10, '2026-03-22 11:00:00', 4000.00),
    (105, 20, '2026-01-25 14:00:00', 1500.00),
    (106, 20, '2026-03-01 18:10:00', 3200.00),
    (107, 40, '2026-03-25 09:45:00', 1800.00);
```

**Запрос стажера:**

```sql
SELECT
    s.segment_code,
    COUNT(o.order_id) AS orders_cnt,
    SUM(o.order_amount) AS revenue_rub
FROM orders AS o
JOIN dim_customer_segments AS s
    ON s.customer_id = o.customer_id
   AND o.ordered_at BETWEEN s.valid_from AND s.valid_to
GROUP BY s.segment_code
ORDER BY revenue_rub DESC, segment_code ASC;
```

**Ожидаемый результат:**

```text
 segment_code | orders_cnt | revenue_rub
--------------+------------+-------------
 VIP          |          2 |     8000.00
 REGULAR      |          2 |     5700.00
 NEWBIE       |          2 |     3000.00
 UNASSIGNED   |          1 |     1800.00
```

---

[<- 08-04](08-04-corporate-card-running-balance-review.md) | [Оглавление модуля](README.md) | [08-06 ->](08-06-monthly-cohort-m1-retention-review.md)

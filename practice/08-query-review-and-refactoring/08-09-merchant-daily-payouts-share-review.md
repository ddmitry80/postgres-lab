[Задачник](../README.md) / [Модуль 08](README.md)

# 08-09. Ревью ежедневной витрины платежей и долей мерчантов

**Уровень:** `Medium+`

Финансовая витрина раз в сутки строит отчет по всем подключенным магазинам из справочника `merchants` (`merchant_id`, `merchant_name`) за закрытые московские календарные сутки `2026-05-20` (часовой пояс `'Europe/Moscow'`, `UTC+3`) поверх многомиллионной таблицы транзакций `payment_transactions`. В каждой транзакции записаны идентификатор `tx_id`, магазин `merchant_id`, момент проведения `processed_at`, статус `tx_status` (`'CAPTURED'` или `'DECLINED'`) и сумма `amount_rub`.

В отчет входят все магазины из `merchants`, даже если за московские сутки `2026-05-20` у них было `0` успешных оплат. Выведите по каждому магазину:
- `merchant_id` и `merchant_name`;
- `captured_cnt` - число успешных платежей (`tx_status = 'CAPTURED'`) за московские сутки `2026-05-20`;
- `captured_rub` - их общую сумму (или `0.00`);
- `day_share_pct` - долю `captured_rub` этого магазина от суммарного `captured_rub` всех магазинов за эти московские сутки в процентах, округленную до `2` знаков после запятой (если общая выручка дня равна `0`, выведите `0.00`).

Отсортируйте строки по убыванию `captured_rub`, а при равенстве - по возрастанию `merchant_id`.

Стажер подготовил запрос ниже, но он искажает суточные цифры и ляжет на таблице из десятков миллионов платежей. На ревью пришлите короткое объяснение своими словами всех проблем запроса стажера (и логических, и по масштабу) и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS payment_transactions, merchants CASCADE;

CREATE TABLE merchants (
    merchant_id   INT PRIMARY KEY,
    merchant_name VARCHAR(40) NOT NULL
);

CREATE TABLE payment_transactions (
    tx_id        BIGINT PRIMARY KEY,
    merchant_id  INT NOT NULL REFERENCES merchants(merchant_id),
    processed_at TIMESTAMPTZ NOT NULL,
    tx_status    VARCHAR(12) NOT NULL,
    amount_rub   NUMERIC(12,2) NOT NULL
);

INSERT INTO merchants (merchant_id, merchant_name) VALUES
    (10, 'Coffee Roasters'),
    (20, 'Bookstore Nord'),
    (30, 'Gadget Point'),
    (40, 'Vinyl Corner');

INSERT INTO payment_transactions
    (tx_id, merchant_id, processed_at, tx_status, amount_rub)
VALUES
    (9001, 10, '2026-05-19 20:55:00+00', 'CAPTURED', 1500.00),
    (9002, 10, '2026-05-19 22:15:00+00', 'CAPTURED', 2500.00),
    (9003, 10, '2026-05-20 09:40:00+00', 'CAPTURED', 2500.00),
    (9004, 10, '2026-05-20 14:10:00+00', 'DECLINED', 4000.00),
    (9005, 20, '2026-05-20 11:20:00+00', 'CAPTURED', 3000.00),
    (9006, 20, '2026-05-20 21:30:00+00', 'CAPTURED', 6000.00),
    (9007, 30, '2026-05-20 18:05:00+00', 'CAPTURED', 2000.00),
    (9008, 40, '2026-05-20 12:00:00+00', 'DECLINED', 1900.00);
```

**Запрос стажера:**

```sql
SELECT
    m.merchant_id,
    m.merchant_name,
    (
        SELECT COUNT(*)
        FROM payment_transactions AS p
        WHERE p.merchant_id = m.merchant_id
          AND p.tx_status = 'CAPTURED'
          AND CAST(p.processed_at AT TIME ZONE 'UTC' AS DATE)
              = DATE '2026-05-20'
    ) AS captured_cnt,
    (
        SELECT COALESCE(SUM(p.amount_rub), 0.00)
        FROM payment_transactions AS p
        WHERE p.merchant_id = m.merchant_id
          AND p.tx_status = 'CAPTURED'
          AND CAST(p.processed_at AT TIME ZONE 'UTC' AS DATE)
              = DATE '2026-05-20'
    ) AS captured_rub,
    ROUND(
        (
            SELECT COALESCE(SUM(p.amount_rub), 0.00)
            FROM payment_transactions AS p
            WHERE p.merchant_id = m.merchant_id
              AND p.tx_status = 'CAPTURED'
              AND CAST(p.processed_at AT TIME ZONE 'UTC' AS DATE)
                  = DATE '2026-05-20'
        ) * 100.0
        / (
            SELECT SUM(p2.amount_rub)
            FROM payment_transactions AS p2
            WHERE p2.tx_status = 'CAPTURED'
              AND CAST(p2.processed_at AT TIME ZONE 'UTC' AS DATE)
                  = DATE '2026-05-20'
        ),
        2
    ) AS day_share_pct
FROM merchants AS m
ORDER BY captured_rub DESC, m.merchant_id ASC;
```

**Ожидаемый результат:**

```text
 merchant_id |  merchant_name  | captured_cnt | captured_rub | day_share_pct
-------------+-----------------+--------------+--------------+---------------
          10 | Coffee Roasters |            2 |      5000.00 |         50.00
          20 | Bookstore Nord  |            1 |      3000.00 |         30.00
          30 | Gadget Point    |            1 |      2000.00 |         20.00
          40 | Vinyl Corner    |            0 |         0.00 |          0.00
```

---

[<- 08-08](08-08-service-traffic-daily-spikes-review.md) | [Оглавление модуля](README.md) | [08-10 ->](08-10-loan-overdue-episodes-review.md)

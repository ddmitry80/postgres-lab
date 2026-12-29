[Задачник](../README.md) / [Модуль 07](README.md)

# 07-04. Распаковка позиций кассовых чеков из JSONB-массива без потери сервисных чеков

**Уровень:** `Medium-`

Инженеры хранилища розничной сети сверяют сумму оплаты в шапке кассового чека со стоимостью пробитых в нем товаров. Кассовый сервер складывает чеки в таблицу `stg_pos_receipts`: номер чека `receipt_id`, код магазина `store_code`, оплаченная по шапке сумма `header_paid` и JSON-документ чека `receipt_json`.

В каждом документе `receipt_json` присутствует массив товарных строк `lines`. Каждый элемент массива содержит артикул `sku`, целое количество штук `qty` и цену за штуку `unit_price` (стоимость позиции равна `qty * unit_price`). Через эти же кассы проходят сервисные оплаты - пополнение подарочных карт и оплата парковки у торгового центра. В сервисных чеках массив `lines` передается пустым (`[]`), но сами такие чеки обязаны остаться в отчете сверки с нулем товарных позиций и суммой строк `0.00`.

Выведите по каждому чеку из `stg_pos_receipts`:
- `receipt_id` - идентификатор чека;
- `store_code` - код магазина;
- `lines_cnt` - количество товарных позиций в массиве `lines` (для сервисных чеков `0`);
- `header_paid` - сумму оплаты из шапки чека;
- `lines_total` - суммарную стоимость всех позиций чека с точностью до `2` знаков после запятой (для сервисных чеков `0.00`);
- `diff_amount` - расхождение между шапкой и позициями, равное `header_paid - lines_total`.

Отсортируйте результат по возрастанию `receipt_id`.

> Если вы впервые распаковываете JSONB-массивы в PostgreSQL, загляните в короткую справку по синтаксису в [оглавлении модуля](README.md).

```sql
DROP TABLE IF EXISTS stg_pos_receipts CASCADE;

CREATE TABLE stg_pos_receipts (
    receipt_id   INT PRIMARY KEY,
    store_code   VARCHAR(12) NOT NULL,
    header_paid  NUMERIC(10,2) NOT NULL,
    receipt_json JSONB NOT NULL
);

INSERT INTO stg_pos_receipts
    (receipt_id, store_code, header_paid, receipt_json)
VALUES
    (501, 'MSK-14', 545.55, '{
        "cashier_id": 18,
        "lines": [
            {"sku": "MILK-01",  "qty": 2, "unit_price": 90.00},
            {"sku": "CHEESE-04","qty": 1, "unit_price": 180.00},
            {"sku": "BREAD-02", "qty": 3, "unit_price": 61.85}
        ]
    }'::JSONB),
    (502, 'SPB-03', 1500.00, '{
        "cashier_id": 42,
        "service_type": "GIFT_CARD",
        "lines": []
    }'::JSONB),
    (503, 'MSK-14', 410.00, '{
        "cashier_id": 18,
        "lines": [
            {"sku": "COFFEE-09", "qty": 1, "unit_price": 425.00},
            {"sku": "BAG-01",    "qty": 1, "unit_price": 10.00}
        ]
    }'::JSONB),
    (504, 'KZN-07', 300.00, '{
        "cashier_id": 11,
        "service_type": "PARKING",
        "lines": []
    }'::JSONB);
```

**Ожидаемый результат:**

```text
 receipt_id | store_code | lines_cnt | header_paid | lines_total | diff_amount
------------+------------+-----------+-------------+-------------+-------------
        501 | MSK-14     |         3 |      545.55 |      545.55 |        0.00
        502 | SPB-03     |         0 |     1500.00 |        0.00 |     1500.00
        503 | MSK-14     |         2 |      410.00 |      435.00 |      -25.00
        504 | KZN-07     |         0 |      300.00 |        0.00 |      300.00
```

---

[<- 07-03](07-03-webhook-payment-jsonb-staging.md) | [Оглавление модуля](README.md) | [07-05 ->](07-05-coworking-subscription-daily-active-headcount.md) | [По слоям: 08-01 ->](../08-query-review-and-refactoring/08-01-push-campaign-opens-review.md)

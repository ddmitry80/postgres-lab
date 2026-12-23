[Задачник](../README.md) / [Модуль 01](README.md)

# 01-05. Сверка накладных поставщиков и траншей оплаты

**Уровень:** `Medium`

Бухгалтерия сверяет закупочные накладные `supply_invoices`. Товарный состав каждой накладной лежит в `supply_items` (стоимость позиции равна `qty * unit_cost`), а банковские транши оплаты - в `supply_payments`. По одной накладной бывает сразу несколько товарных строк и несколько платежей, причем часть траншей в банке отклоняется со статусом `'failed'`, а по новым поставкам платежей может не быть вовсе.

Выведите только те накладные, у которых полная стоимость товаров не сходится с суммой проведенных оплат (`pay_status = 'paid'`). В итоговой таблице нужны столбцы `invoice_id`, `vendor_name`, `items_total`, `paid_total` (при отсутствии успешных оплат ставьте `0`) и `balance_due` (`items_total - paid_total`).

Отсортируйте результат по убыванию `balance_due`, а при равенстве - по возрастанию `invoice_id`.

```sql
DROP TABLE IF EXISTS
    supply_payments, supply_items, supply_invoices
CASCADE;

CREATE TABLE supply_invoices (
    invoice_id  INT PRIMARY KEY,
    vendor_name VARCHAR(40) NOT NULL
);

CREATE TABLE supply_items (
    item_id    INT PRIMARY KEY,
    invoice_id INT NOT NULL REFERENCES supply_invoices(invoice_id),
    qty        INT NOT NULL,
    unit_cost  INT NOT NULL
);

CREATE TABLE supply_payments (
    payment_id INT PRIMARY KEY,
    invoice_id INT NOT NULL REFERENCES supply_invoices(invoice_id),
    amount     INT NOT NULL,
    pay_status VARCHAR(16) NOT NULL
);

INSERT INTO supply_invoices (invoice_id, vendor_name) VALUES
    (501, 'SeverStal'),
    (502, 'ElectroMir'),
    (503, 'PackLine'),
    (504, 'KabelOpt');

INSERT INTO supply_items (item_id, invoice_id, qty, unit_cost) VALUES
    (1, 501, 10,  1000),
    (2, 501, 5,   2000),
    (3, 502, 4,   2500),
    (4, 502, 6,   500),
    (5, 503, 100, 90),
    (6, 504, 20,  400);

INSERT INTO supply_payments (
    payment_id, invoice_id, amount, pay_status
) VALUES
    (10, 501, 20000, 'paid'),
    (11, 502, 4000,  'paid'),
    (12, 502, 4000,  'paid'),
    (13, 502, 5000,  'failed'),
    (14, 504, 5000,  'paid'),
    (15, 504, 4500,  'paid');
```

**Ожидаемый результат:**

```text
 invoice_id | vendor_name | items_total | paid_total | balance_due
------------+-------------+-------------+------------+-------------
        503 | PackLine    |        9000 |          0 |        9000
        502 | ElectroMir  |       13000 |       8000 |        5000
        504 | KabelOpt    |        8000 |       9500 |       -1500
```

---

[<- 01-04](01-04-channel-budget-vs-spend.md) | [Оглавление модуля](README.md) | [01-06 ->](01-06-acquiring-stg-ods-reconciliation.md)

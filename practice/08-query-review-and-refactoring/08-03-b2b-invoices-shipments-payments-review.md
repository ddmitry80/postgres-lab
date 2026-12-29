[Задачник](../README.md) / [Модуль 08](README.md)

# 08-03. Ревью сверки отгрузок и оплат по корпоративным счетам

**Уровень:** `Medium-`

Бухгалтерия оптового дистрибьютора сверяет выставленные корпоративные счета `b2b_invoices` с фактическими товарными накладными `invoice_shipments` и банковскими выписками `invoice_payments`. Один счет может закрываться несколькими частичными отгрузками и оплачиваться несколькими траншами в разные дни, либо по нему еще нет ни отгрузок, ни поступлений.

По каждому счету выведите `invoice_id`, `client_name`, `billed_amount`, сумму отгрузок `total_shipped` (или `0.00`, если накладных нет), сумму оплат `total_paid` (или `0.00`, если траншей не поступало) и остаток долга к оплате `debt_amount` (`billed_amount - total_paid`). Отсортируйте строки по возрастанию `invoice_id`.

Стажер подготовил запрос ниже, но его выдача расходится с бизнес-требованиями. На ревью пришлите короткое объяснение своими словами, в чем именно ошибся стажер, и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS invoice_payments, invoice_shipments, b2b_invoices CASCADE;

CREATE TABLE b2b_invoices (
    invoice_id    INT PRIMARY KEY,
    client_name   VARCHAR(50) NOT NULL,
    billed_amount NUMERIC(12, 2) NOT NULL
);

CREATE TABLE invoice_shipments (
    shipment_id    INT PRIMARY KEY,
    invoice_id     INT NOT NULL REFERENCES b2b_invoices(invoice_id),
    shipped_amount NUMERIC(12, 2) NOT NULL
);

CREATE TABLE invoice_payments (
    payment_id  INT PRIMARY KEY,
    invoice_id  INT NOT NULL REFERENCES b2b_invoices(invoice_id),
    paid_amount NUMERIC(12, 2) NOT NULL
);

INSERT INTO b2b_invoices (invoice_id, client_name, billed_amount) VALUES
    (1001, 'ООО СеверСтрой',   120000.00),
    (1002, 'АО ТехноПром',      90000.00),
    (1003, 'ООО ЛогистикГрупп', 65000.00),
    (1004, 'ИП Громов',         25000.00);

INSERT INTO invoice_shipments (shipment_id, invoice_id, shipped_amount) VALUES
    (1, 1001, 70000.00),
    (2, 1001, 50000.00),
    (3, 1002, 45000.00),
    (4, 1002, 45000.00),
    (5, 1003, 30000.00);

INSERT INTO invoice_payments (payment_id, invoice_id, paid_amount) VALUES
    (10, 1001, 40000.00),
    (20, 1001, 40000.00),
    (30, 1002, 90000.00);
```

**Запрос стажера:**

```sql
SELECT
    i.invoice_id,
    i.client_name,
    i.billed_amount,
    COALESCE(SUM(DISTINCT s.shipped_amount), 0.00) AS total_shipped,
    COALESCE(SUM(DISTINCT p.paid_amount), 0.00) AS total_paid,
    i.billed_amount - COALESCE(SUM(DISTINCT p.paid_amount), 0.00) AS debt_amount
FROM b2b_invoices AS i
LEFT JOIN invoice_shipments AS s ON s.invoice_id = i.invoice_id
LEFT JOIN invoice_payments AS p ON p.invoice_id = i.invoice_id
GROUP BY i.invoice_id, i.client_name, i.billed_amount
ORDER BY i.invoice_id;
```

**Ожидаемый результат:**

```text
 invoice_id |    client_name    | billed_amount | total_shipped | total_paid | debt_amount
------------+-------------------+---------------+---------------+------------+-------------
       1001 | ООО СеверСтрой    |     120000.00 |     120000.00 |   80000.00 |    40000.00
       1002 | АО ТехноПром      |      90000.00 |      90000.00 |   90000.00 |        0.00
       1003 | ООО ЛогистикГрупп |      65000.00 |      30000.00 |       0.00 |    65000.00
       1004 | ИП Громов         |      25000.00 |          0.00 |       0.00 |    25000.00
```

---

[<- 08-02](08-02-on-duty-free-couriers-review.md) | [Оглавление модуля](README.md) | [08-04 ->](08-04-corporate-card-running-balance-review.md)

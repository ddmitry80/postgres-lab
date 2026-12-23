[Задачник](../README.md) / [Модуль 01](README.md)

# 01-10. Расхождение расчетного остатка на складе с актом инвентаризации

**Уровень:** `Medium+`

Складская учетная система ведет справочник номенклатуры `sku_catalog`, журнал приемок от поставщиков `inbound_receipts` и журнал сборок заказов `outbound_picks` (со статусами `'picked'` и `'cancelled'`). По итогам ночной ревизии кладовщики занесли фактические остатки на полках в ведомость `shelf_audit`, однако часть стеллажей пересчитать не успели, поэтому некоторых позиций в `shelf_audit` нет вообще.

Расчетный учетный остаток `book_qty` по каждому товару определяется как сумма всех приемок минус сумма отгрузок со статусом `'picked'` (отмененные сборки `'cancelled'` со склада не списывались; если движений по товару не было, его `book_qty` равен `0`).

Найдите все товары из `sku_catalog`, по которым либо отсутствует запись в акте `shelf_audit`, либо фактический остаток `counted_qty` не сходится с расчетным `book_qty`. Выведите `sku_id`, `sku_name`, `book_qty`, `counted_qty` и отклонение `discrepancy` (`counted_qty - book_qty`, либо `NULL`, если товар не попал в ведомость пересчета). Отсортируйте строки по возрастанию `sku_id`.

```sql
DROP TABLE IF EXISTS
    shelf_audit, outbound_picks, inbound_receipts, sku_catalog
CASCADE;

CREATE TABLE sku_catalog (
    sku_id   INT PRIMARY KEY,
    sku_name VARCHAR(40) NOT NULL
);

CREATE TABLE inbound_receipts (
    receipt_id INT PRIMARY KEY,
    sku_id     INT NOT NULL REFERENCES sku_catalog(sku_id),
    qty        INT NOT NULL
);

CREATE TABLE outbound_picks (
    pick_id     INT PRIMARY KEY,
    sku_id      INT NOT NULL REFERENCES sku_catalog(sku_id),
    qty         INT NOT NULL,
    pick_status VARCHAR(16) NOT NULL
);

CREATE TABLE shelf_audit (
    sku_id      INT PRIMARY KEY REFERENCES sku_catalog(sku_id),
    counted_qty INT NOT NULL
);

INSERT INTO sku_catalog (sku_id, sku_name) VALUES
    (101, 'SSD NVMe 1TB'),
    (102, 'DDR5 32GB Kit'),
    (103, 'SFP+ Cable 3m'),
    (104, 'RAID Controller'),
    (105, 'Thermal Paste');

INSERT INTO inbound_receipts (receipt_id, sku_id, qty) VALUES
    (1, 101, 30),
    (2, 101, 20),
    (3, 102, 20),
    (4, 102, 20),
    (5, 103, 15),
    (6, 104, 20);

INSERT INTO outbound_picks (pick_id, sku_id, qty, pick_status) VALUES
    (10, 101, 10, 'picked'),
    (11, 101, 10, 'picked'),
    (12, 102, 10, 'picked'),
    (13, 102, 8,  'cancelled'),
    (14, 104, 6,  'picked');

INSERT INTO shelf_audit (sku_id, counted_qty) VALUES
    (101, 30),
    (102, 27),
    (103, 0),
    (105, 4);
```

**Ожидаемый результат:**

```text
 sku_id |    sku_name     | book_qty | counted_qty | discrepancy
--------+-----------------+----------+-------------+-------------
    102 | DDR5 32GB Kit   |       30 |          27 |          -3
    103 | SFP+ Cable 3m   |       15 |           0 |         -15
    104 | RAID Controller |       14 |        NULL |        NULL
    105 | Thermal Paste   |        0 |           4 |           4
```

---

[<- 01-09](01-09-marts-mandatory-dq-checks.md) | [Оглавление модуля](README.md) | [01-11 ->](01-11-active-underpaid-subscriptions.md)

[Задачник](../README.md) / [Модуль 07](README.md)

# 07-08. Ежедневный остаток товаров на складе с протяжкой последнего снапшота

**Уровень:** `Medium`

Аналитики цепи поставок собирают ежедневную витрину складских запасов за пятидневное отчетное окно с `2026-02-10` по `2026-02-14` включительно. Перечень активных контролируемых позиций хранится в матрице `tracked_sku_matrix` (код склада `warehouse_code` и артикул `sku`), а складская WMS-система выгружает итоговые дневные остатки в таблицу `wms_closing_snapshots` (`warehouse_code`, `sku`, дата снимка `snap_date` и остаток на конец дня `closing_qty`).

Особенность WMS-выгрузки состоит в том, что строки в `wms_closing_snapshots` появляются только в дни фактических складских движений по позиции (приемка, отгрузка, списание или возврат). В спокойные дни без операций WMS ничего не присылает, и на складе сохраняется остаток с последнего предшествующего дня движения:

1. В таблице `wms_closing_snapshots` присутствуют архивные снимки раньше `2026-02-10` (формирующие входящий остаток к началу отчетного окна), более поздние записи после `2026-02-14`, а также артикулы, выведенные из матрицы `tracked_sku_matrix` (в витрину они попадать не должны).
2. Если в день движения товар распродали целиком, WMS фиксирует запись с честным нулевым остатком `closing_qty = 0`. Этот ноль должен протягиваться на все последующие дни без движений вплоть до новой поставки, без отката к старому положительному запасу.
3. Если по паре `(warehouse_code, sku)` из `tracked_sku_matrix` вплоть до рассматриваемой даты `report_date` включительно еще ни разу в истории не было снимков в `wms_closing_snapshots`, остаток на конец этого дня равен `0`.

Для каждой позиции `(warehouse_code, sku)` из `tracked_sku_matrix` и каждого календарного дня окна `2026-02-10 .. 2026-02-14` выведите:

- `warehouse_code` - код склада;
- `sku` - артикул товара;
- `report_date` - календарная дата отчета (`DATE`);
- `eod_qty` - протянутый остаток товара на конец дня `report_date`;
- `is_movement_day` - логический признак (`BOOLEAN`): `true`, если ровно за дату `report_date` в `wms_closing_snapshots` есть запись движения по этой позиции, и `false` в дни тишины (даже когда новое движение в течение дня вернуло остаток к прежнему числу).

Отсортируйте результат по возрастанию `warehouse_code`, `sku`, `report_date`.

```sql
DROP TABLE IF EXISTS wms_closing_snapshots CASCADE;
DROP TABLE IF EXISTS tracked_sku_matrix CASCADE;

CREATE TABLE tracked_sku_matrix (
    warehouse_code VARCHAR(12) NOT NULL,
    sku            VARCHAR(20) NOT NULL,
    PRIMARY KEY (warehouse_code, sku)
);

CREATE TABLE wms_closing_snapshots (
    warehouse_code VARCHAR(12) NOT NULL,
    sku            VARCHAR(20) NOT NULL,
    snap_date      DATE NOT NULL,
    closing_qty    INT NOT NULL CHECK (closing_qty >= 0),
    PRIMARY KEY (warehouse_code, sku, snap_date)
);

INSERT INTO tracked_sku_matrix (warehouse_code, sku) VALUES
    ('WH-EKB', 'SKU-300'),
    ('WH-EKB', 'SKU-400'),
    ('WH-MSK', 'SKU-100'),
    ('WH-MSK', 'SKU-200');

INSERT INTO wms_closing_snapshots
    (warehouse_code, sku, snap_date, closing_qty)
VALUES
    ('WH-MSK', 'SKU-100', '2026-02-07', 40),
    ('WH-MSK', 'SKU-100', '2026-02-11',  0),
    ('WH-MSK', 'SKU-100', '2026-02-13', 25),
    ('WH-MSK', 'SKU-200', '2026-02-03', 90),
    ('WH-MSK', 'SKU-200', '2026-02-08', 15),
    ('WH-MSK', 'SKU-200', '2026-02-12', 50),
    ('WH-MSK', 'SKU-200', '2026-02-14', 50),
    ('WH-MSK', 'SKU-999', '2026-02-10', 70),
    ('WH-EKB', 'SKU-300', '2026-02-12', 18),
    ('WH-EKB', 'SKU-300', '2026-02-14',  0),
    ('WH-EKB', 'SKU-400', '2026-02-16', 30);
```

**Ожидаемый результат:**

```text
 warehouse_code |   sku   | report_date | eod_qty | is_movement_day
----------------+---------+-------------+---------+-----------------
 WH-EKB         | SKU-300 | 2026-02-10  |       0 | f
 WH-EKB         | SKU-300 | 2026-02-11  |       0 | f
 WH-EKB         | SKU-300 | 2026-02-12  |      18 | t
 WH-EKB         | SKU-300 | 2026-02-13  |      18 | f
 WH-EKB         | SKU-300 | 2026-02-14  |       0 | t
 WH-EKB         | SKU-400 | 2026-02-10  |       0 | f
 WH-EKB         | SKU-400 | 2026-02-11  |       0 | f
 WH-EKB         | SKU-400 | 2026-02-12  |       0 | f
 WH-EKB         | SKU-400 | 2026-02-13  |       0 | f
 WH-EKB         | SKU-400 | 2026-02-14  |       0 | f
 WH-MSK         | SKU-100 | 2026-02-10  |      40 | f
 WH-MSK         | SKU-100 | 2026-02-11  |       0 | t
 WH-MSK         | SKU-100 | 2026-02-12  |       0 | f
 WH-MSK         | SKU-100 | 2026-02-13  |      25 | t
 WH-MSK         | SKU-100 | 2026-02-14  |      25 | f
 WH-MSK         | SKU-200 | 2026-02-10  |      15 | f
 WH-MSK         | SKU-200 | 2026-02-11  |      15 | f
 WH-MSK         | SKU-200 | 2026-02-12  |      50 | t
 WH-MSK         | SKU-200 | 2026-02-13  |      50 | f
 WH-MSK         | SKU-200 | 2026-02-14  |      50 | t
```

---

[<- 07-07](07-07-kafka-iot-jsonb-batch-dedup-and-quarantine.md) | [Оглавление модуля](README.md) | [07-09 ->](07-09-support-sla-business-hours-across-timezones.md) | [По слоям: 08-05 ->](../08-query-review-and-refactoring/08-05-orders-customer-segment-scd2-review.md)

[Задачник](../README.md) / [Модуль 04](README.md)

# 04-01. Скачки суточного прироста таблиц хранилища после пропусков мониторинга

**Уровень:** `Medium-`

Ночной скрипт мониторинга записывает объем таблиц DWH в `table_size_snapshots` (`table_name`, `snap_date`, `size_gb`). По выходным и в дни профилактики сборщик не запускается, поэтому соседние замеры одной таблицы могут отстоять друг от друга на двое, трое и более суток.

Инженерам платформы нужно поймать аномальные скачки объема. Для каждого снимка, у которого в истории той же таблицы есть хотя бы один более ранний замер, возьмите ближайший предыдущий снимок и посчитайте на этом интервале:

- `prev_snap_date` - дату прошлого замера таблицы;
- `days_gap` - число прошедших суток между снимками;
- `size_delta_gb` - прирост объема (текущий `size_gb` минус предыдущий);
- `daily_growth_gb` - среднесуточный темп роста (`size_delta_gb / days_gap`), округленный до `2` знаков после запятой.

Первый снимок каждой таблицы сравнивать не с чем, в отчет он не входит. Отберите только снимки со скачком `daily_growth_gb >= 15.00` (по округленному значению). Выведите `table_name`, `prev_snap_date`, `snap_date`, `days_gap`, `size_delta_gb`, `daily_growth_gb`, отсортировав строки по возрастанию `table_name`, затем по возрастанию `snap_date`.

```sql
DROP TABLE IF EXISTS table_size_snapshots CASCADE;

CREATE TABLE table_size_snapshots (
    table_name VARCHAR(40),
    snap_date  DATE,
    size_gb    INT NOT NULL,
    PRIMARY KEY (table_name, snap_date)
);

INSERT INTO table_size_snapshots (table_name, snap_date, size_gb) VALUES
    ('dim_products',    '2026-03-05',  95),
    ('fact_events',     '2026-03-05', 400),
    ('fact_events',     '2026-03-06', 418),
    ('fact_events',     '2026-03-09', 454),
    ('fact_events',     '2026-03-12', 501),
    ('fact_orders',     '2026-03-05', 210),
    ('fact_orders',     '2026-03-07', 248),
    ('fact_orders',     '2026-03-08', 255),
    ('fact_orders',     '2026-03-10', 285),
    ('stg_clickstream', '2026-03-06', 120),
    ('stg_clickstream', '2026-03-10', 183),
    ('stg_clickstream', '2026-03-11', 140);
```

**Ожидаемый результат:**

```text
   table_name    | prev_snap_date | snap_date  | days_gap | size_delta_gb | daily_growth_gb
-----------------+----------------+------------+----------+---------------+-----------------
 fact_events     | 2026-03-05     | 2026-03-06 |        1 |            18 |           18.00
 fact_events     | 2026-03-09     | 2026-03-12 |        3 |            47 |           15.67
 fact_orders     | 2026-03-05     | 2026-03-07 |        2 |            38 |           19.00
 fact_orders     | 2026-03-08     | 2026-03-10 |        2 |            30 |           15.00
 stg_clickstream | 2026-03-06     | 2026-03-10 |        4 |            63 |           15.75
```

---

[Оглавление модуля](README.md) | [04-02 ->](04-02-loyalty-ledger-running-balance.md)

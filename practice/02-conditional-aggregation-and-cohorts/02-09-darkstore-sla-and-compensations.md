[Задачник](../README.md) / [Модуль 02](README.md)

# 02-09. Штрафы и соблюдение SLA дарксторов экспресс-доставки

**Уровень:** `Medium+`

Операционный отдел экспресс-доставки оценивает качество работы дарксторов по таблице заказов `express_deliveries`. Для каждого заказа известны обещанное время доставки в минутах `promised_min`, фактическое время `actual_min` (у отмененных заказов равно `NULL`), статус `order_status` (`'delivered'`, `'cancelled_client'`, `'cancelled_store'`) и стоимость корзины `basket_amount`.

Заказы, отмененные самим покупателем (`'cancelled_client'`), полностью исключаются из оценки даркстора. По остальным заказам для каждого `darkstore_id` рассчитайте:

- `valid_orders` - число учитываемых заказов (доставленные плюс отмененные по вине даркстора `'cancelled_store'`);
- `store_cancel_pct` - долю заказов со статусом `'cancelled_store'` среди `valid_orders` в процентах (округлить до 1 знака после запятой);
- `on_time_pct` - долю доставленных вовремя заказов (`actual_min <= promised_min`) среди всех доставленных заказов `'delivered'` в процентах (округлить до 1 знака; если доставленных заказов у даркстора нет, вывести `NULL`);
- `severe_late_cnt` - число доставленных заказов с опозданием строго больше 15 минут (`actual_min - promised_min > 15`);
- `compensation_sum` - сумму начисленных компенсаций клиентам (компенсация считается и округляется до 2 знаков после запятой для каждого заказа отдельно, затем суммируется по даркстору): `0.00` при доставке вовремя, `10%` от `basket_amount` при опоздании от `1` до `15` минут включительно и `25%` от `basket_amount` при опоздании строго больше `15` минут либо при отмене даркстором (`'cancelled_store'`).

Выведите столбцы `darkstore_id`, `valid_orders`, `store_cancel_pct`, `on_time_pct`, `severe_late_cnt`, `compensation_sum`. Отсортируйте результат по убыванию `compensation_sum`, а при равенстве - по возрастанию `darkstore_id`.

```sql
DROP TABLE IF EXISTS express_deliveries CASCADE;

CREATE TABLE express_deliveries (
    order_id      INT PRIMARY KEY,
    darkstore_id  VARCHAR(24) NOT NULL,
    promised_min  INT NOT NULL,
    actual_min    INT,
    order_status  VARCHAR(24) NOT NULL,
    basket_amount NUMERIC(10, 2) NOT NULL
);

INSERT INTO express_deliveries (
    order_id, darkstore_id, promised_min,
    actual_min, order_status, basket_amount
) VALUES
    (1,  'ds_center', 15, 14,   'delivered',        1000.00),
    (2,  'ds_center', 15, 15,   'delivered',         800.00),
    (3,  'ds_center', 20, 35,   'delivered',        1200.00),
    (4,  'ds_center', 20, 36,   'delivered',        2000.00),
    (5,  'ds_center', 15, NULL, 'cancelled_client', 3000.00),
    (6,  'ds_north',  15, 12,   'delivered',         900.00),
    (7,  'ds_north',  15, 20,   'delivered',         515.00),
    (8,  'ds_north',  15, 40,   'delivered',        1000.00),
    (9,  'ds_north',  15, NULL, 'cancelled_store',   605.00),
    (10, 'ds_north',  15, NULL, 'cancelled_client', 1500.00),
    (11, 'ds_west',   20, 18,   'delivered',         750.00),
    (12, 'ds_west',   25, 25,   'delivered',        1100.00),
    (13, 'ds_west',   20, NULL, 'cancelled_client',  900.00),
    (14, 'ds_south',  15, NULL, 'cancelled_store',   800.00),
    (15, 'ds_south',  20, NULL, 'cancelled_store',   400.00),
    (16, 'ds_south',  15, NULL, 'cancelled_client',  500.00);
```

**Ожидаемый результат:**

```text
 darkstore_id | valid_orders | store_cancel_pct | on_time_pct | severe_late_cnt | compensation_sum
--------------+--------------+------------------+-------------+-----------------+------------------
 ds_center    |            4 |              0.0 |        50.0 |               1 |           620.00
 ds_north     |            4 |             25.0 |        33.3 |               1 |           452.75
 ds_south     |            2 |            100.0 |        NULL |               0 |           300.00
 ds_west      |            2 |              0.0 |       100.0 |               0 |             0.00
```

---

[<- 02-08](02-08-clean-ab-test-metrics.md) | [Оглавление модуля](README.md) | [02-10 ->](02-10-quarterly-tier-migration-mrr.md)

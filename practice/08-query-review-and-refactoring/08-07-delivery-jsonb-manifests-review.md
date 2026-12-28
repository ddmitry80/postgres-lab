[Задачник](../README.md) / [Модуль 08](README.md)

# 08-07. Ревью реестра доставочных манифестов из сырого JSONB

**Уровень:** `Medium`

Складская интеграция складывает манифесты отгрузки в таблицу `stg_delivery_manifests`: номер манифеста `manifest_id`, код склада `warehouse_code` и сырой документ `payload`. Внутри `payload` приходят строковый код службы доставки `carrier_code` и массив грузовых мест `boxes`, где у каждого места указаны порядковый номер `box_no` и вес в килограммах `weight_kg`.

При самовывозе со склада внешняя система присылает `"carrier_code": null` - для таких отгрузок в реестре должен стоять текстовый код `'SELF_PICKUP'`. Если заказ отменили еще до упаковки, массив `boxes` приходит пустым (`[]`), но сам манифест остается в отчете с `0` коробок и суммарным весом `0.00`.

Выведите по каждому манифесту столбцы `manifest_id`, `warehouse_code`, `carrier_code`, количество коробок `boxes_cnt` и общий вес `total_weight_kg` с точностью до `2` знаков после запятой. Отсортируйте строки по возрастанию `manifest_id`.

Стажер подготовил запрос ниже, но его выдача расходится с бизнес-требованиями. На ревью пришлите короткое объяснение своими словами, в чем именно ошибся стажер, и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS stg_delivery_manifests CASCADE;

CREATE TABLE stg_delivery_manifests (
    manifest_id    INT PRIMARY KEY,
    warehouse_code VARCHAR(12) NOT NULL,
    payload        JSONB NOT NULL
);

INSERT INTO stg_delivery_manifests
    (manifest_id, warehouse_code, payload)
VALUES
    (701, 'EKB-01', '{
        "carrier_code": "CDEK",
        "boxes": [
            {"box_no": 1, "weight_kg": 4.50},
            {"box_no": 2, "weight_kg": 4.50},
            {"box_no": 3, "weight_kg": 2.25}
        ]
    }'::JSONB),
    (702, 'MSK-03', '{
        "carrier_code": null,
        "boxes": [
            {"box_no": 1, "weight_kg": 3.10},
            {"box_no": 2, "weight_kg": 1.40}
        ]
    }'::JSONB),
    (703, 'KZN-02', '{
        "carrier_code": "BOXBERRY",
        "boxes": []
    }'::JSONB),
    (704, 'MSK-03', '{
        "carrier_code": null,
        "boxes": []
    }'::JSONB),
    (705, 'NOV-01', '{
        "carrier_code": "PEK",
        "boxes": [
            {"box_no": 1, "weight_kg": 18.00}
        ]
    }'::JSONB);
```

**Запрос стажера:**

```sql
SELECT
    m.manifest_id,
    m.warehouse_code,
    COALESCE((m.payload -> 'carrier_code')::TEXT, 'SELF_PICKUP')
        AS carrier_code,
    COUNT(*) AS boxes_cnt,
    ROUND(SUM((b.val ->> 'weight_kg')::NUMERIC), 2) AS total_weight_kg
FROM stg_delivery_manifests AS m
CROSS JOIN LATERAL jsonb_array_elements(m.payload -> 'boxes') AS b(val)
GROUP BY
    m.manifest_id,
    m.warehouse_code,
    m.payload -> 'carrier_code'
ORDER BY m.manifest_id;
```

**Ожидаемый результат:**

```text
 manifest_id | warehouse_code | carrier_code | boxes_cnt | total_weight_kg
-------------+----------------+--------------+-----------+-----------------
         701 | EKB-01         | CDEK         |         3 |           11.25
         702 | MSK-03         | SELF_PICKUP  |         2 |            4.50
         703 | KZN-02         | BOXBERRY     |         0 |            0.00
         704 | MSK-03         | SELF_PICKUP  |         0 |            0.00
         705 | NOV-01         | PEK          |         1 |           18.00
```

---

[<- 08-06](08-06-monthly-cohort-m1-retention-review.md) | [Оглавление модуля](README.md) | [08-08 ->](08-08-service-traffic-daily-spikes-review.md)

[Задачник](../README.md) / [Модуль 02](README.md)

# 02-12. Диагностика деградации промышленных датчиков телеметрии

**Уровень:** `Medium+`

Шлюз промышленного интернета вещей принимает пакеты телеметрии от полевых узлов в таблицу `sensor_packets`. В каждом пакете передаются идентификатор узла `node_id`, температура `temp_c`, остаточный заряд батареи в процентах `battery_pct` (иногда контроллер питания не присылает заряд и поле содержит `NULL`) и признак ошибки контрольной суммы `crc_error`.

Пакет телеметрии признается дефектным, если выполняется хотя бы одно условие: установлен флаг ошибки контрольной суммы (`crc_error = true`), отсутствует значение температуры (`temp_c` равно `NULL`) либо температура вышла за физически допустимый коридор `[-40.0, 85.0]` (то есть строго меньше `-40.0` или строго больше `85.0`). Отсутствие `battery_pct` само по себе пакет дефектным не делает.

По каждому узлу `node_id` сформируйте диагностическую строку:

- `total_packets` - общее число принятых пакетов узла;
- `bad_packet_pct` - доля дефектных пакетов от `total_packets` в процентах (округлить до 1 знака после запятой);
- `avg_valid_temp` - средняя температура только по недефектным пакетам узла (округлить до 1 знака после запятой; если валидных пакетов нет, вывести `NULL`);
- `min_battery_pct` - минимальный зафиксированный заряд батареи среди всех пакетов узла (включая дефектные), где `battery_pct` не равен `NULL`;
- `health_status` - итоговый статус узла: `'CRITICAL'`, если доля дефектных пакетов не ниже `50%` или `min_battery_pct` строго меньше `15`; иначе `'DEGRADED'`, если доля дефектных пакетов не ниже `20%` или `min_battery_pct` строго меньше `30`; во всех остальных случаях `'HEALTHY'`.

Выведите столбцы `node_id`, `total_packets`, `bad_packet_pct`, `avg_valid_temp`, `min_battery_pct`, `health_status`. Отсортируйте результат по возрастанию `node_id`.

```sql
DROP TABLE IF EXISTS sensor_packets CASCADE;

CREATE TABLE sensor_packets (
    packet_id   INT PRIMARY KEY,
    node_id     VARCHAR(16) NOT NULL,
    temp_c      NUMERIC(5, 1),
    battery_pct INT,
    crc_error   BOOLEAN NOT NULL
);

INSERT INTO sensor_packets (
    packet_id, node_id, temp_c, battery_pct, crc_error
) VALUES
    (1,  'node_01', -40.0,   45, false),
    (2,  'node_01',  85.0,   30, false),
    (3,  'node_01',  20.0, NULL, false),
    (4,  'node_01',  25.0,   38, false),
    (5,  'node_02',  21.0,   65, false),
    (6,  'node_02',  23.0,   62, false),
    (7,  'node_02',  22.0,   60, false),
    (8,  'node_02',  24.0,   61, false),
    (9,  'node_02',  80.0,   60, true),
    (10, 'node_03',  18.0,   28, false),
    (11, 'node_03',  19.5,   22, false),
    (12, 'node_03',  18.0,   25, false),
    (13, 'node_04',  30.0,   19, false),
    (14, 'node_04',  32.0,   16, false),
    (15, 'node_04',  31.0,   15, false),
    (16, 'node_04', -45.5,   12, false),
    (17, 'node_05',  NULL,   82, false),
    (18, 'node_05',  95.2,   80, false);
```

**Ожидаемый результат:**

```text
 node_id | total_packets | bad_packet_pct | avg_valid_temp | min_battery_pct | health_status
---------+---------------+----------------+----------------+-----------------+---------------
 node_01 |             4 |            0.0 |           22.5 |              30 | HEALTHY
 node_02 |             5 |           20.0 |           22.5 |              60 | DEGRADED
 node_03 |             3 |            0.0 |           18.5 |              22 | DEGRADED
 node_04 |             4 |           25.0 |           31.0 |              12 | CRITICAL
 node_05 |             2 |          100.0 |           NULL |              80 | CRITICAL
```

---

[<- 02-11](02-11-basket-category-cooccurrence.md) | [Оглавление модуля](README.md)

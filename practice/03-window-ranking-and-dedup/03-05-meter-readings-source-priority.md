[Задачник](../README.md) / [Модуль 03](README.md)

# 03-05. Дедупликация показаний счетчиков с приоритетом систем-источников

**Уровень:** `Medium`

В staging-таблицу `stg_meter_readings` стекаются суточные показания электросчетчиков `kwh_value` за дату `reading_date` сразу из трех каналов `source_sys`: телеметрии шлюза `'smart_gateway'`, мобильного приложения `'mobile_app'` и ручной загрузки реестров `'manual_csv'`. За одни и те же сутки по одному счетчику `meter_id` могут прийти записи из разных систем и по нескольку раз из одной системы.

При перекладке в детальный слой хранилища на каждую пару `(meter_id, reading_date)` нужно оставить ровно одну запись по иерархии доверия к источникам:

1. Наивысший приоритет у `'smart_gateway'`, затем идет `'mobile_app'`, самый низкий приоритет у `'manual_csv'` (даже если запись из менее надежной системы загружена позже).
2. Если из лучшей доступной для этой пары системы пришло несколько пакетов, выбирается самый свежий по времени загрузки `loaded_at`.
3. При полном совпадении `loaded_at` внутри лучшей системы выбирается запись с наибольшим `reading_id`.

Выведите столбцы `meter_id`, `reading_date`, `kwh_value`, `source_sys`. Отсортируйте результат по возрастанию `meter_id`, затем по возрастанию `reading_date`.

```sql
DROP TABLE IF EXISTS stg_meter_readings CASCADE;

CREATE TABLE stg_meter_readings (
    reading_id   INT PRIMARY KEY,
    meter_id     INT NOT NULL,
    reading_date DATE NOT NULL,
    kwh_value    NUMERIC(10, 2) NOT NULL,
    source_sys   VARCHAR(20) NOT NULL,
    loaded_at    TIMESTAMP NOT NULL
);

INSERT INTO stg_meter_readings
    (reading_id, meter_id, reading_date, kwh_value, source_sys, loaded_at)
VALUES
    (1,  501, '2026-04-01', 142.80, 'smart_gateway', '2026-04-01 23:55:00'),
    (2,  501, '2026-04-01', 142.50, 'mobile_app',    '2026-04-02 10:00:00'),
    (3,  501, '2026-04-01', 145.00, 'manual_csv',    '2026-04-02 12:00:00'),
    (4,  501, '2026-04-02', 148.10, 'mobile_app',    '2026-04-02 20:10:00'),
    (5,  501, '2026-04-02', 149.30, 'mobile_app',    '2026-04-02 21:45:00'),
    (6,  501, '2026-04-02', 150.00, 'manual_csv',    '2026-04-03 09:00:00'),
    (7,  502, '2026-04-01', 309.90, 'smart_gateway', '2026-04-01 23:59:00'),
    (8,  502, '2026-04-01', 310.40, 'smart_gateway', '2026-04-01 23:59:00'),
    (9,  502, '2026-04-02', 315.00, 'manual_csv',    '2026-04-03 08:00:00'),
    (10, 502, '2026-04-02', 316.25, 'manual_csv',    '2026-04-03 11:30:00'),
    (11, 503, '2026-04-01', 88.50,  'mobile_app',    '2026-04-01 22:00:00');
```

**Ожидаемый результат:**

```text
 meter_id | reading_date | kwh_value |  source_sys
----------+--------------+-----------+---------------
      501 | 2026-04-01   |    142.80 | smart_gateway
      501 | 2026-04-02   |    149.30 | mobile_app
      502 | 2026-04-01   |    310.40 | smart_gateway
      502 | 2026-04-02   |    316.25 | manual_csv
      503 | 2026-04-01   |     88.50 | mobile_app
```

---

[<- 03-04](03-04-top-memory-queries-by-pool.md) | [Оглавление модуля](README.md) | [03-06 ->](03-06-second-largest-corporate-deal.md)

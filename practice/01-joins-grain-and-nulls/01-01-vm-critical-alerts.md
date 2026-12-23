[Задачник](../README.md) / [Модуль 01](README.md)

# 01-01. Критические срабатывания по активным виртуальным машинам

**Уровень:** `Medium-`

В облачном кластере ведутся справочник виртуальных машин `vm_instances` и журнал алертов мониторинга `vm_alerts`. Дежурной смене нужна сводка по всем запущенным машинам (`state = 'running'`) за сутки `2026-11-10`: сколько критических срабатываний (`severity = 'critical'`) зафиксировано по каждой машине и когда пришло последнее из них.

Остановленные машины (`'stopped'`) в сводку попадать не должны. Если у запущенной машины за `2026-11-10` не было критических инцидентов (в журнале пусто, приходили только `'warning'` или срабатывания относятся к другим суткам), машина остается в отчете со счетчиком `0` и значением `NULL` во времени последнего алерта.

Выведите столбцы `vm_id`, `hostname`, `critical_cnt`, `last_critical_ts`. Отсортируйте строки по убыванию `critical_cnt`, а при равенстве - по возрастанию `vm_id`.

```sql
DROP TABLE IF EXISTS vm_alerts, vm_instances CASCADE;

CREATE TABLE vm_instances (
    vm_id    INT PRIMARY KEY,
    hostname VARCHAR(40) NOT NULL,
    state    VARCHAR(16) NOT NULL
);

CREATE TABLE vm_alerts (
    alert_id INT PRIMARY KEY,
    vm_id    INT NOT NULL REFERENCES vm_instances(vm_id),
    severity VARCHAR(16) NOT NULL,
    fired_at TIMESTAMP NOT NULL
);

INSERT INTO vm_instances (vm_id, hostname, state) VALUES
    (10, 'etl-worker-01', 'running'),
    (20, 'etl-worker-02', 'running'),
    (30, 'clickhouse-01', 'running'),
    (40, 'sandbox-old',   'stopped'),
    (50, 'airflow-web',   'running'),
    (60, 'superset-app',  'running');

INSERT INTO vm_alerts (alert_id, vm_id, severity, fired_at) VALUES
    (1, 10, 'critical', '2026-11-10 08:15:00'),
    (2, 10, 'warning',  '2026-11-10 09:00:00'),
    (3, 10, 'critical', '2026-11-10 14:40:00'),
    (4, 20, 'warning',  '2026-11-10 11:20:00'),
    (5, 30, 'critical', '2026-11-09 23:50:00'),
    (6, 30, 'critical', '2026-11-11 00:05:00'),
    (7, 40, 'critical', '2026-11-10 12:00:00'),
    (8, 50, 'critical', '2026-11-10 16:05:00');
```

**Ожидаемый результат:**

```text
 vm_id |   hostname    | critical_cnt |  last_critical_ts
-------+---------------+--------------+---------------------
    10 | etl-worker-01 |            2 | 2026-11-10 14:40:00
    50 | airflow-web   |            1 | 2026-11-10 16:05:00
    20 | etl-worker-02 |            0 | NULL
    30 | clickhouse-01 |            0 | NULL
    60 | superset-app  |            0 | NULL
```

---

[Оглавление модуля](README.md) | [01-02 ->](01-02-unscanned-manifest-parcels.md)

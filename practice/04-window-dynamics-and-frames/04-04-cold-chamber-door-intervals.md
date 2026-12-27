[Задачник](../README.md) / [Модуль 04](README.md)

# 04-04. Контроль времени открытого контура холодильных камер фармацевтического склада

**Уровень:** `Medium-`

Контроллеры холодильных камер фармсклада шлют телеметрию в таблицу `chamber_sensor_log`: номер записи `event_id`, код камеры `chamber_code`, метку времени `event_ts` (уникальную в пределах камеры) и тип сигнала `event_type`. В журнал приходят три вида записей: срабатывание геркона на открытие `'DOOR_OPEN'`, сигнал закрытия `'DOOR_CLOSE'` и регулярный температурный пинг `'TEMP_PING'`, который отправляется каждые несколько минут независимо от положения двери.

Служба качества проверяет каждый эпизод открытия двери. Пинги `'TEMP_PING'` состояние контура не меняют и при поиске границ открытия игнорируются. Для каждого события `'DOOR_OPEN'` найдите ближайшее следующее дверное событие (`'DOOR_OPEN'` или `'DOOR_CLOSE'`) в той же камере и определите статус эпизода `episode_status`:
- `'CLOSED'` - следующее дверное событие камеры имеет тип `'DOOR_CLOSE'`; запишите его время в `closed_at`, а в `open_minutes` укажите длительность открытого состояния в минутах, округленную до `1` знака после запятой;
- `'LOST_CLOSE_SIGNAL'` - следующим дверным событием камеры снова оказался `'DOOR_OPEN'` (сигнал закрытия потерялся), тогда `closed_at` и `open_minutes` равны `NULL`;
- `'STILL_OPEN'` - после этого открытия у камеры еще не было ни одного дверного события, `closed_at` и `open_minutes` также равны `NULL`.

Выведите `chamber_code`, `opened_at` (время события `'DOOR_OPEN'`), `closed_at`, `open_minutes`, `episode_status`. Отсортируйте строки по возрастанию `chamber_code`, затем по возрастанию `opened_at`.

```sql
DROP TABLE IF EXISTS chamber_sensor_log CASCADE;

CREATE TABLE chamber_sensor_log (
    event_id     INT PRIMARY KEY,
    chamber_code VARCHAR(16) NOT NULL,
    event_ts     TIMESTAMP NOT NULL,
    event_type   VARCHAR(16) NOT NULL,
    UNIQUE (chamber_code, event_ts)
);

INSERT INTO chamber_sensor_log
    (event_id, chamber_code, event_ts, event_type)
VALUES
    (1,  'CH-01', '2026-03-18 08:00:00', 'DOOR_OPEN'),
    (2,  'CH-01', '2026-03-18 08:05:00', 'TEMP_PING'),
    (3,  'CH-01', '2026-03-18 08:10:00', 'TEMP_PING'),
    (4,  'CH-01', '2026-03-18 08:12:00', 'DOOR_CLOSE'),
    (5,  'CH-01', '2026-03-18 09:30:00', 'DOOR_OPEN'),
    (6,  'CH-01', '2026-03-18 09:35:00', 'TEMP_PING'),
    (7,  'CH-01', '2026-03-18 09:48:00', 'DOOR_OPEN'),
    (8,  'CH-01', '2026-03-18 11:02:00', 'DOOR_CLOSE'),
    (9,  'CH-02', '2026-03-18 08:00:00', 'DOOR_CLOSE'),
    (10, 'CH-02', '2026-03-18 08:20:00', 'DOOR_OPEN'),
    (11, 'CH-02', '2026-03-18 08:27:00', 'DOOR_CLOSE'),
    (12, 'CH-02', '2026-03-18 11:40:00', 'DOOR_OPEN'),
    (13, 'CH-02', '2026-03-18 11:45:00', 'TEMP_PING');
```

**Ожидаемый результат:**

```text
 chamber_code |      opened_at      |      closed_at      | open_minutes |  episode_status
--------------+---------------------+---------------------+--------------+-------------------
 CH-01        | 2026-03-18 08:00:00 | 2026-03-18 08:12:00 |         12.0 | CLOSED
 CH-01        | 2026-03-18 09:30:00 | NULL                |         NULL | LOST_CLOSE_SIGNAL
 CH-01        | 2026-03-18 09:48:00 | 2026-03-18 11:02:00 |         74.0 | CLOSED
 CH-02        | 2026-03-18 08:20:00 | 2026-03-18 08:27:00 |          7.0 | CLOSED
 CH-02        | 2026-03-18 11:40:00 | NULL                |         NULL | STILL_OPEN
```

---

[<- 04-03](04-03-cdn-edge-rolling-latency.md) | [Оглавление модуля](README.md) | [04-05 ->](04-05-antifraud-rolling-24h-velocity.md) | [По слоям: 05-01 ->](../05-sessions-and-gaps-islands/05-01-web-clickstream-timeout-sessions.md)

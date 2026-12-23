[Задачник](../README.md) / [Модуль 03](README.md)

# 03-12. Мониторинг очередей брокера: глубина активных задач и первоочередная задача на контроль

**Уровень:** `Medium+`

Оркестратор фоновых воркеров пишет все переходы состояний задач в журнал `job_queue_events`: номер события `event_id`, идентификатор задачи `job_id`, очередь `queue_name`, приоритет `priority` (`1` - высший, `2` - средний, `3` - низший), тип события `event_type` (`'enqueued'`, `'started'`, `'completed'`, `'dead_letter'`) и время события `event_ts`.

Одна задача `job_id` проходит несколько событий по мере обработки. Текущий статус задачи и время перехода в него определяются по самой последней записи этой `job_id` (по наибольшему `event_ts`, а при совпадении времени - по наибольшему `event_id`). Активными считаются задачи, чей текущий статус равен `'enqueued'` или `'started'`; завершенные (`'completed'`) и отправленные в карантин (`'dead_letter'`) задачи больше не активны.

Постройте оперативную сводку по каждой очереди `queue_name`, в которой сейчас есть хотя бы одна активная задача:

- `active_jobs_cnt` - общее число активных задач очереди (`'enqueued'` и `'started'`);
- `queued_cnt` - число активных задач очереди, ожидающих запуска в статусе `'enqueued'`;
- `watch_job_id` и `watch_priority` - идентификатор и приоритет первоочередной задачи на контроль среди всех активных задач этой очереди (`'enqueued'` и `'started'`): выбирается активная задача с наивысшим приоритетом (`priority` по возрастанию), при равенстве приоритета - с самым ранним временем перехода в свой текущий статус (`event_ts` актуального события задачи по возрастанию), а далее - с меньшим `job_id`.

Выведите столбцы `queue_name`, `active_jobs_cnt`, `queued_cnt`, `watch_job_id`, `watch_priority`. Отсортируйте результат по возрастанию `queue_name`.

```sql
DROP TABLE IF EXISTS job_queue_events CASCADE;

CREATE TABLE job_queue_events (
    event_id   INT PRIMARY KEY,
    job_id     INT NOT NULL,
    queue_name VARCHAR(24) NOT NULL,
    priority   INT NOT NULL,
    event_type VARCHAR(16) NOT NULL,
    event_ts   TIMESTAMP NOT NULL
);

INSERT INTO job_queue_events
    (event_id, job_id, queue_name, priority, event_type, event_ts)
VALUES
    (1,  11, 'billing',       1, 'enqueued',    '2026-04-10 10:00:00'),
    (2,  12, 'billing',       1, 'enqueued',    '2026-04-10 10:03:00'),
    (3,  13, 'billing',       1, 'enqueued',    '2026-04-10 09:50:00'),
    (4,  11, 'billing',       1, 'started',     '2026-04-10 10:08:00'),
    (5,  13, 'billing',       1, 'started',     '2026-04-10 10:01:00'),
    (6,  13, 'billing',       1, 'completed',   '2026-04-10 10:01:00'),
    (7,  21, 'notifications', 1, 'enqueued',    '2026-04-10 09:30:00'),
    (8,  21, 'notifications', 1, 'dead_letter', '2026-04-10 09:35:00'),
    (9,  22, 'notifications', 2, 'enqueued',    '2026-04-10 09:40:00'),
    (10, 22, 'notifications', 2, 'started',     '2026-04-10 09:42:00'),
    (11, 31, 'reports',       1, 'enqueued',    '2026-04-10 08:00:00'),
    (12, 31, 'reports',       1, 'started',     '2026-04-10 08:01:00'),
    (13, 31, 'reports',       1, 'completed',   '2026-04-10 08:15:00'),
    (14, 41, 'webhooks',      3, 'enqueued',    '2026-04-10 10:05:00'),
    (15, 43, 'webhooks',      2, 'enqueued',    '2026-04-10 10:15:00'),
    (16, 42, 'webhooks',      2, 'enqueued',    '2026-04-10 10:15:00');
```

**Ожидаемый результат:**

```text
  queue_name   | active_jobs_cnt | queued_cnt | watch_job_id | watch_priority
---------------+-----------------+------------+--------------+----------------
 billing       |               2 |          1 |           12 |              1
 notifications |               1 |          0 |           22 |              2
 webhooks      |               3 |          3 |           42 |              2
```

---

[<- 03-11](03-11-regional-store-revenue-quartiles.md) | [Оглавление модуля](README.md)

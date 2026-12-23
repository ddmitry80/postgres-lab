[Задачник](../README.md) / [Модуль 01](README.md)

# 01-12. Сквозной аудит потерь микробатчей producer -> broker -> sink

**Уровень:** `Medium+`

Стриминговый конвейер доставляет микробатчи через три звена, и каждое звено пишет собственный журнал:

- `producer_batches` - сколько строк `produced_rows` отправил сервис-источник в батче `batch_id`;
- `broker_offsets` - сколько строк `accepted_rows` приняли отдельные партиции брокера по этому батчу (один батч раскладывается сразу по нескольким партициям, а при сетевом обрыве записей в брокере может не оказаться вовсе);
- `sink_commits` - попытки записи батча в целевое хранилище со статусами `'committed'` и `'aborted'` (учитывать в доставке можно только `'committed'`, откатившиеся транзакции `'aborted'` в приемнике не сохраняются).

По каждому `batch_id` из `producer_batches` сопоставьте исходное число строк `produced_rows`, суммарно принятое всеми партициями брокера `accepted_rows` (`0`, если записей нет) и суммарно записанное в приемник по успешным коммитам `written_rows` (`0`, если успешных коммитов нет). Оставьте в отчете только те батчи, где эти три числа не равны между собой, и определите звено первой аномалии `failure_stage`:

- `'broker_loss'` - если уже `accepted_rows` отличается от `produced_rows`;
- `'sink_loss'` - если брокер принял ровно `produced_rows`, но `written_rows` разошелся с этим числом.

Выведите `batch_id`, `topic_name`, `produced_rows`, `accepted_rows`, `written_rows`, `failure_stage`. Отсортируйте строки по возрастанию `batch_id`.

```sql
DROP TABLE IF EXISTS
    sink_commits, broker_offsets, producer_batches
CASCADE;

CREATE TABLE producer_batches (
    batch_id      VARCHAR(16) PRIMARY KEY,
    topic_name    VARCHAR(32) NOT NULL,
    produced_rows INT NOT NULL
);

CREATE TABLE broker_offsets (
    batch_id      VARCHAR(16) NOT NULL
        REFERENCES producer_batches(batch_id),
    partition_id  INT NOT NULL,
    accepted_rows INT NOT NULL,
    PRIMARY KEY (batch_id, partition_id)
);

CREATE TABLE sink_commits (
    commit_id    INT PRIMARY KEY,
    batch_id     VARCHAR(16) NOT NULL
        REFERENCES producer_batches(batch_id),
    commit_state VARCHAR(16) NOT NULL,
    written_rows INT NOT NULL
);

INSERT INTO producer_batches (
    batch_id, topic_name, produced_rows
) VALUES
    ('B-101', 'orders_cdc',   1000),
    ('B-102', 'orders_cdc',   800),
    ('B-103', 'payments_cdc', 500),
    ('B-104', 'payments_cdc', 400),
    ('B-105', 'clicks_raw',   1200);

INSERT INTO broker_offsets (
    batch_id, partition_id, accepted_rows
) VALUES
    ('B-101', 0, 600),
    ('B-101', 1, 400),
    ('B-102', 0, 450),
    ('B-102', 1, 300),
    ('B-103', 0, 250),
    ('B-103', 1, 250),
    ('B-105', 0, 1200);

INSERT INTO sink_commits (
    commit_id, batch_id, commit_state, written_rows
) VALUES
    (1, 'B-101', 'aborted',   1000),
    (2, 'B-101', 'committed', 600),
    (3, 'B-101', 'committed', 400),
    (4, 'B-102', 'committed', 750),
    (5, 'B-103', 'aborted',   200),
    (6, 'B-103', 'committed', 300),
    (7, 'B-105', 'aborted',   1200);
```

**Ожидаемый результат:**

```text
 batch_id |  topic_name  | produced_rows | accepted_rows | written_rows | failure_stage
----------+--------------+---------------+---------------+--------------+---------------
 B-102    | orders_cdc   |           800 |           750 |          750 | broker_loss
 B-103    | payments_cdc |           500 |           500 |          300 | sink_loss
 B-104    | payments_cdc |           400 |             0 |            0 | broker_loss
 B-105    | clicks_raw   |          1200 |          1200 |            0 | sink_loss
```

---

[<- 01-11](01-11-active-underpaid-subscriptions.md) | [Оглавление модуля](README.md)

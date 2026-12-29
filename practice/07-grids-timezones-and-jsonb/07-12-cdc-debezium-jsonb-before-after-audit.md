[Задачник](../README.md) / [Модуль 07](README.md)

# 07-12. Аудит кошельков по сырому потоку конвертов Debezium CDC в JSONB

**Уровень:** `Medium+`

Команда финансовой безопасности расследует движения средств по сырому журналу логической репликации таблицы кошельков `stg_debezium_wallets`: порядковый номер сообщения из брокера `seq_id`, позиция транзакции в журнале базы-источника `lsn` и JSON-конверт изменения `envelope` (колонка допускает `NULL`). В стандартных сообщениях коннектора Debezium внутри `envelope` записаны код операции `op` и объекты состояния строки до и после транзакции - `before` и `after`:

- при чтении начального снимка (`op = 'r'`) и создании нового кошелька (`op = 'c'`) поле `before` содержит JSON `null`, а в `after` лежит объект с числовым идентификатором `wallet_id`, балансом в центах `balance_cents` и строковым статусом `state`;
- при обновлении строки (`op = 'u'`) заполнены оба объекта `before` и `after`, причем часть обновлений меняет только статус `state` (например, блокировка из `'ACTIVE'` в `'FROZEN'`), оставляя `balance_cents` прежним;
- при физическом удалении строки (`op = 'd'`) поле `after` равно JSON `null`, а последнее состояние кошелька перед удалением находится в объекте `before`.

При построении витрины аудита учтите три особенности потока Kafka + Debezium:

- следом за удалением коннектор пишет служебные tombstone-сообщения для компакции топика с `envelope IS NULL` - их нужно игнорировать;
- доставка из брокера работает в режиме at-least-once, поэтому одно и то же событие с одинаковым `lsn` может записаться под разными `seq_id`: дубли по `lsn` нужно схлопнуть до расчета метрик, оставив запись с наименьшим `seq_id`, а хронологию событий кошелька выстраивать строго по возрастанию `lsn`;
- удаление строки (`op = 'd'`) фактически обнуляет баланс кошелька в базе-источнике с `before.balance_cents` до нуля, а итоговым статусом удаленного кошелька в витрине аудита должна стать строка `'DELETED'`.

По каждому `wallet_id`, встретившемуся в CDC-событиях, рассчитайте:
- `wallet_id` - идентификатор кошелька (`INT`);
- `cdc_events_cnt` - количество уникальных по `lsn` событий этого кошелька;
- `large_jumps_cnt` - сколько раз на уникальных операциях обновления (`op = 'u'`) абсолютная величина скачка баланса (`|after.balance_cents - before.balance_cents|`) составила `100000` центов и более (от `$1000.00`);
- `net_flow_usd` - суммарное чистое изменение баланса по всем уникальным событиям кошелька в долларах (`NUMERIC(12, 2)`, центы делятся на `100.0`: для `'r'` и `'c'` вклад равен `+after.balance_cents`, для `'u'` вклад равен `after.balance_cents - before.balance_cents`, для `'d'` вклад равен `-before.balance_cents`);
- `latest_state` - значение `state` из самого последнего по `lsn` события кошелька (или `'DELETED'`, если последним по `lsn` событием было `'d'`).

Отсортируйте результат по возрастанию `wallet_id`.

```sql
DROP TABLE IF EXISTS stg_debezium_wallets CASCADE;

CREATE TABLE stg_debezium_wallets (
    seq_id   INT PRIMARY KEY,
    lsn      BIGINT NOT NULL,
    envelope JSONB
);

INSERT INTO stg_debezium_wallets (seq_id, lsn, envelope) VALUES
    (1, 50010, '{
      "op": "r",
      "before": null,
      "after": {"wallet_id": 101, "balance_cents": 50000, "state": "ACTIVE"}
    }'),
    (2, 50020, '{
      "op": "u",
      "before": {"wallet_id": 101, "balance_cents": 50000, "state": "ACTIVE"},
      "after": {"wallet_id": 101, "balance_cents": 170000, "state": "ACTIVE"}
    }'),
    (3, 50020, '{
      "op": "u",
      "before": {"wallet_id": 101, "balance_cents": 50000, "state": "ACTIVE"},
      "after": {"wallet_id": 101, "balance_cents": 170000, "state": "ACTIVE"}
    }'),
    (4, 50030, '{
      "op": "u",
      "before": {"wallet_id": 101, "balance_cents": 170000, "state": "ACTIVE"},
      "after": {"wallet_id": 101, "balance_cents": 290000, "state": "ACTIVE"}
    }'),
    (5, 50050, '{
      "op": "u",
      "before": {"wallet_id": 101, "balance_cents": 190000, "state": "ACTIVE"},
      "after": {"wallet_id": 101, "balance_cents": 190000, "state": "FROZEN"}
    }'),
    (6, 50040, '{
      "op": "u",
      "before": {"wallet_id": 101, "balance_cents": 290000, "state": "ACTIVE"},
      "after": {"wallet_id": 101, "balance_cents": 190000, "state": "ACTIVE"}
    }'),
    (7, 50110, '{
      "op": "c",
      "before": null,
      "after": {"wallet_id": 102, "balance_cents": 150000, "state": "ACTIVE"}
    }'),
    (8, 50120, '{
      "op": "u",
      "before": {"wallet_id": 102, "balance_cents": 150000, "state": "ACTIVE"},
      "after": {"wallet_id": 102, "balance_cents": 124950, "state": "ACTIVE"}
    }'),
    (9, 50130, '{
      "op": "d",
      "before": {"wallet_id": 102, "balance_cents": 124950, "state": "ACTIVE"},
      "after": null
    }'),
    (10, 50131, NULL),
    (11, 50210, '{
      "op": "u",
      "before": {"wallet_id": 103, "balance_cents": 80000, "state": "ACTIVE"},
      "after": {"wallet_id": 103, "balance_cents": 35025, "state": "VERIFIED"}
    }');
```

**Ожидаемый результат:**

```text
 wallet_id | cdc_events_cnt | large_jumps_cnt | net_flow_usd | latest_state
-----------+----------------+-----------------+--------------+--------------
       101 |              5 |               3 |      1900.00 | FROZEN
       102 |              3 |               0 |         0.00 | DELETED
       103 |              1 |               0 |      -449.75 | VERIFIED
```

---

[<- 07-11](07-11-cloud-billing-hourly-grid-proration-tz.md) | [Оглавление модуля](README.md)

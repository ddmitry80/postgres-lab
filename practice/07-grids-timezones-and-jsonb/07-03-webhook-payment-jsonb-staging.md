[Задачник](../README.md) / [Модуль 07](README.md)

# 07-03. Разбор сырых JSONB-вебхуков эквайринга с разнобоем пустых полей в слое stg

**Уровень:** `Medium-`

Инженеры данных платежного сервиса перекладывают входящие уведомления от банка-эквайера из сырого буфера в очищенную таблицу транзакций `ods`. Сырые пакеты хранятся в таблице `stg_acquiring_webhooks`: идентификатор пакета `webhook_id`, время приема `received_at` и тело уведомления `raw_event` в формате `JSONB`.

В корне каждого JSON-документа записан строковый номер транзакции `tx_id` и вложенный объект `payment` со статусом операции `status` (`'captured'`, `'declined'` или промежуточный `'pending'`) и суммой в копейках `amount_minor`. Промежуточные уведомления со статусом `'pending'` в целевую витрину переносить не нужно.

Дополнительно в документе может приходить вложенный объект `card` с двухбуквенным кодом страны банка-эмитента `issuer_country`. На практике неизвестная страна приходит от шлюза по-разному: блок `card` может отсутствовать в документе, поле `issuer_country` внутри `card` может содержать JSON-значение `null` либо пустую строку `""`. Все такие случаи в витрине должны приводиться к единой метке `'UNKNOWN'`.

Выведите для финальных уведомлений со статусами `'captured'` и `'declined'`:
- `webhook_id` - идентификатор вебхука;
- `tx_id` - строковый идентификатор транзакции;
- `payment_status` - статус платежа из блока `payment`;
- `issuer_country` - двухбуквенный код страны эмитента либо `'UNKNOWN'`, если страна не указана;
- `amount_rub` - сумму операции в рублях с копейками (`NUMERIC(12,2)`), полученную делением `amount_minor` на `100` без потери дробной части.

Отсортируйте результат по возрастанию `webhook_id`.

> Если вы впервые разбираете поля JSONB в PostgreSQL, загляните в короткую справку по операторам в [оглавлении модуля](README.md).

```sql
DROP TABLE IF EXISTS stg_acquiring_webhooks CASCADE;

CREATE TABLE stg_acquiring_webhooks (
    webhook_id  INT PRIMARY KEY,
    received_at TIMESTAMP NOT NULL,
    raw_event   JSONB NOT NULL
);

INSERT INTO stg_acquiring_webhooks (webhook_id, received_at, raw_event)
VALUES
    (501, '2026-06-02 10:00:05', '{
        "tx_id": "tx_9001",
        "payment": {"status": "captured", "amount_minor": 125050},
        "card": {"issuer_country": "RU"}
    }'::JSONB),
    (502, '2026-06-02 10:01:12', '{
        "tx_id": "tx_9002",
        "payment": {"status": "pending", "amount_minor": 125050},
        "card": {"issuer_country": "RU"}
    }'::JSONB),
    (503, '2026-06-02 10:02:40', '{
        "tx_id": "tx_9003",
        "payment": {"status": "captured", "amount_minor": 4999},
        "card": {"issuer_country": "KZ"}
    }'::JSONB),
    (504, '2026-06-02 10:03:18', '{
        "tx_id": "tx_9004",
        "payment": {"status": "declined", "amount_minor": 35000}
    }'::JSONB),
    (505, '2026-06-02 10:05:30', '{
        "tx_id": "tx_9005",
        "payment": {"status": "captured", "amount_minor": 99},
        "card": {"issuer_country": null}
    }'::JSONB),
    (506, '2026-06-02 10:06:11', '{
        "tx_id": "tx_9006",
        "payment": {"status": "declined", "amount_minor": 15025},
        "card": {"issuer_country": ""}
    }'::JSONB);
```

**Ожидаемый результат:**

```text
 webhook_id |  tx_id  | payment_status | issuer_country | amount_rub
------------+---------+----------------+----------------+------------
        501 | tx_9001 | captured       | RU             |    1250.50
        503 | tx_9003 | captured       | KZ             |      49.99
        504 | tx_9004 | declined       | UNKNOWN        |     350.00
        505 | tx_9005 | captured       | UNKNOWN        |       0.99
        506 | tx_9006 | declined       | UNKNOWN        |     150.25
```

---

[<- 07-02](07-02-cinema-chain-local-boxoffice-day.md) | [Оглавление модуля](README.md) | [07-04 ->](07-04-grocery-receipt-items-jsonb-unnest.md)

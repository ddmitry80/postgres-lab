[Задачник](../README.md) / [Модуль 08](README.md)

# 08-01. Ревью сводки открытий по активным пуш-рассылкам

**Уровень:** `Medium-`

Команда мобильного маркетинга собирает витрину эффективности по справочнику пуш-кампаний `push_campaigns` и сырому журналу клиентских событий `push_events` (типы `'SENT'`, `'OPEN'`, `'DISMISS'`). В отчет должны попасть все активные рассылки (`is_active = TRUE`): для каждой нужно посчитать количество открытий (`event_type = 'OPEN'`) и время самого позднего открытия.

Выключенные кампании (`is_active = FALSE`) из выборки исключаются. Если по активной рассылке еще не было ни одного открытия (приходили только доставки `'SENT'` и смахивания `'DISMISS'` или записей в журнале нет совсем), кампания все равно должна остаться в сводке со счетчиком `0` и значением `NULL` в дате последнего открытия.

Выведите столбцы `campaign_id`, `campaign_name`, `opens_cnt`, `last_open_at`. Отсортируйте результат по убыванию `opens_cnt`, а при равенстве - по возрастанию `campaign_id`.

Стажер подготовил запрос ниже, но его выдача расходится с бизнес-требованиями. На ревью пришлите короткое объяснение своими словами, в чем именно ошибся стажер, и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS push_events, push_campaigns CASCADE;

CREATE TABLE push_campaigns (
    campaign_id   INT PRIMARY KEY,
    campaign_name VARCHAR(50) NOT NULL,
    is_active     BOOLEAN NOT NULL
);

CREATE TABLE push_events (
    event_id    INT PRIMARY KEY,
    campaign_id INT NOT NULL REFERENCES push_campaigns(campaign_id),
    user_id     INT NOT NULL,
    event_type  VARCHAR(16) NOT NULL,
    occurred_at TIMESTAMP NOT NULL
);

INSERT INTO push_campaigns (campaign_id, campaign_name, is_active) VALUES
    (101, 'Весенний кешбэк',    TRUE),
    (102, 'Продление подписки', TRUE),
    (103, 'Архивный промокод',  FALSE),
    (104, 'Ночной сейл',        TRUE),
    (105, 'Бонус за отзыв',     TRUE);

INSERT INTO push_events (event_id, campaign_id, user_id, event_type, occurred_at)
VALUES
    (1, 101, 501, 'SENT',    '2026-04-05 10:00:00'),
    (2, 101, 501, 'OPEN',    '2026-04-05 10:15:00'),
    (3, 101, 502, 'OPEN',    '2026-04-05 18:40:00'),
    (4, 102, 503, 'SENT',    '2026-04-05 12:00:00'),
    (5, 102, 503, 'DISMISS', '2026-04-05 12:03:00'),
    (6, 103, 504, 'OPEN',    '2026-04-05 15:20:00'),
    (7, 104, 505, 'SENT',    '2026-04-06 00:01:00'),
    (8, 104, 505, 'OPEN',    '2026-04-06 00:12:00');
```

**Запрос стажера:**

```sql
SELECT
    c.campaign_id,
    c.campaign_name,
    COUNT(*) AS opens_cnt,
    MAX(e.occurred_at) AS last_open_at
FROM push_campaigns AS c
LEFT JOIN push_events AS e ON e.campaign_id = c.campaign_id
WHERE c.is_active = TRUE
  AND e.event_type = 'OPEN'
GROUP BY c.campaign_id, c.campaign_name
ORDER BY opens_cnt DESC, c.campaign_id ASC;
```

**Ожидаемый результат:**

```text
 campaign_id |   campaign_name    | opens_cnt |    last_open_at
-------------+--------------------+-----------+---------------------
         101 | Весенний кешбэк    |         2 | 2026-04-05 18:40:00
         104 | Ночной сейл        |         1 | 2026-04-06 00:12:00
         102 | Продление подписки |         0 | NULL
         105 | Бонус за отзыв     |         0 | NULL
```

---

[Оглавление модуля](README.md) | [08-02 ->](08-02-on-duty-free-couriers-review.md)

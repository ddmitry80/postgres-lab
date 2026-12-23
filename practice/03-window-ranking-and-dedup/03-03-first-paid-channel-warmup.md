[Задачник](../README.md) / [Модуль 03](README.md)

# 03-03. Первый платный канал привлечения клиента и длина прогрева

**Уровень:** `Medium-`

Маркетинговая платформа фиксирует все визиты пользователей в таблице `touchpoints`: идентификатор визита `visit_id`, клиента `client_id`, время касания `visit_ts`, канал `utm_medium` (`'organic'`, `'cpc'`, `'email'`, `'social'`) и название кампании `utm_campaign` (для органических заходов может быть `NULL`). Хронологический порядок визитов одного клиента всегда определяется по возрастанию `visit_ts`, а при совпадении времени - по возрастанию `visit_id`.

Команде аналитики нужно оценить, сколько касаний требуется клиенту до первого платного перехода. Для каждого клиента, у которого в истории есть хотя бы один платный визит (`utm_medium <> 'organic'`), найдите его самый первый платный визит и определите, каким по счету общим визитом клиента он стал в полной истории этого клиента (начиная с `1`, с учетом всех предшествующих органических заходов). Клиентов, у которых были только органические визиты, выводить не нужно.

Выведите столбцы `client_id`, `first_paid_medium` (значение `utm_medium` найденного визита), `utm_campaign`, `touch_number` (порядковый номер этого визита в полной истории клиента). Отсортируйте результат по возрастанию `client_id`.

```sql
DROP TABLE IF EXISTS touchpoints CASCADE;

CREATE TABLE touchpoints (
    visit_id     INT PRIMARY KEY,
    client_id    INT NOT NULL,
    visit_ts     TIMESTAMP NOT NULL,
    utm_medium   VARCHAR(16) NOT NULL,
    utm_campaign VARCHAR(40)
);

INSERT INTO touchpoints
    (visit_id, client_id, visit_ts, utm_medium, utm_campaign)
VALUES
    (1,  10, '2026-03-01 09:00:00', 'organic', NULL),
    (2,  10, '2026-03-02 14:20:00', 'organic', NULL),
    (3,  10, '2026-03-04 11:10:00', 'cpc',     'search_core'),
    (4,  10, '2026-03-05 18:00:00', 'email',   'welcome_chain'),
    (5,  20, '2026-03-01 12:00:00', 'cpc',     'brand_exact'),
    (6,  20, '2026-03-01 12:00:00', 'social',  'feed_retarget'),
    (7,  30, '2026-03-02 10:00:00', 'organic', NULL),
    (8,  30, '2026-03-06 16:30:00', 'organic', NULL),
    (9,  40, '2026-03-03 15:00:00', 'organic', NULL),
    (10, 40, '2026-03-03 15:00:00', 'email',   'digest_mar'),
    (11, 40, '2026-03-07 09:30:00', 'organic', NULL),
    (12, 50, '2026-03-01 08:00:00', 'organic', NULL),
    (13, 50, '2026-03-02 08:00:00', 'organic', NULL),
    (14, 50, '2026-03-03 08:00:00', 'organic', NULL),
    (15, 50, '2026-03-08 19:45:00', 'social',  'lookalike_de');
```

**Ожидаемый результат:**

```text
 client_id | first_paid_medium | utm_campaign | touch_number
-----------+-------------------+--------------+--------------
        10 | cpc               | search_core  |            3
        20 | cpc               | brand_exact  |            1
        40 | email             | digest_mar   |            2
        50 | social            | lookalike_de |            4
```

---

[<- 03-02](03-02-regional-seller-prize-tiers.md) | [Оглавление модуля](README.md) | [03-04 ->](03-04-top-memory-queries-by-pool.md)

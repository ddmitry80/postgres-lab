[Задачник](../README.md) / [Модуль 04](README.md)

# 04-08. Сжатие журнала опроса фича-флагов до интервалов реальных изменений конфигурации

**Уровень:** `Medium`

Агент телеметрии каждые несколько минут опрашивает сервер конфигураций и записывает снимок состояния каждого фича-флага в таблицу `flag_config_polls`, даже когда настройки не менялись. В каждой строке хранятся контур `env_name`, ключ флага `flag_key`, отметка опроса `polled_at`, процент раскатки `rollout_pct` (`NULL`, когда процентная раскатка отключена и флаг работает только по белому списку) и аварийный рубильник `kill_switch` (в консоли `psql` булев тип выводится как `t` и `f`).

Схлопните холостые повторы и соберите историю реальных конфигурационных эпох отдельно по каждой паре `(env_name, flag_key)`:

- новая эпоха открывается на самом первом по времени снимке флага в контуре, а дальше - только на тех снимках, где `rollout_pct` или `kill_switch` отличаются от непосредственно предшествующего снимка этой же пары `(env_name, flag_key)`;
- переходы `NULL -> число` и `число -> NULL` в поле `rollout_pct` считаются изменением конфигурации, тогда как повтор `NULL -> NULL` при неизменном `kill_switch` остается холостым снимком и новую эпоху не открывает;
- `effective_from` равен `polled_at` снимка, открывшего эпоху, а `effective_to` равен `polled_at` начала следующей эпохи этой же пары `(env_name, flag_key)` либо `NULL` для текущей активной эпохи.

Выведите столбцы `env_name`, `flag_key`, `effective_from`, `effective_to`, `rollout_pct`, `kill_switch`. Отсортируйте результат по возрастанию `env_name`, `flag_key`, `effective_from`.

```sql
DROP TABLE IF EXISTS flag_config_polls CASCADE;

CREATE TABLE flag_config_polls (
    env_name    VARCHAR(16) NOT NULL,
    flag_key    VARCHAR(32) NOT NULL,
    polled_at   TIMESTAMP NOT NULL,
    rollout_pct INT,
    kill_switch BOOLEAN NOT NULL,
    PRIMARY KEY (env_name, flag_key, polled_at)
);

INSERT INTO flag_config_polls
    (env_name, flag_key, polled_at, rollout_pct, kill_switch)
VALUES
    ('prod',    'checkout_v2',  '2026-04-15 10:00:00', NULL, false),
    ('prod',    'checkout_v2',  '2026-04-15 10:05:00', NULL, false),
    ('prod',    'checkout_v2',  '2026-04-15 10:10:00', 25,   false),
    ('prod',    'checkout_v2',  '2026-04-15 10:15:00', 25,   false),
    ('prod',    'checkout_v2',  '2026-04-15 10:20:00', NULL, false),
    ('prod',    'checkout_v2',  '2026-04-15 10:25:00', NULL, false),
    ('prod',    'checkout_v2',  '2026-04-15 10:30:00', NULL, true),
    ('prod',    'smart_search', '2026-04-15 10:00:00', 100,  false),
    ('prod',    'smart_search', '2026-04-15 10:05:00', 100,  false),
    ('staging', 'checkout_v2',  '2026-04-15 10:00:00', 50,   false),
    ('staging', 'checkout_v2',  '2026-04-15 10:05:00', 50,   false),
    ('staging', 'checkout_v2',  '2026-04-15 10:10:00', 100,  false);
```

**Ожидаемый результат:**

```text
 env_name |   flag_key   |   effective_from    |    effective_to     | rollout_pct | kill_switch
----------+--------------+---------------------+---------------------+-------------+-------------
 prod     | checkout_v2  | 2026-04-15 10:00:00 | 2026-04-15 10:10:00 |        NULL | f
 prod     | checkout_v2  | 2026-04-15 10:10:00 | 2026-04-15 10:20:00 |          25 | f
 prod     | checkout_v2  | 2026-04-15 10:20:00 | 2026-04-15 10:30:00 |        NULL | f
 prod     | checkout_v2  | 2026-04-15 10:30:00 | NULL                |        NULL | t
 prod     | smart_search | 2026-04-15 10:00:00 | NULL                |         100 | f
 staging  | checkout_v2  | 2026-04-15 10:00:00 | 2026-04-15 10:10:00 |          50 | f
 staging  | checkout_v2  | 2026-04-15 10:10:00 | NULL                |         100 | f
```

---

[<- 04-07](04-07-orderbook-three-price-levels.md) | [Оглавление модуля](README.md) | [04-09 ->](04-09-fx-settlement-forward-fill.md) | [По слоям: 05-05 ->](../05-sessions-and-gaps-islands/05-05-campaign-attribution-session-split.md)

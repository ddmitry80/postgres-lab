[Задачник](../README.md) / [Модуль 07](README.md)

# 07-11. Посуточная аллокация облачных GPU-сессий в биллинговых часовых поясах клиентов

**Уровень:** `Medium+`

Облачный провайдер сдает выделенные GPU-серверы клиентам из разных регионов и формирует ежедневные биллинговые акты за окно из трех локальных дат клиента: с `2026-04-10` по `2026-04-12` включительно. В справочнике `cloud_accounts` для каждого клиента `account_id` указаны название `account_name` и договорной часовой пояс закрытия расчетных суток `billing_tz` (`'Europe/Kaliningrad'`, `'Europe/Moscow'`, `'Asia/Tokyo'`, `'UTC'`). В журнале запусков `gpu_sessions` хранятся идентификатор сессии `session_id`, код клиента `account_id`, старт аренды `started_at`, момент остановки `stopped_at` (`NULL`, если сервер продолжает работать к моменту выгрузки) и почасовой тариф в долларах `hourly_rate_usd`.

Финансовая витрина разрезает время аренды строго по границам локальных суток каждого клиента в его поясе `billing_tz` (от локальной полуночи `00:00:00` этой даты до локальной полуночи `00:00:00` следующей даты):

- для незавершенных сессий с пустым `stopped_at` начисление ограничивается глобальной точкой среза отчета `'2026-04-13 12:00:00+00'` (если сессия стартовала уже после окончания локальных суток `2026-04-12` клиента, в окно отчета она не попадает);
- время работы каждой сессии внутри конкретных локальных суток переводится в часы, а стоимость считается как произведение этих часов на ставку `hourly_rate_usd`; затем часы и начисления всех сессий клиента за эти локальные сутки суммируются и округляются до двух знаков после запятой;
- если в какие-то локальные сутки окна `2026-04-10 .. 2026-04-12` у клиента не работала ни одна сессия, строка за эту дату все равно остается в отчете с нулями `0.00`.

Для каждого клиента из `cloud_accounts` и каждой из трех его локальных дат выведите:
- `account_id` - идентификатор клиентского аккаунта;
- `account_name` - название клиента;
- `local_billing_day` - локальная биллинговая дата клиента (`DATE` от `2026-04-10` до `2026-04-12`);
- `gpu_hours` - суммарное время работы GPU-сессий внутри этих локальных суток в часах (`NUMERIC(10, 2)`);
- `daily_charge_usd` - итоговая сумма начислений за эти локальные сутки в долларах (`NUMERIC(12, 2)`).

Отсортируйте результат по возрастанию `account_id`, а внутри клиента - по возрастанию `local_billing_day`.

```sql
DROP TABLE IF EXISTS gpu_sessions CASCADE;
DROP TABLE IF EXISTS cloud_accounts CASCADE;

CREATE TABLE cloud_accounts (
    account_id   INT PRIMARY KEY,
    account_name VARCHAR(30) NOT NULL,
    billing_tz   VARCHAR(40) NOT NULL
);

CREATE TABLE gpu_sessions (
    session_id      INT PRIMARY KEY,
    account_id      INT NOT NULL REFERENCES cloud_accounts (account_id),
    started_at      TIMESTAMPTZ NOT NULL,
    stopped_at      TIMESTAMPTZ,
    hourly_rate_usd NUMERIC(10, 2) NOT NULL
);

INSERT INTO cloud_accounts (account_id, account_name, billing_tz) VALUES
    (1, 'Baltic Lab',     'Europe/Kaliningrad'),
    (2, 'Moscow Vision',  'Europe/Moscow'),
    (3, 'Tokyo Robotics', 'Asia/Tokyo'),
    (4, 'Idle Sandbox',   'UTC');

INSERT INTO gpu_sessions
    (session_id, account_id, started_at, stopped_at, hourly_rate_usd)
VALUES
    (101, 1, '2026-04-10 16:00:00+00', NULL,                      4.00),
    (102, 1, '2026-04-12 22:30:00+00', NULL,                     10.00),
    (201, 2, '2026-04-09 22:00:00+00', '2026-04-10 01:30:00+00',  2.50),
    (202, 2, '2026-04-10 10:00:00+00', '2026-04-10 13:30:00+00',  2.50),
    (203, 2, '2026-04-12 19:30:00+00', '2026-04-12 22:15:00+00',  6.00),
    (301, 3, '2026-04-09 14:00:00+00', '2026-04-09 16:30:00+00',  8.00),
    (302, 3, '2026-04-11 01:00:00+00', '2026-04-11 01:45:00+00',  4.25);
```

**Ожидаемый результат:**

```text
 account_id |  account_name  | local_billing_day | gpu_hours | daily_charge_usd
------------+----------------+-------------------+-----------+------------------
          1 | Baltic Lab     | 2026-04-10        |      6.00 |            24.00
          1 | Baltic Lab     | 2026-04-11        |     24.00 |            96.00
          1 | Baltic Lab     | 2026-04-12        |     24.00 |            96.00
          2 | Moscow Vision  | 2026-04-10        |      7.00 |            17.50
          2 | Moscow Vision  | 2026-04-11        |      0.00 |             0.00
          2 | Moscow Vision  | 2026-04-12        |      1.50 |             9.00
          3 | Tokyo Robotics | 2026-04-10        |      1.50 |            12.00
          3 | Tokyo Robotics | 2026-04-11        |      0.75 |             3.19
          3 | Tokyo Robotics | 2026-04-12        |      0.00 |             0.00
          4 | Idle Sandbox   | 2026-04-10        |      0.00 |             0.00
          4 | Idle Sandbox   | 2026-04-11        |      0.00 |             0.00
          4 | Idle Sandbox   | 2026-04-12        |      0.00 |             0.00
```

---

[<- 07-10](07-10-marketplace-order-jsonb-patch-reconstruction.md) | [Оглавление модуля](README.md) | [07-12 ->](07-12-cdc-debezium-jsonb-before-after-audit.md)

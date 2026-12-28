[Задачник](../README.md) / [Модуль 06](README.md)

# 06-08. Привязка сбоев POS-терминалов к версии прошивки с учетом сервисного сброса

**Уровень:** `Medium`

Инженеры эксплуатации платежной сети проверяют стабильность релизов встроенного ПО на парке кассовых POS-терминалов. Журнал операций с прошивками хранится в таблице `terminal_firmware_log` (`log_id`, код устройства `terminal_id`, отметка операции `logged_at`, тип операции `op_type` и версия `firmware_ver`), а поток аварийных перезагрузок - в таблице `terminal_crashes` (`crash_id`, код устройства `terminal_id`, время сбоя `crashed_at` и код ошибки `err_code`).

В журнале `terminal_firmware_log` встречаются два типа событий:

- `'OTA_INSTALL'` - штатная установка обновления по сети, где в поле `firmware_ver` записана установленная версия (например, `'v3.2.0'`);
- `'FACTORY_RESET'` - аппаратный сброс терминала в сервисном центре к базовому заводскому образу `'v1.0.0-factory'`, при котором агент обслуживания присылает в колонке `firmware_ver` значение `NULL`.

Для каждого зарегистрированного сбоя определите версию прошивки `active_firmware`, реально работавшую на устройстве в момент `crashed_at`:

1. Берется самая последняя по времени запись этого же терминала из `terminal_firmware_log` с условием `logged_at <= crashed_at`.
2. Если у найденной записи тип `'OTA_INSTALL'`, на терминале стояла указанная в ней `firmware_ver`.
3. Если последней операцией перед сбоем оказался `'FACTORY_RESET'`, прежние сетевые обновления стерты и на терминале работала заводская прошивка `'v1.0.0-factory'`.
4. Если к моменту `crashed_at` у терминала еще не было ни одной записи в `terminal_firmware_log`, прошивка получает метку `'unknown'`.

Соберите сводку аварийности по версиям `active_firmware` (в отчет входят только те версии, на которых зафиксирован хотя бы один сбой):

- `active_firmware` - версия прошивки на момент сбоя;
- `crashes_cnt` - общее число сбоев на этой версии;
- `terminals_cnt` - число уникальных терминалов, сбоивших на этой версии.

Отсортируйте результат по убыванию `crashes_cnt`, а при равенстве - по возрастанию `active_firmware`.

```sql
DROP TABLE IF EXISTS terminal_crashes CASCADE;
DROP TABLE IF EXISTS terminal_firmware_log CASCADE;

CREATE TABLE terminal_firmware_log (
    log_id       INT PRIMARY KEY,
    terminal_id  VARCHAR(16) NOT NULL,
    logged_at    TIMESTAMP NOT NULL,
    op_type      VARCHAR(16) NOT NULL,
    firmware_ver VARCHAR(20),
    UNIQUE (terminal_id, logged_at)
);

CREATE TABLE terminal_crashes (
    crash_id    INT PRIMARY KEY,
    terminal_id VARCHAR(16) NOT NULL,
    crashed_at  TIMESTAMP NOT NULL,
    err_code    VARCHAR(16) NOT NULL
);

INSERT INTO terminal_firmware_log
    (log_id, terminal_id, logged_at, op_type, firmware_ver)
VALUES
    (1, 'POS-101', '2026-02-01 09:00:00', 'OTA_INSTALL',   'v3.1.0'),
    (2, 'POS-101', '2026-02-05 03:00:00', 'OTA_INSTALL',   'v3.2.0'),
    (3, 'POS-101', '2026-02-07 11:00:00', 'FACTORY_RESET', NULL),
    (4, 'POS-101', '2026-02-10 04:00:00', 'OTA_INSTALL',   'v3.2.1'),
    (5, 'POS-102', '2026-02-03 08:00:00', 'OTA_INSTALL',   'v3.2.0'),
    (6, 'POS-104', '2026-02-01 10:00:00', 'OTA_INSTALL',   'v3.1.0'),
    (7, 'POS-104', '2026-02-04 18:00:00', 'OTA_INSTALL',   'v3.2.0'),
    (8, 'POS-104', '2026-02-06 10:00:00', 'FACTORY_RESET', NULL),
    (9, 'POS-104', '2026-02-06 12:00:00', 'OTA_INSTALL',   'v3.1.0');

INSERT INTO terminal_crashes
    (crash_id, terminal_id, crashed_at, err_code)
VALUES
    (101, 'POS-101', '2026-02-06 14:20:00', 'E_MEM'),
    (102, 'POS-101', '2026-02-08 10:05:00', 'E_NET'),
    (103, 'POS-101', '2026-02-08 16:40:00', 'E_NET'),
    (104, 'POS-102', '2026-02-02 12:00:00', 'E_BOOT'),
    (105, 'POS-102', '2026-02-04 19:30:00', 'E_MEM'),
    (106, 'POS-102', '2026-02-05 09:15:00', 'E_MEM'),
    (107, 'POS-103', '2026-02-09 15:10:00', 'E_TLS'),
    (108, 'POS-104', '2026-02-04 18:00:00', 'E_WATCHDOG'),
    (109, 'POS-104', '2026-02-07 20:00:00', 'E_PRN');
```

**Ожидаемый результат:**

```text
 active_firmware | crashes_cnt | terminals_cnt
-----------------+-------------+---------------
 v3.2.0          |           4 |             3
 unknown         |           2 |             2
 v1.0.0-factory  |           2 |             1
 v3.1.0          |           1 |             1
```

---

[<- 06-07](06-07-marketplace-promo-price-asof-ttl.md) | [Оглавление модуля](README.md) | [06-09 ->](06-09-pro-rata-daily-billing-across-scd2-changes.md) | [По слоям: 07-05 ->](../07-grids-timezones-and-jsonb/07-05-coworking-subscription-daily-active-headcount.md)

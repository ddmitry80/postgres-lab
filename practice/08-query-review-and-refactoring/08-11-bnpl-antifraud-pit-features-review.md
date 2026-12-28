[Задачник](../README.md) / [Модуль 08](README.md)

# 08-11. Ревью сборки исторических признаков антифрода к моменту заявки

**Уровень:** `Medium+`

Команда антифрода BNPL-сервиса готовит обучающую выборку по архиву кредитных заявок `bnpl_applications` (`app_id`, `user_id`, время подачи `applied_at`). Чтобы модель училась честно и без заглядывания в будущее, для каждой заявки нужно восстановить два признака строго по состоянию данных на момент `applied_at`:
- `risk_grade` - актуальный грейд риска клиента из журнала пересмотров `user_risk_log` (`log_id`, `user_id`, `risk_grade`, время присвоения `assigned_at`). Берется последняя запись клиента с `assigned_at <= applied_at`, а если к моменту заявки оценок еще не было - строка `'UNRATED'`;
- `known_cb_90d_cnt` - количество чарджбэков клиента из таблицы `chargeback_notices` (`cb_id`, `user_id`, время покупки `purchase_at`, время банковского уведомления `bank_notified_at`), по которым покупка `purchase_at` совершена в окне 90 суток до `applied_at` (включая обе границы: ровно за 90 суток и сам момент `applied_at`), а уведомление банка `bank_notified_at` поступило не позже `applied_at`.

Выведите `app_id`, `user_id`, `applied_at`, `risk_grade`, `known_cb_90d_cnt`. Отсортируйте строки по возрастанию `app_id`.

Стажер подготовил запрос ниже, но его логика искажает витрину и содержит узкие места для больших таблиц. На ревью пришлите короткое объяснение своими словами всех ошибок в запросе стажера и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS chargeback_notices, user_risk_log, bnpl_applications CASCADE;

CREATE TABLE bnpl_applications (
    app_id     INT PRIMARY KEY,
    user_id    INT NOT NULL,
    applied_at TIMESTAMP NOT NULL
);

CREATE TABLE user_risk_log (
    log_id      INT PRIMARY KEY,
    user_id     INT NOT NULL,
    risk_grade  VARCHAR(10) NOT NULL,
    assigned_at TIMESTAMP NOT NULL,
    UNIQUE (user_id, assigned_at)
);

CREATE TABLE chargeback_notices (
    cb_id            INT PRIMARY KEY,
    user_id          INT NOT NULL,
    purchase_at      TIMESTAMP NOT NULL,
    bank_notified_at TIMESTAMP NOT NULL
);

INSERT INTO bnpl_applications (app_id, user_id, applied_at) VALUES
    (1001, 10, '2026-03-01 12:00:00'),
    (1002, 20, '2026-03-05 15:00:00'),
    (1003, 30, '2026-03-12 09:00:00'),
    (1004, 10, '2026-04-01 10:00:00');

INSERT INTO user_risk_log (log_id, user_id, risk_grade, assigned_at) VALUES
    (1, 10, 'LOW',    '2026-01-15 10:00:00'),
    (2, 10, 'MEDIUM', '2026-03-01 12:00:00'),
    (3, 10, 'HIGH',   '2026-03-25 09:30:00'),
    (4, 20, 'HIGH',   '2026-03-10 08:00:00');

INSERT INTO chargeback_notices (cb_id, user_id, purchase_at, bank_notified_at)
VALUES
    (101, 10, '2025-11-20 14:00:00', '2025-11-28 10:00:00'),
    (102, 10, '2025-12-01 12:00:00', '2025-12-18 16:00:00'),
    (103, 10, '2026-02-20 18:00:00', '2026-03-15 11:00:00'),
    (104, 20, '2026-02-10 09:00:00', '2026-02-25 13:00:00'),
    (105, 20, '2026-03-04 20:00:00', '2026-03-05 15:00:00');
```

**Запрос стажера:**

```sql
WITH latest_risk AS (
    SELECT
        user_id,
        risk_grade,
        ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY assigned_at DESC) AS rn
    FROM user_risk_log
)
SELECT DISTINCT
    a.app_id,
    a.user_id,
    a.applied_at,
    COALESCE(r.risk_grade, 'UNRATED') AS risk_grade,
    COUNT(cb.cb_id) OVER (PARTITION BY a.app_id) AS known_cb_90d_cnt
FROM bnpl_applications AS a
LEFT JOIN latest_risk AS r
    ON r.user_id = a.user_id AND r.rn = 1
LEFT JOIN chargeback_notices AS cb
    ON cb.user_id = a.user_id
   AND cb.purchase_at BETWEEN a.applied_at - INTERVAL '90 days'
                          AND a.applied_at
ORDER BY a.app_id;
```

**Ожидаемый результат:**

```text
 app_id | user_id |     applied_at      | risk_grade | known_cb_90d_cnt
--------+---------+---------------------+------------+------------------
   1001 |      10 | 2026-03-01 12:00:00 | MEDIUM     |                1
   1002 |      20 | 2026-03-05 15:00:00 | UNRATED    |                2
   1003 |      30 | 2026-03-12 09:00:00 | UNRATED    |                0
   1004 |      10 | 2026-04-01 10:00:00 | HIGH       |                1
```

---

[<- 08-10](08-10-loan-overdue-episodes-review.md) | [Оглавление модуля](README.md) | [08-12 ->](08-12-subscriptions-cdc-plan-mrr-review.md)

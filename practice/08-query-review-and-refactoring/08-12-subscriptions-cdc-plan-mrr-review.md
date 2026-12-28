[Задачник](../README.md) / [Модуль 08](README.md)

# 08-12. Ревью витрины активного MRR по тарифным планам из потока CDC

**Уровень:** `Medium+`

Финансовая аналитика облачной платформы собирает витрину текущей регулярной выручки (MRR) по всем тарифам из справочника `billing_plans` (`plan_code`, `plan_name`) поверх сырого журнала CDC-репликации подписок `stg_subscriptions_cdc`. Каждая запись журнала содержит монотонный номер изменения в логе `cdc_lsn`, идентификатор подписки `sub_id`, код тарифа `plan_code`, ежемесячный платеж `mrr_usd`, код операции `op` (`'I'` - создание, `'U'` - изменение тарифа или цены, `'D'` - отмена и удаление подписки) и время события `event_ts`.

За время жизни одной подписки `sub_id` в поток попадает цепочка событий. Несколько изменений одной подписки могут прийти с одинаковым временем `event_ts` до секунды - в такой ситуации актуальнее запись с большим `cdc_lsn`. Если последним событием подписки стала операция `'D'`, подписка закрыта и не входит в активную базу ни одного тарифа.

В итоговой витрине обязаны присутствовать все тарифные планы из `billing_plans`, включая тарифы без активных подписок:
- `active_subs_cnt` - количество действующих подписок на тарифе (или `0`);
- `active_mrr_usd` - суммарный `mrr_usd` действующих подписок на тарифе (или `0.00`).

Выведите `plan_code`, `plan_name`, `active_subs_cnt`, `active_mrr_usd`. Отсортируйте тарифы по убыванию `active_mrr_usd`, а при равенстве - по возрастанию `plan_code`.

Стажер подготовил запрос ниже, но его логика искажает витрину и содержит узкие места для больших таблиц. На ревью пришлите короткое объяснение своими словами всех ошибок в запросе стажера и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS stg_subscriptions_cdc, billing_plans CASCADE;

CREATE TABLE billing_plans (
    plan_code VARCHAR(16) PRIMARY KEY,
    plan_name VARCHAR(30) NOT NULL
);

CREATE TABLE stg_subscriptions_cdc (
    cdc_lsn   BIGINT PRIMARY KEY,
    sub_id    INT NOT NULL,
    plan_code VARCHAR(16) NOT NULL,
    mrr_usd   NUMERIC(10, 2) NOT NULL,
    op        CHAR(1) NOT NULL,
    event_ts  TIMESTAMP NOT NULL
);

INSERT INTO billing_plans (plan_code, plan_name) VALUES
    ('STARTER',    'Starter Monthly'),
    ('PRO',        'Pro Team'),
    ('ENTERPRISE', 'Enterprise Custom'),
    ('LEGACY',     'Legacy Archive');

INSERT INTO stg_subscriptions_cdc
    (cdc_lsn, sub_id, plan_code, mrr_usd, op, event_ts)
VALUES
    (1001, 1, 'STARTER',     29.00, 'I', '2026-03-01 10:00:00'),
    (1002, 1, 'PRO',         99.00, 'U', '2026-03-05 14:20:00'),
    (1003, 1, 'PRO',         99.00, 'D', '2026-03-10 18:00:00'),
    (1004, 2, 'STARTER',     29.00, 'I', '2026-03-12 11:00:00'),
    (1005, 2, 'ENTERPRISE', 250.00, 'U', '2026-03-12 11:00:00'),
    (1006, 3, 'PRO',         49.00, 'I', '2026-03-13 09:00:00'),
    (1007, 4, 'PRO',         49.00, 'I', '2026-03-14 16:30:00'),
    (1008, 5, 'STARTER',     29.00, 'I', '2026-03-15 12:00:00'),
    (1009, 6, 'LEGACY',      19.00, 'I', '2026-02-10 08:00:00'),
    (1010, 6, 'STARTER',     39.00, 'U', '2026-03-02 09:30:00');
```

**Запрос стажера:**

```sql
WITH latest_subs AS (
    SELECT
        sub_id, plan_code, mrr_usd,
        ROW_NUMBER() OVER (PARTITION BY sub_id ORDER BY event_ts DESC) AS rn
    FROM stg_subscriptions_cdc
    WHERE op <> 'D'
)
SELECT
    p.plan_code,
    p.plan_name,
    COUNT(s.sub_id) AS active_subs_cnt,
    SUM(DISTINCT s.mrr_usd) AS active_mrr_usd
FROM billing_plans AS p
JOIN latest_subs AS s
    ON s.plan_code = p.plan_code AND s.rn = 1
GROUP BY p.plan_code, p.plan_name
ORDER BY active_mrr_usd DESC, p.plan_code ASC;
```

**Ожидаемый результат:**

```text
 plan_code  |     plan_name     | active_subs_cnt | active_mrr_usd
------------+-------------------+-----------------+----------------
 ENTERPRISE | Enterprise Custom |               1 |         250.00
 PRO        | Pro Team          |               2 |          98.00
 STARTER    | Starter Monthly   |               2 |          68.00
 LEGACY     | Legacy Archive    |               0 |           0.00
```

---

[<- 08-11](08-11-bnpl-antifraud-pit-features-review.md) | [Оглавление модуля](README.md)

[Задачник](../README.md) / [Модуль 08](README.md)

# 08-08. Ревью мониторинга суточных всплесков трафика по сервисам

**Уровень:** `Medium`

Инженеры эксплуатации отслеживают резкие суточные скачки нагрузки в обычные (безакционные) дни по таблице `service_daily_requests`, где хранятся имя сервиса `service_name`, календарная дата `report_date`, суточное число запросов `requests_cnt` и флаг маркетинговой распродажи `is_promo`.

В сводку алертов должны попадать только обычные дни (`is_promo = FALSE`), в которые трафик вырос минимум на `50%` (`requests_cnt >= 1.5 * prev_day_requests`) относительно непосредственно предшествующего календарного дня (`report_date - 1`) того же сервиса:
- если вчера (`report_date - 1`) шла распродажа (`is_promo = TRUE`), сегодняшний обычный день сравнивается со вчерашним фактическим трафиком этого акционного дня;
- если за вчерашнюю дату (`report_date - 1`) строки по сервису в таблице нет из-за сбоя сбора метрик, суточный прирост неизвестен и такой день в алерты всплесков не включается.

Для найденных дней-всплесков выведите `service_name`, `report_date`, вчерашний трафик `prev_day_requests`, текущий трафик `requests_cnt` и процент прироста `growth_pct` по формуле `(requests_cnt - prev_day_requests) * 100.0 / prev_day_requests`, округленный до `1` знака после запятой. Отсортируйте результат по возрастанию `report_date`, а при равенстве - по возрастанию `service_name`.

Стажер подготовил запрос ниже, но его выдача расходится с бизнес-требованиями. На ревью пришлите короткое объяснение своими словами, в чем именно ошибся стажер, и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS service_daily_requests CASCADE;

CREATE TABLE service_daily_requests (
    service_name VARCHAR(24) NOT NULL,
    report_date  DATE NOT NULL,
    requests_cnt INT NOT NULL CHECK (requests_cnt > 0),
    is_promo     BOOLEAN NOT NULL,
    PRIMARY KEY (service_name, report_date)
);

INSERT INTO service_daily_requests
    (service_name, report_date, requests_cnt, is_promo)
VALUES
    ('auth-api',     '2026-04-10', 1000, FALSE),
    ('auth-api',     '2026-04-11', 2400, TRUE),
    ('auth-api',     '2026-04-12', 1600, FALSE),
    ('auth-api',     '2026-04-13', 2400, FALSE),
    ('catalog-api',  '2026-04-10',  800, FALSE),
    ('catalog-api',  '2026-04-12', 1400, FALSE),
    ('catalog-api',  '2026-04-13', 2450, FALSE),
    ('checkout-api', '2026-04-10',  500, FALSE),
    ('checkout-api', '2026-04-11', 1200, TRUE),
    ('checkout-api', '2026-04-12', 1950, FALSE),
    ('checkout-api', '2026-04-13', 2100, FALSE);
```

**Запрос стажера:**

```sql
WITH non_promo_days AS (
    SELECT
        service_name,
        report_date,
        requests_cnt,
        LAG(requests_cnt) OVER (
            PARTITION BY service_name
            ORDER BY report_date
        ) AS prev_day_requests
    FROM service_daily_requests
    WHERE is_promo = FALSE
)
SELECT
    service_name,
    report_date,
    prev_day_requests,
    requests_cnt,
    ROUND(
        (requests_cnt - prev_day_requests) * 100.0 / prev_day_requests,
        1
    ) AS growth_pct
FROM non_promo_days
WHERE requests_cnt >= 1.5 * prev_day_requests
ORDER BY report_date, service_name;
```

**Ожидаемый результат:**

```text
 service_name | report_date | prev_day_requests | requests_cnt | growth_pct
--------------+-------------+-------------------+--------------+------------
 checkout-api | 2026-04-12  |              1200 |         1950 |       62.5
 auth-api     | 2026-04-13  |              1600 |         2400 |       50.0
 catalog-api  | 2026-04-13  |              1400 |         2450 |       75.0
```

---

[<- 08-07](08-07-delivery-jsonb-manifests-review.md) | [Оглавление модуля](README.md) | [08-09 ->](08-09-merchant-daily-payouts-share-review.md) | [По слоям: 01-09 ->](../01-joins-grain-and-nulls/01-09-marts-mandatory-dq-checks.md)

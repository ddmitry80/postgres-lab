[Задачник](../README.md) / [Модуль 01](README.md)

# 01-04. Плановый бюджет и фактический расход рекламных каналов

**Уровень:** `Medium-`

В таблице `ad_campaigns` хранятся рекламные кампании с привязкой к каналу `channel` и утвержденным бюджетом `planned_budget`. Ежедневные списания рекламных кабинетов загружаются в таблицу `ad_daily_spend`. Часть запущенных или подготовленных кампаний могла еще не потратить ни рубля, поэтому записей в `ad_daily_spend` у них нет.

Соберите финансовую сводку в разрезе каждого канала из `ad_campaigns`:

- `channel` - название канала;
- `campaigns_cnt` - количество кампаний в канале;
- `planned_total` - суммарный плановый бюджет всех кампаний канала;
- `spent_total` - фактический расход по каналу (`0`, если списаний не было);
- `budget_left` - остаток бюджета (`planned_total - spent_total`, при перерасходе может быть отрицательным).

Отсортируйте результат по убыванию `planned_total`, а при равенстве - по `channel` по возрастанию.

```sql
DROP TABLE IF EXISTS ad_daily_spend, ad_campaigns CASCADE;

CREATE TABLE ad_campaigns (
    campaign_id    INT PRIMARY KEY,
    channel        VARCHAR(24) NOT NULL,
    planned_budget INT NOT NULL
);

CREATE TABLE ad_daily_spend (
    campaign_id  INT NOT NULL REFERENCES ad_campaigns(campaign_id),
    spend_date   DATE NOT NULL,
    spent_amount INT NOT NULL,
    PRIMARY KEY (campaign_id, spend_date)
);

INSERT INTO ad_campaigns (campaign_id, channel, planned_budget) VALUES
    (101, 'search',   50000),
    (102, 'search',   30000),
    (103, 'social',   40000),
    (104, 'social',   20000),
    (105, 'telegram', 25000),
    (106, 'video',    35000),
    (107, 'search',   30000);

INSERT INTO ad_daily_spend (campaign_id, spend_date, spent_amount) VALUES
    (101, '2026-11-01', 12000),
    (101, '2026-11-02', 15000),
    (101, '2026-11-03', 11000),
    (103, '2026-11-01', 22000),
    (103, '2026-11-02', 25000),
    (104, '2026-11-01', 8000),
    (106, '2026-11-01', 20000),
    (106, '2026-11-02', 19000);
```

**Ожидаемый результат:**

```text
 channel  | campaigns_cnt | planned_total | spent_total | budget_left
----------+---------------+---------------+-------------+-------------
 search   |             3 |        110000 |       38000 |       72000
 social   |             2 |         60000 |       55000 |        5000
 video    |             1 |         35000 |       39000 |       -4000
 telegram |             1 |         25000 |           0 |       25000
```

---

[<- 01-03](01-03-promo-sync-mismatches.md) | [Оглавление модуля](README.md) | [01-05 ->](01-05-invoice-items-and-tranches.md) | [По слоям: 02-01 ->](../02-conditional-aggregation-and-cohorts/02-01-nightly-pipeline-reliability.md)

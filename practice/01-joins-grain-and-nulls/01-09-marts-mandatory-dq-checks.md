[Задачник](../README.md) / [Модуль 01](README.md)

# 01-09. Витрины хранилища, прошедшие все обязательные проверки качества

**Уровень:** `Medium+`

Перед открытием утренней отчетности оркестратор гоняет проверки качества по витринам из справочника `dwh_marts`. Набор правил описан в `dq_rules`: как минимум одно правило помечено как обязательное (`is_mandatory = true`), остальные носят справочный характер (`is_mandatory = false`). Результаты всех запусков складываются в `dq_check_runs`, причем в течение дня одно и то же правило на одной витрине могло запускаться несколько раз (например, упало утром, после чего витрину пересобрали и перезапустили тест).

Отберите витрины, готовые к публикации за дату `2026-11-15`: по каждому обязательному правилу из справочника `dq_rules` у витрины должен быть зафиксирован хотя бы один успешный прогон (`passed = true`) с датой `run_date = '2026-11-15'`. Если хотя бы одно обязательное правило в этот день не запускалось или все его попытки завершились с `passed = false`, витрина к публикации не допускается.

Для прошедших отбор витрин выведите `mart_id`, `mart_name` и `passed_rules_cnt` - общее число уникальных правил (`rule_id`), включая необязательные, по которым за `2026-11-15` у витрины есть успешный прогон. Отсортируйте выдачу по убыванию `passed_rules_cnt`, а при равенстве - по возрастанию `mart_id`.

```sql
DROP TABLE IF EXISTS dq_check_runs, dq_rules, dwh_marts CASCADE;

CREATE TABLE dwh_marts (
    mart_id   INT PRIMARY KEY,
    mart_name VARCHAR(32) NOT NULL
);

CREATE TABLE dq_rules (
    rule_id      INT PRIMARY KEY,
    rule_code    VARCHAR(24) NOT NULL,
    is_mandatory BOOLEAN NOT NULL
);

CREATE TABLE dq_check_runs (
    run_id   INT PRIMARY KEY,
    mart_id  INT NOT NULL REFERENCES dwh_marts(mart_id),
    rule_id  INT NOT NULL REFERENCES dq_rules(rule_id),
    run_date DATE NOT NULL,
    passed   BOOLEAN NOT NULL
);

INSERT INTO dwh_marts (mart_id, mart_name) VALUES
    (10, 'dm_orders'),
    (20, 'dm_payments'),
    (30, 'dm_shipments'),
    (40, 'dm_customers');

INSERT INTO dq_rules (rule_id, rule_code, is_mandatory) VALUES
    (1, 'PK_UNIQUE',     TRUE),
    (2, 'NOT_NULL_KEYS', TRUE),
    (3, 'FRESHNESS_SLA', FALSE);

INSERT INTO dq_check_runs (
    run_id, mart_id, rule_id, run_date, passed
) VALUES
    (1,  10, 1, '2026-11-15', TRUE),
    (2,  10, 2, '2026-11-15', TRUE),
    (3,  10, 3, '2026-11-15', TRUE),
    (4,  20, 1, '2026-11-15', FALSE),
    (5,  20, 1, '2026-11-15', TRUE),
    (6,  20, 2, '2026-11-15', TRUE),
    (7,  30, 1, '2026-11-15', TRUE),
    (8,  30, 1, '2026-11-15', TRUE),
    (9,  30, 3, '2026-11-15', TRUE),
    (10, 30, 2, '2026-11-14', TRUE),
    (11, 40, 1, '2026-11-15', TRUE),
    (12, 40, 2, '2026-11-15', TRUE),
    (13, 40, 3, '2026-11-15', FALSE);
```

**Ожидаемый результат:**

```text
 mart_id |  mart_name   | passed_rules_cnt
---------+--------------+------------------
      10 | dm_orders    |                3
      20 | dm_payments  |                2
      40 | dm_customers |                2
```

---

[<- 01-08](01-08-branch-monthly-revenue-grid.md) | [Оглавление модуля](README.md) | [01-10 ->](01-10-warehouse-book-vs-shelf-audit.md)

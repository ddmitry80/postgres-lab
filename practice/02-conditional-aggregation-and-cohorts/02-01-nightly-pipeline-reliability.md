[Задачник](../README.md) / [Модуль 02](README.md)

# 02-01. Надежность ночных пайплайнов по бизнес-доменам

**Уровень:** `Medium-`

В хранилище ведется журнал ночных запусков оркестратора `dag_runs` со статусами `'success'`, `'failed'` и `'skipped'`. Дежурному инженеру нужна сводка надежности по каждому бизнес-домену `domain`, где отложенные по расписанию запуски (`'skipped'`) не искажают статистику реальных прогонов.

По каждому домену посчитайте число реально выполнявшихся запусков `executed_runs` (только `'success'` и `'failed'`, без `'skipped'`), число успешных запусков `success_runs`, долю успеха в процентах `success_rate_pct` среди реально выполнявшихся запусков (округлить до 1 знака после запятой; если все запуски домена имели статус `'skipped'`, вывести `NULL`) и среднюю длительность в секундах `avg_success_sec` только по успешным запускам (округлить до целого числа; если успешных запусков не было, вывести `NULL`).

Выведите столбцы `domain`, `executed_runs`, `success_runs`, `success_rate_pct`, `avg_success_sec`. Отсортируйте результат по убыванию `executed_runs`, а при равенстве - по возрастанию `domain`.

```sql
DROP TABLE IF EXISTS dag_runs CASCADE;

CREATE TABLE dag_runs (
    run_id       INT PRIMARY KEY,
    domain       VARCHAR(24) NOT NULL,
    run_status   VARCHAR(16) NOT NULL,
    duration_sec INT
);

INSERT INTO dag_runs (run_id, domain, run_status, duration_sec) VALUES
    (1,  'billing',   'success', 120),
    (2,  'billing',   'success', 180),
    (3,  'billing',   'failed',   45),
    (4,  'billing',   'skipped',   0),
    (5,  'logistics', 'success', 310),
    (6,  'logistics', 'success', 295),
    (7,  'logistics', 'success', 305),
    (8,  'marketing', 'failed',   60),
    (9,  'marketing', 'failed',   95),
    (10, 'marketing', 'skipped',   0),
    (11, 'sandbox',   'skipped',   0),
    (12, 'sandbox',   'skipped',   0);
```

**Ожидаемый результат:**

```text
  domain   | executed_runs | success_runs | success_rate_pct | avg_success_sec
-----------+---------------+--------------+------------------+-----------------
 billing   |             3 |            2 |             66.7 |             150
 logistics |             3 |            3 |            100.0 |             303
 marketing |             2 |            0 |              0.0 |            NULL
 sandbox   |             0 |            0 |             NULL |            NULL
```

---

[Оглавление модуля](README.md) | [02-02 ->](02-02-city-revenue-by-payment-method.md)

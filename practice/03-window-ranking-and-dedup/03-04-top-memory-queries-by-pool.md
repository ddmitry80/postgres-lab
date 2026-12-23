[Задачник](../README.md) / [Модуль 03](README.md)

# 03-04. Два самых тяжелых по памяти запроса в каждом пуле кластера

**Уровень:** `Medium-`

Администраторы аналитического хранилища разбирают пиковое потребление памяти по журналу `cluster_query_log`. В каждой строке записаны `query_id`, имя ресурсного пула `pool_name`, логин `user_name`, статус завершения `state` (`'FINISHED'`, `'FAILED'`, `'CANCELLED'`), пиковая память `peak_mem_mb` и длительность `duration_ms`.

Отмененные запросы (`state = 'CANCELLED'`) нужно полностью исключить из анализа: они не попадают в топ и не участвуют в расчете максимума по пулу. Успешные (`'FINISHED'`) и аварийно завершившиеся (`'FAILED'`) запросы учитываются на общих основаниях.

В каждом пуле отберите не более двух неотмененных запросов с наибольшим `peak_mem_mb`. При равном потреблении памяти выше ставьте более долгий запрос (`duration_ms` по убыванию), а если совпала и длительность - запрос с меньшим `query_id`. Для каждого отобранного запроса посчитайте `pct_of_pool_max` - сколько процентов его `peak_mem_mb` составляет от максимального `peak_mem_mb` среди всех неотмененных запросов этого же пула, округлив значение до `1` знака после запятой (если максимум памяти в пуле равен `0`, выведите `NULL`).

Выведите столбцы `pool_name`, `rank_in_pool` (`1` или `2`), `query_id`, `user_name`, `peak_mem_mb`, `pct_of_pool_max`. Отсортируйте результат по `pool_name` по возрастанию, затем по `rank_in_pool` по возрастанию.

```sql
DROP TABLE IF EXISTS cluster_query_log CASCADE;

CREATE TABLE cluster_query_log (
    query_id    INT PRIMARY KEY,
    pool_name   VARCHAR(24) NOT NULL,
    user_name   VARCHAR(24) NOT NULL,
    state       VARCHAR(16) NOT NULL,
    peak_mem_mb INT NOT NULL,
    duration_ms INT NOT NULL
);

INSERT INTO cluster_query_log
    (query_id, pool_name, user_name, state, peak_mem_mb, duration_ms)
VALUES
    (101, 'etl_heavy',  'airflow',     'CANCELLED', 32000, 95000),
    (102, 'etl_heavy',  'airflow',     'FAILED',    16000, 48000),
    (103, 'etl_heavy',  'dbt_prod',    'FINISHED',  12000, 31000),
    (104, 'etl_heavy',  'airflow',     'FINISHED',  8000,  22000),
    (201, 'bi_adhoc',   'analyst_a',   'FINISHED',  6400,  15000),
    (202, 'bi_adhoc',   'analyst_b',   'FINISHED',  4200,  12000),
    (203, 'bi_adhoc',   'analyst_c',   'FINISHED',  4200,  19500),
    (204, 'bi_adhoc',   'analyst_a',   'FINISHED',  2000,  5000),
    (301, 'ml_scoring', 'feast_job',   'CANCELLED', 10000, 40000),
    (302, 'ml_scoring', 'model_srv',   'FINISHED',  7000,  9000),
    (304, 'ml_scoring', 'batch_inf',   'FINISHED',  5000,  8400),
    (303, 'ml_scoring', 'feature_gen', 'FINISHED',  5000,  8400);
```

**Ожидаемый результат:**

```text
 pool_name  | rank_in_pool | query_id |  user_name  | peak_mem_mb | pct_of_pool_max
------------+--------------+----------+-------------+-------------+-----------------
 bi_adhoc   |            1 |      201 | analyst_a   |        6400 |           100.0
 bi_adhoc   |            2 |      203 | analyst_c   |        4200 |            65.6
 etl_heavy  |            1 |      102 | airflow     |       16000 |           100.0
 etl_heavy  |            2 |      103 | dbt_prod    |       12000 |            75.0
 ml_scoring |            1 |      302 | model_srv   |        7000 |           100.0
 ml_scoring |            2 |      303 | feature_gen |        5000 |            71.4
```

---

[<- 03-03](03-03-first-paid-channel-warmup.md) | [Оглавление модуля](README.md) | [03-05 ->](03-05-meter-readings-source-priority.md) | [По слоям: 01-05 ->](../01-joins-grain-and-nulls/01-05-invoice-items-and-tranches.md)

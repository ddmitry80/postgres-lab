[Задачник](../README.md) / [Модуль 02](README.md)

# 02-04. Отбор проблемных клиентов объектного хранилища по профилю запросов

**Уровень:** `Medium-`

Платформа объектного хранилища пишет обращения клиентских приложений в журнал `s3_api_logs`, фиксируя идентификатор клиента `tenant_id`, тип операции `op_kind` (`'GET'`, `'PUT'`, `'DELETE'`), объем переданного объекта в мегабайтах `size_mb` и HTTP-код ответа `http_code`.

Команде эксплуатации нужно отобрать клиентов `tenant_id`, которые одновременно подходят под три признака проблемной нагрузки:

- суммарный объем загрузок с типом операции `'PUT'` составляет не менее `50` МБ;
- доля серверных ошибок (`http_code >= 500`) среди всех запросов клиента строго больше `15%`;
- у клиента не зафиксировано ни одного запроса с типом `'DELETE'`.

Для отобранных клиентов выведите столбцы `tenant_id`, общее число запросов `total_requests`, суммарный объем загрузок `put_mb` (только операции `'PUT'`) и долю серверных ошибок в процентах `error_5xx_pct` (округлить до 1 знака после запятой). Отсортируйте результат по убыванию `error_5xx_pct`, а при равенстве - по возрастанию `tenant_id`.

```sql
DROP TABLE IF EXISTS s3_api_logs CASCADE;

CREATE TABLE s3_api_logs (
    req_id    INT PRIMARY KEY,
    tenant_id VARCHAR(24) NOT NULL,
    op_kind   VARCHAR(10) NOT NULL,
    size_mb   INT NOT NULL,
    http_code INT NOT NULL
);

INSERT INTO s3_api_logs (
    req_id, tenant_id, op_kind, size_mb, http_code
) VALUES
    (1,  'ten_alpha', 'PUT',    30, 200),
    (2,  'ten_alpha', 'PUT',    20, 503),
    (3,  'ten_alpha', 'GET',    40, 200),
    (4,  'ten_beta',  'PUT',    45, 500),
    (5,  'ten_beta',  'PUT',    35, 200),
    (6,  'ten_beta',  'GET',    10, 502),
    (7,  'ten_beta',  'GET',    15, 404),
    (8,  'ten_sigma', 'PUT',    55, 200),
    (9,  'ten_sigma', 'PUT',    40, 504),
    (10, 'ten_sigma', 'GET',     5, 200),
    (11, 'ten_sigma', 'GET',     5, 200),
    (12, 'ten_gamma', 'PUT',    60, 500),
    (13, 'ten_gamma', 'DELETE',  0, 204),
    (14, 'ten_delta', 'PUT',    30, 500),
    (15, 'ten_delta', 'GET',    40, 200),
    (16, 'ten_omega', 'PUT',    70, 200),
    (17, 'ten_omega', 'PUT',    20, 429),
    (18, 'ten_omega', 'GET',    10, 200);
```

**Ожидаемый результат:**

```text
 tenant_id | total_requests | put_mb | error_5xx_pct
-----------+----------------+--------+---------------
 ten_beta  |              4 |     80 |          50.0
 ten_alpha |              3 |     50 |          33.3
 ten_sigma |              4 |     95 |          25.0
```

---

[<- 02-03](02-03-marketplace-net-gmv-and-losses.md) | [Оглавление модуля](README.md) | [02-05 ->](02-05-loan-application-entry-funnel.md) | [По слоям: 03-01 ->](../03-window-ranking-and-dedup/03-01-cdc-live-products-snapshot.md)

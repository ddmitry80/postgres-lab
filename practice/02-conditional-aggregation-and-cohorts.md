# Модуль 02. Условная агрегация, воронки и когорты

Задачи модуля посвящены сборке аналитических витрин за один проход по сырым журналам событий, чеков и биллинговых снимков. Здесь отрабатываются разворот показателей по срезам в столбцы, расчет продуктовых воронок без дублей, когортное удержание и накопленная выручка, очистка результатов A/B-тестов и матрица переходов между тарифами. В каждом задании требуется строго соблюдать бизнес-правила числителя и знаменателя, точность округления и обработку пустых групп.

---

## 02-01. Надежность ночных пайплайнов по бизнес-доменам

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

## 02-02. Разворот выручки сети магазинов по способам оплаты

**Уровень:** `Medium-`

Кассовый шлюз розничной сети сохраняет оплаченные чеки в таблицу `checkout_receipts`. Сумма чека `amount` записана в целых рублях, а поле `pay_method` принимает одно из трех значений: банковская карта (`'card'`), Система быстрых платежей (`'sbp'`) или оплата частями (`'bnpl'`).

Финансовому контролеру нужна сводная таблица по городам `store_city`, где выручка по каждому способу оплаты развернута в отдельный столбец: `card_rev`, `sbp_rev`, `bnpl_rev`, рядом выведена общая выручка города `total_rev` и доля оплат через СБП в общей выручке города в процентах `sbp_share_pct` (округлить до 1 знака после запятой; если общая выручка равна нулю, вывести `NULL`). Если в городе не было оплат каким-либо способом, в соответствующем столбце выручки должен стоять `0`, а не `NULL`.

Выведите столбцы `store_city`, `card_rev`, `sbp_rev`, `bnpl_rev`, `total_rev`, `sbp_share_pct`. Отсортируйте результат по убыванию `total_rev`, а при равенстве - по возрастанию `store_city`.

```sql
DROP TABLE IF EXISTS checkout_receipts CASCADE;

CREATE TABLE checkout_receipts (
    receipt_id INT PRIMARY KEY,
    store_city VARCHAR(32) NOT NULL,
    pay_method VARCHAR(16) NOT NULL,
    amount     INT NOT NULL
);

INSERT INTO checkout_receipts (
    receipt_id, store_city, pay_method, amount
) VALUES
    (1,  'Kazan',       'card', 2000),
    (2,  'Kazan',       'card', 1500),
    (3,  'Kazan',       'sbp',  1000),
    (4,  'Kazan',       'sbp',   500),
    (5,  'Kazan',       'bnpl', 3000),
    (6,  'Novosibirsk', 'card', 4000),
    (7,  'Novosibirsk', 'sbp',  2000),
    (8,  'Perm',        'card', 2500),
    (9,  'Perm',        'card', 1500),
    (10, 'Samara',      'sbp',  1800),
    (11, 'Samara',      'sbp',  1200),
    (12, 'Samara',      'bnpl', 1000);
```

**Ожидаемый результат:**

```text
 store_city  | card_rev | sbp_rev | bnpl_rev | total_rev | sbp_share_pct
-------------+----------+---------+----------+-----------+---------------
 Kazan       |     3500 |    1500 |     3000 |      8000 |          18.8
 Novosibirsk |     4000 |    2000 |        0 |      6000 |          33.3
 Perm        |     4000 |       0 |        0 |      4000 |           0.0
 Samara      |        0 |    3000 |     1000 |      4000 |          75.0
```

---

## 02-03. Чистый оборот и нагрузка возвратов по категориям маркетплейса

**Уровень:** `Medium-`

Биллинг маркетплейса фиксирует все операции продавцов в журнале проводок `merchant_ledger`. В поле `op_type` встречаются четыре типа записей: продажа (`'sale'`), возврат товара (`'refund'`), принудительный возврат через банк (`'chargeback'`) и удержанная комиссия площадки (`'commission'`). Все суммы `amount` хранятся положительными целыми числами.

По каждой товарной категории `category` рассчитайте:

- `gross_sales` - валовые продажи (сумма операций `'sale'`, при отсутствии продаж `0`);
- `loss_total` - суммарные потери на возвратах и чарджбэках (`'refund'` и `'chargeback'`, при отсутствии потерь `0`);
- `net_gmv` - чистый товарный оборот, равный разности `gross_sales - loss_total` (комиссия площадки `'commission'` в расчет товарного оборота не входит);
- `loss_rate_pct` - отношение `loss_total` к `gross_sales` в процентах, округленное до 2 знаков после запятой (если `gross_sales = 0`, вывести `NULL`).

Выведите столбцы `category`, `gross_sales`, `loss_total`, `net_gmv`, `loss_rate_pct`. Отсортируйте результат по убыванию `net_gmv`, а при равенстве - по возрастанию `category`.

```sql
DROP TABLE IF EXISTS merchant_ledger CASCADE;

CREATE TABLE merchant_ledger (
    entry_id INT PRIMARY KEY,
    category VARCHAR(24) NOT NULL,
    op_type  VARCHAR(16) NOT NULL,
    amount   INT NOT NULL
);

INSERT INTO merchant_ledger (entry_id, category, op_type, amount) VALUES
    (1,  'electronics', 'sale',       50000),
    (2,  'electronics', 'sale',       30000),
    (3,  'electronics', 'refund',      6000),
    (4,  'electronics', 'chargeback',  2000),
    (5,  'electronics', 'commission',  4000),
    (6,  'apparel',     'sale',       20000),
    (7,  'apparel',     'sale',       15000),
    (8,  'apparel',     'refund',      5000),
    (9,  'apparel',     'refund',      2500),
    (10, 'apparel',     'commission',  3500),
    (11, 'groceries',   'sale',       12000),
    (12, 'groceries',   'commission',   900),
    (13, 'vintage',     'refund',      1500),
    (14, 'vintage',     'chargeback',   500),
    (15, 'vintage',     'commission',   100);
```

**Ожидаемый результат:**

```text
  category   | gross_sales | loss_total | net_gmv | loss_rate_pct
-------------+-------------+------------+---------+---------------
 electronics |       80000 |       8000 |   72000 |         10.00
 apparel     |       35000 |       7500 |   27500 |         21.43
 groceries   |       12000 |          0 |   12000 |          0.00
 vintage     |           0 |       2000 |   -2000 |          NULL
```

---

## 02-04. Отбор проблемных клиентов объектного хранилища по профилю запросов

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

## 02-05. Воронка оформления кредитной заявки по уникальным клиентам

**Уровень:** `Medium`

Продуктовая аналитика банка собирает клиентские события кредитной анкеты в таблицу `loan_funnel_events`. Поле `step_name` отражает четыре этапа воронки: просмотр экрана анкеты (`'view_form'`), заполнение паспортного блока (`'fill_passport'`), одобрение скорингом (`'scoring_ok'`) и подписание договора (`'contract_signed'`).

В сыром потоке есть две особенности: один и тот же пользователь `user_id` может отправлять повторные события одного шага при обновлении страницы, а часть клиентов попадает по прямой партнерской ссылке сразу на `'fill_passport'`, минуя `'view_form'`. По каждому каналу привлечения `channel` постройте строгую когорту входа: на всех этапах воронки учитывайте только тех уникальных пользователей, у которых в этом же канале зафиксировано событие `'view_form'`. Наличие `'view_form'` у того же пользователя в другом канале не дает права включать его в когорту текущего канала.

По каждому каналу выведите `channel`, число уникальных пользователей когорты входа на шагах `viewed_users`, `filled_users`, `scored_users`, `signed_users` и сквозную конверсию из просмотра анкеты в подписание договора `view_to_sign_pct` в процентах (округлить до 1 знака после запятой; если `viewed_users = 0`, вывести `NULL`). Отсортируйте результат по убыванию `viewed_users`, а при равенстве - по возрастанию `channel`.

```sql
DROP TABLE IF EXISTS loan_funnel_events CASCADE;

CREATE TABLE loan_funnel_events (
    event_id  INT PRIMARY KEY,
    user_id   INT NOT NULL,
    channel   VARCHAR(24) NOT NULL,
    step_name VARCHAR(24) NOT NULL
);

INSERT INTO loan_funnel_events (
    event_id, user_id, channel, step_name
) VALUES
    (1,  101, 'mobile_app',  'view_form'),
    (2,  101, 'mobile_app',  'view_form'),
    (3,  101, 'mobile_app',  'fill_passport'),
    (4,  101, 'mobile_app',  'scoring_ok'),
    (5,  101, 'mobile_app',  'contract_signed'),
    (6,  102, 'mobile_app',  'view_form'),
    (7,  102, 'mobile_app',  'fill_passport'),
    (8,  103, 'mobile_app',  'view_form'),
    (9,  201, 'partner_web', 'view_form'),
    (10, 201, 'partner_web', 'fill_passport'),
    (11, 201, 'partner_web', 'scoring_ok'),
    (12, 201, 'partner_web', 'contract_signed'),
    (13, 202, 'partner_web', 'view_form'),
    (14, 103, 'partner_web', 'fill_passport'),
    (15, 301, 'organic',     'view_form'),
    (16, 301, 'organic',     'fill_passport'),
    (17, 302, 'organic',     'fill_passport'),
    (18, 302, 'organic',     'scoring_ok');
```

**Ожидаемый результат:**

```text
   channel   | viewed_users | filled_users | scored_users | signed_users | view_to_sign_pct
-------------+--------------+--------------+--------------+--------------+------------------
 mobile_app  |            3 |            2 |            1 |            1 |             33.3
 partner_web |            2 |            1 |            1 |            1 |             50.0
 organic     |            1 |            1 |            0 |            0 |              0.0
```

---

## 02-06. Когортное удержание пользователей мобильного приложения (D1, D3, D7)

**Уровень:** `Medium`

В мобильном приложении ведутся таблица регистраций `app_signups` и журнал пользовательских сессий `app_sessions`. После регистрации у пользователя может не быть ни одной сессии, может быть сессия в сам день регистрации, а также несколько сессий в течение одного календарного дня.

Соберите отчет классического точечного удержания (`N-day retention`) по дневным когортам регистрации. Для каждой даты регистрации `cohort_date` посчитайте общее число зарегистрировавшихся пользователей `cohort_size` и долю уникальных пользователей этой когорты в процентах (округлить до 1 знака после запятой), которые заходили в приложение ровно через 1, 3 и 7 календарных дней после своей даты регистрации: `d1_ret_pct`, `d3_ret_pct`, `d7_ret_pct`. Если в соответствующий день никто из когорты не вернулся, выведите `0.0`.

Выведите столбцы `cohort_date`, `cohort_size`, `d1_ret_pct`, `d3_ret_pct`, `d7_ret_pct`. Отсортируйте результат по возрастанию `cohort_date`.

```sql
DROP TABLE IF EXISTS app_sessions, app_signups CASCADE;

CREATE TABLE app_signups (
    user_id     INT PRIMARY KEY,
    signup_date DATE NOT NULL
);

CREATE TABLE app_sessions (
    session_id   INT PRIMARY KEY,
    user_id      INT NOT NULL REFERENCES app_signups(user_id),
    session_date DATE NOT NULL
);

INSERT INTO app_signups (user_id, signup_date) VALUES
    (1, '2026-10-01'),
    (2, '2026-10-01'),
    (3, '2026-10-01'),
    (4, '2026-10-01'),
    (5, '2026-10-02'),
    (6, '2026-10-02'),
    (7, '2026-10-03');

INSERT INTO app_sessions (session_id, user_id, session_date) VALUES
    (1,  1, '2026-10-01'),
    (2,  1, '2026-10-02'),
    (3,  1, '2026-10-02'),
    (4,  1, '2026-10-04'),
    (5,  1, '2026-10-08'),
    (6,  2, '2026-10-02'),
    (7,  3, '2026-10-04'),
    (8,  5, '2026-10-03'),
    (9,  5, '2026-10-09'),
    (10, 6, '2026-10-03'),
    (11, 7, '2026-10-05');
```

**Ожидаемый результат:**

```text
 cohort_date | cohort_size | d1_ret_pct | d3_ret_pct | d7_ret_pct
-------------+-------------+------------+------------+------------
 2026-10-01  |           4 |       50.0 |       50.0 |       25.0
 2026-10-02  |           2 |      100.0 |        0.0 |       50.0
 2026-10-03  |           1 |        0.0 |        0.0 |        0.0
```

---

## 02-07. Накопленный LTV месячных когорт подписочного сервиса (M0, M1, M2)

**Уровень:** `Medium`

Подписочный сервис хранит месяц привлечения каждого клиента в таблице `customer_cohorts` (поле `cohort_month` всегда записано первым числом месяца) и выставленные счета в таблице `subscription_invoices` (поле `paid_month` также хранит первое число месяца). Часть клиентов остается на бесплатном тарифе без единого счета, в одном месяце у клиента может быть несколько счетов, а неоплаченные попытки списания отмечены флагом `is_paid = false`.

Для каждой когорты `cohort_month` рассчитайте общее число клиентов `cohort_users` и средний накопленный доход с одного клиента всей когорты (в знаменателе участвуют все клиенты когорты, включая ничего не заплативших, а в числителе - только счета с `is_paid = true`):

- `ltv_m0` - за месяц привлечения (разница между `paid_month` и `cohort_month` составляет `0` календарных месяцев);
- `ltv_m1` - накопленно за месяцы с `0` по `1` включительно от месяца привлечения;
- `ltv_m2` - накопленно за месяцы с `0` по `2` включительно от месяца привлечения (платежи за 3-й и последующие месяцы сюда не входят; учитывайте смену календарного года между декабрем и январем).

Округлите `ltv_m0`, `ltv_m1`, `ltv_m2` до 2 знаков после запятой (при отсутствии оплаченных счетов за период выведите `0.00`). Выведите столбцы `cohort_month`, `cohort_users`, `ltv_m0`, `ltv_m1`, `ltv_m2` и отсортируйте строки по возрастанию `cohort_month`.

```sql
DROP TABLE IF EXISTS subscription_invoices, customer_cohorts CASCADE;

CREATE TABLE customer_cohorts (
    customer_id  INT PRIMARY KEY,
    cohort_month DATE NOT NULL
);

CREATE TABLE subscription_invoices (
    invoice_id  INT PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customer_cohorts(customer_id),
    paid_month  DATE NOT NULL,
    amount      NUMERIC(10, 2) NOT NULL,
    is_paid     BOOLEAN NOT NULL
);

INSERT INTO customer_cohorts (customer_id, cohort_month) VALUES
    (1, '2025-11-01'),
    (2, '2025-11-01'),
    (3, '2025-11-01'),
    (4, '2025-12-01'),
    (5, '2025-12-01'),
    (6, '2026-01-01');

INSERT INTO subscription_invoices (
    invoice_id, customer_id, paid_month, amount, is_paid
) VALUES
    (1,  1, '2025-11-01', 30.00, true),
    (2,  1, '2025-12-01', 30.00, true),
    (3,  1, '2026-01-01', 30.00, true),
    (4,  1, '2026-02-01', 30.00, true),
    (5,  2, '2025-11-01', 15.00, true),
    (6,  2, '2025-11-01', 15.00, true),
    (7,  2, '2025-12-01', 15.00, false),
    (8,  4, '2025-12-01', 50.00, true),
    (9,  4, '2026-02-01', 40.00, true),
    (10, 5, '2026-01-01', 25.00, true),
    (11, 6, '2026-01-01', 20.00, false);
```

**Ожидаемый результат:**

```text
 cohort_month | cohort_users | ltv_m0 | ltv_m1 | ltv_m2
--------------+--------------+--------+--------+--------
 2025-11-01   |            3 |  20.00 |  30.00 |  40.00
 2025-12-01   |            2 |  25.00 |  37.50 |  57.50
 2026-01-01   |            1 |   0.00 |   0.00 |   0.00
```

---

## 02-08. Чистые метрики A/B-теста с фильтрацией смешанных пользователей

**Уровень:** `Medium`

Платформа экспериментов логирует показы тестовых вариантов `'A'` и `'B'` в таблицу `ab_exposures`, а все заказы пользователей - в таблицу `ab_purchases`. Из-за сброса куки часть пользователей могла увидеть оба варианта (`'A'` и `'B'`), а у многих участников есть как повторные показы своего варианта, так и покупки, совершенные еще до попадания в эксперимент.

Чтобы подвести корректные итоги теста, полностью исключите из расчета смешанных пользователей, которым хотя бы раз показали оба варианта `'A'` и `'B'`. Для каждого оставшегося чистого участника найдите время его самого первого попадания в эксперимент и учитывайте только те его покупки, у которых `purchased_at` не раньше этого момента (`purchased_at >= first_exposed_at`).

По каждой группе `'A'` и `'B'` выведите:

- `variant` - код группы;
- `clean_users` - число чистых участников группы;
- `buyers_cnt` - число чистых участников группы, совершивших хотя бы одну покупку после своего первого попадания в тест;
- `conv_pct` - конверсию чистых участников в покупателей в процентах (округлить до 1 знака после запятой);
- `arppu` - средний суммарный доход с одного платящего участника группы (отношение всей учтенной выручки группы к `buyers_cnt`, округлить до 2 знаков после запятой; если платящих участников нет, вывести `NULL`).

Отсортируйте результат по возрастанию `variant`.

```sql
DROP TABLE IF EXISTS ab_purchases, ab_exposures CASCADE;

CREATE TABLE ab_exposures (
    exposure_id INT PRIMARY KEY,
    user_id     INT NOT NULL,
    variant     VARCHAR(8) NOT NULL,
    exposed_at  TIMESTAMP NOT NULL
);

CREATE TABLE ab_purchases (
    purchase_id  INT PRIMARY KEY,
    user_id      INT NOT NULL,
    purchased_at TIMESTAMP NOT NULL,
    revenue      NUMERIC(10, 2) NOT NULL
);

INSERT INTO ab_exposures (
    exposure_id, user_id, variant, exposed_at
) VALUES
    (1, 10, 'A', '2026-11-01 10:00:00'),
    (2, 10, 'A', '2026-11-01 12:00:00'),
    (3, 11, 'A', '2026-11-01 11:00:00'),
    (4, 12, 'A', '2026-11-01 11:30:00'),
    (5, 20, 'B', '2026-11-01 09:00:00'),
    (6, 21, 'B', '2026-11-01 09:30:00'),
    (7, 22, 'B', '2026-11-01 10:15:00'),
    (8, 99, 'A', '2026-11-01 08:00:00'),
    (9, 99, 'B', '2026-11-01 08:05:00');

INSERT INTO ab_purchases (
    purchase_id, user_id, purchased_at, revenue
) VALUES
    (1, 10, '2026-11-01 11:00:00', 120.00),
    (2, 11, '2026-11-01 10:45:00',  80.00),
    (3, 20, '2026-11-01 08:30:00',  50.00),
    (4, 20, '2026-11-01 09:00:00',  40.00),
    (5, 20, '2026-11-01 14:00:00',  60.00),
    (6, 21, '2026-11-01 10:00:00',  50.00),
    (7, 99, '2026-11-01 12:00:00', 500.00);
```

**Ожидаемый результат:**

```text
 variant | clean_users | buyers_cnt | conv_pct | arppu
---------+-------------+------------+----------+--------
 A       |           3 |          1 |     33.3 | 120.00
 B       |           3 |          2 |     66.7 |  75.00
```

---

## 02-09. Штрафы и соблюдение SLA дарксторов экспресс-доставки

**Уровень:** `Medium+`

Операционный отдел экспресс-доставки оценивает качество работы дарксторов по таблице заказов `express_deliveries`. Для каждого заказа известны обещанное время доставки в минутах `promised_min`, фактическое время `actual_min` (у отмененных заказов равно `NULL`), статус `order_status` (`'delivered'`, `'cancelled_client'`, `'cancelled_store'`) и стоимость корзины `basket_amount`.

Заказы, отмененные самим покупателем (`'cancelled_client'`), полностью исключаются из оценки даркстора. По остальным заказам для каждого `darkstore_id` рассчитайте:

- `valid_orders` - число учитываемых заказов (доставленные плюс отмененные по вине даркстора `'cancelled_store'`);
- `store_cancel_pct` - долю заказов со статусом `'cancelled_store'` среди `valid_orders` в процентах (округлить до 1 знака после запятой);
- `on_time_pct` - долю доставленных вовремя заказов (`actual_min <= promised_min`) среди всех доставленных заказов `'delivered'` в процентах (округлить до 1 знака; если доставленных заказов у даркстора нет, вывести `NULL`);
- `severe_late_cnt` - число доставленных заказов с опозданием строго больше 15 минут (`actual_min - promised_min > 15`);
- `compensation_sum` - общую сумму компенсаций клиентам, округленную до 2 знаков после запятой: `0` при доставке вовремя, `10%` от `basket_amount` при опоздании от `1` до `15` минут включительно и `25%` от `basket_amount` при опоздании строго больше `15` минут либо при отмене даркстором (`'cancelled_store'`).

Выведите столбцы `darkstore_id`, `valid_orders`, `store_cancel_pct`, `on_time_pct`, `severe_late_cnt`, `compensation_sum`. Отсортируйте результат по убыванию `compensation_sum`, а при равенстве - по возрастанию `darkstore_id`.

```sql
DROP TABLE IF EXISTS express_deliveries CASCADE;

CREATE TABLE express_deliveries (
    order_id      INT PRIMARY KEY,
    darkstore_id  VARCHAR(24) NOT NULL,
    promised_min  INT NOT NULL,
    actual_min    INT,
    order_status  VARCHAR(24) NOT NULL,
    basket_amount NUMERIC(10, 2) NOT NULL
);

INSERT INTO express_deliveries (
    order_id, darkstore_id, promised_min,
    actual_min, order_status, basket_amount
) VALUES
    (1,  'ds_center', 15, 14,   'delivered',        1000.00),
    (2,  'ds_center', 15, 15,   'delivered',         800.00),
    (3,  'ds_center', 20, 35,   'delivered',        1200.00),
    (4,  'ds_center', 20, 36,   'delivered',        2000.00),
    (5,  'ds_center', 15, NULL, 'cancelled_client', 3000.00),
    (6,  'ds_north',  15, 12,   'delivered',         900.00),
    (7,  'ds_north',  15, 20,   'delivered',         515.00),
    (8,  'ds_north',  15, 40,   'delivered',        1000.00),
    (9,  'ds_north',  15, NULL, 'cancelled_store',   605.00),
    (10, 'ds_north',  15, NULL, 'cancelled_client', 1500.00),
    (11, 'ds_west',   20, 18,   'delivered',         750.00),
    (12, 'ds_west',   25, 25,   'delivered',        1100.00),
    (13, 'ds_west',   20, NULL, 'cancelled_client',  900.00),
    (14, 'ds_south',  15, NULL, 'cancelled_store',   800.00),
    (15, 'ds_south',  20, NULL, 'cancelled_store',   400.00),
    (16, 'ds_south',  15, NULL, 'cancelled_client',  500.00);
```

**Ожидаемый результат:**

```text
 darkstore_id | valid_orders | store_cancel_pct | on_time_pct | severe_late_cnt | compensation_sum
--------------+--------------+------------------+-------------+-----------------+------------------
 ds_center    |            4 |              0.0 |        50.0 |               1 |           620.00
 ds_north     |            4 |             25.0 |        33.3 |               1 |           452.75
 ds_south     |            2 |            100.0 |        NULL |               0 |           300.00
 ds_west      |            2 |              0.0 |       100.0 |               0 |             0.00
```

---

## 02-10. Квартальная матрица миграции тарифов и чистого изменения MRR

**Уровень:** `Medium+`

В таблице `billing_snapshots` хранятся два снимка активных корпоративных подписок B2B-платформы: на начало квартала (`snap_point = 'q_start'`) и на конец квартала (`snap_point = 'q_end'`). У каждой активной подписки указаны уровень тарифа `tier_level` (`1`, `2` или `3`) и ежемесячный регулярный доход `mrr`.

Финансовому директору нужен отчет по когорте клиентов, присутствовавших на старте квартала (`'q_start'`). Новые аккаунты, которые появились только в снимке `'q_end'`, в этот когортный срез не включаются. Сгруппируйте стартовую базу по начальному уровню тарифа `start_tier` и рассчитайте:

- `start_accounts` - число аккаунтов на этом тарифе в начале квартала;
- `upgraded_cnt` - сколько из них к концу квартала перешли на более высокий `tier_level`;
- `kept_tier_cnt` - сколько остались на прежнем `tier_level` (даже если их `mrr` изменился за счет числа лицензий);
- `downgraded_cnt` - сколько перешли на более низкий `tier_level`;
- `churned_cnt` - сколько ушли в отток (отсутствуют в снимке `'q_end'`);
- `net_mrr_delta` - чистое изменение регулярной выручки этой группы за квартал: суммарный `mrr` этих аккаунтов в `'q_end'` (считая ушедших клиентов за `0`) минус их суммарный `mrr` в `'q_start'`.

Выведите столбцы `start_tier`, `start_accounts`, `upgraded_cnt`, `kept_tier_cnt`, `downgraded_cnt`, `churned_cnt`, `net_mrr_delta`. Отсортируйте результат по возрастанию `start_tier`.

```sql
DROP TABLE IF EXISTS billing_snapshots CASCADE;

CREATE TABLE billing_snapshots (
    account_id INT NOT NULL,
    snap_point VARCHAR(12) NOT NULL,
    tier_level INT NOT NULL,
    mrr        INT NOT NULL,
    PRIMARY KEY (account_id, snap_point)
);

INSERT INTO billing_snapshots (
    account_id, snap_point, tier_level, mrr
) VALUES
    (101, 'q_start', 1, 100),
    (101, 'q_end',   2, 250),
    (102, 'q_start', 1, 100),
    (102, 'q_end',   1, 100),
    (103, 'q_start', 1, 100),
    (201, 'q_start', 2, 250),
    (201, 'q_end',   3, 700),
    (202, 'q_start', 2, 250),
    (202, 'q_end',   2, 300),
    (203, 'q_start', 2, 250),
    (203, 'q_end',   1, 100),
    (204, 'q_start', 2, 250),
    (301, 'q_start', 3, 700),
    (301, 'q_end',   2, 300),
    (302, 'q_start', 3, 700),
    (401, 'q_end',   1, 100),
    (402, 'q_end',   3, 700);
```

**Ожидаемый результат:**

```text
 start_tier | start_accounts | upgraded_cnt | kept_tier_cnt | downgraded_cnt | churned_cnt | net_mrr_delta
------------+----------------+--------------+---------------+----------------+-------------+---------------
          1 |              3 |            1 |             1 |              0 |           1 |            50
          2 |              4 |            1 |             1 |              1 |           1 |           100
          3 |              2 |            0 |             0 |              1 |           1 |         -1100
```

---

## 02-11. Совместная встречаемость товарных категорий в кассовых чеках

**Уровень:** `Medium+`

Команда категорийного менеджмента изучает кросс-продажи по таблице товарных позиций кассовых чеков `pos_basket_lines`. В одном чеке `receipt_id` может пробиваться сразу несколько разных товаров одной и той же категории `category_code`, а часть чеков состоит всего из одной категории.

Найдите все пары различных товарных категорий `(cat_a, cat_b)` в строгом алфавитном порядке `cat_a < cat_b`, которые встретились вместе как минимум в `2` разных чеках. Для каждой такой пары рассчитайте:

- `pair_receipts` - количество уникальных чеков, содержащих одновременно `cat_a` и `cat_b`;
- `conf_a_to_b_pct` - долю `pair_receipts` среди всех уникальных чеков таблицы (включая однокатегорийные чеки), в которых присутствует категория `cat_a`, в процентах с округлением до 1 знака после запятой;
- `conf_b_to_a_pct` - аналогичную долю `pair_receipts` среди всех уникальных чеков, в которых присутствует категория `cat_b`, в процентах с округлением до 1 знака после запятой.

Выведите столбцы `cat_a`, `cat_b`, `pair_receipts`, `conf_a_to_b_pct`, `conf_b_to_a_pct`. Отсортируйте результат по убыванию `pair_receipts`, а при равенстве - по возрастанию `cat_a`, затем по возрастанию `cat_b`.

```sql
DROP TABLE IF EXISTS pos_basket_lines CASCADE;

CREATE TABLE pos_basket_lines (
    line_id       INT PRIMARY KEY,
    receipt_id    INT NOT NULL,
    category_code VARCHAR(24) NOT NULL,
    qty           INT NOT NULL
);

INSERT INTO pos_basket_lines (
    line_id, receipt_id, category_code, qty
) VALUES
    (1,  101, 'bread',  1),
    (2,  101, 'milk',   1),
    (3,  101, 'milk',   2),
    (4,  101, 'butter', 1),
    (5,  102, 'bread',  2),
    (6,  102, 'milk',   1),
    (7,  102, 'butter', 1),
    (8,  103, 'bread',  1),
    (9,  103, 'milk',   1),
    (10, 103, 'coffee', 1),
    (11, 104, 'milk',   1),
    (12, 104, 'coffee', 1),
    (13, 104, 'coffee', 1),
    (14, 104, 'snacks', 3),
    (15, 105, 'bread',  1),
    (16, 106, 'butter', 1),
    (17, 106, 'snacks', 2);
```

**Ожидаемый результат:**

```text
 cat_a  | cat_b  | pair_receipts | conf_a_to_b_pct | conf_b_to_a_pct
--------+--------+---------------+-----------------+-----------------
 bread  | milk   |             3 |            75.0 |            75.0
 bread  | butter |             2 |            50.0 |            66.7
 butter | milk   |             2 |            66.7 |            50.0
 coffee | milk   |             2 |           100.0 |            50.0
```

---

## 02-12. Диагностика деградации промышленных датчиков телеметрии

**Уровень:** `Medium+`

Шлюз промышленного интернета вещей принимает пакеты телеметрии от полевых узлов в таблицу `sensor_packets`. В каждом пакете передаются идентификатор узла `node_id`, температура `temp_c`, остаточный заряд батареи в процентах `battery_pct` (иногда контроллер питания не присылает заряд и поле содержит `NULL`) и признак ошибки контрольной суммы `crc_error`.

Пакет телеметрии признается дефектным, если выполняется хотя бы одно условие: установлен флаг ошибки контрольной суммы (`crc_error = true`), отсутствует значение температуры (`temp_c` равно `NULL`) либо температура вышла за физически допустимый коридор `[-40.0, 85.0]` (то есть строго меньше `-40.0` или строго больше `85.0`). Отсутствие `battery_pct` само по себе пакет дефектным не делает.

По каждому узлу `node_id` сформируйте диагностическую строку:

- `total_packets` - общее число принятых пакетов узла;
- `bad_packet_pct` - доля дефектных пакетов от `total_packets` в процентах (округлить до 1 знака после запятой);
- `avg_valid_temp` - средняя температура только по недефектным пакетам узла (округлить до 1 знака после запятой; если валидных пакетов нет, вывести `NULL`);
- `min_battery_pct` - минимальный зафиксированный заряд батареи среди всех пакетов узла (включая дефектные), где `battery_pct` не равен `NULL`;
- `health_status` - итоговый статус узла: `'CRITICAL'`, если доля дефектных пакетов не ниже `50%` или `min_battery_pct` строго меньше `15`; иначе `'DEGRADED'`, если доля дефектных пакетов не ниже `20%` или `min_battery_pct` строго меньше `30`; во всех остальных случаях `'HEALTHY'`.

Выведите столбцы `node_id`, `total_packets`, `bad_packet_pct`, `avg_valid_temp`, `min_battery_pct`, `health_status`. Отсортируйте результат по возрастанию `node_id`.

```sql
DROP TABLE IF EXISTS sensor_packets CASCADE;

CREATE TABLE sensor_packets (
    packet_id   INT PRIMARY KEY,
    node_id     VARCHAR(16) NOT NULL,
    temp_c      NUMERIC(5, 1),
    battery_pct INT,
    crc_error   BOOLEAN NOT NULL
);

INSERT INTO sensor_packets (
    packet_id, node_id, temp_c, battery_pct, crc_error
) VALUES
    (1,  'node_01', -40.0,   45, false),
    (2,  'node_01',  85.0,   30, false),
    (3,  'node_01',  20.0, NULL, false),
    (4,  'node_01',  25.0,   38, false),
    (5,  'node_02',  21.0,   65, false),
    (6,  'node_02',  23.0,   62, false),
    (7,  'node_02',  22.0,   60, false),
    (8,  'node_02',  24.0,   61, false),
    (9,  'node_02',  80.0,   60, true),
    (10, 'node_03',  18.0,   28, false),
    (11, 'node_03',  19.5,   22, false),
    (12, 'node_03',  18.0,   25, false),
    (13, 'node_04',  30.0,   19, false),
    (14, 'node_04',  32.0,   16, false),
    (15, 'node_04',  31.0,   15, false),
    (16, 'node_04', -45.5,   12, false),
    (17, 'node_05',  NULL,   82, false),
    (18, 'node_05',  95.2,   80, false);
```

**Ожидаемый результат:**

```text
 node_id | total_packets | bad_packet_pct | avg_valid_temp | min_battery_pct | health_status
---------+---------------+----------------+----------------+-----------------+---------------
 node_01 |             4 |            0.0 |           22.5 |              30 | HEALTHY
 node_02 |             5 |           20.0 |           22.5 |              60 | DEGRADED
 node_03 |             3 |            0.0 |           18.5 |              22 | DEGRADED
 node_04 |             4 |           25.0 |           31.0 |              12 | CRITICAL
 node_05 |             2 |          100.0 |           NULL |              80 | CRITICAL
```

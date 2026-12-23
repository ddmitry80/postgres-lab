# Модуль 01. Джойны, гранулярность 1:N, сверка слоев и логика NULL

Большинство тихих ошибок в витринах DWH прячется на стыке обычных таблиц. Неудачно поставленный фильтр режет строки без совпадений, соединение двух детальных журналов раздувает суммы в несколько раз, а одиночный `NULL` в логе ломает поиск расхождений. В этом модуле собраны 12 прикладных задач на соединение таблиц разной детализации, двустороннюю сверку слоев и аккуратную работу с пустыми значениями.

---

## 01-01. Критические срабатывания по активным виртуальным машинам

**Уровень:** `Medium-`

В облачном кластере ведутся справочник виртуальных машин `vm_instances` и журнал алертов мониторинга `vm_alerts`. Дежурной смене нужна сводка по всем запущенным машинам (`state = 'running'`) за сутки `2026-11-10`: сколько критических срабатываний (`severity = 'critical'`) зафиксировано по каждой машине и когда пришло последнее из них.

Остановленные машины (`'stopped'`) в сводку попадать не должны. Если у запущенной машины за `2026-11-10` не было критических инцидентов (в журнале пусто, приходили только `'warning'` или срабатывания относятся к другим суткам), машина остается в отчете со счетчиком `0` и значением `NULL` во времени последнего алерта.

Выведите столбцы `vm_id`, `hostname`, `critical_cnt`, `last_critical_ts`. Отсортируйте строки по убыванию `critical_cnt`, а при равенстве - по возрастанию `vm_id`.

```sql
DROP TABLE IF EXISTS vm_alerts, vm_instances CASCADE;

CREATE TABLE vm_instances (
    vm_id    INT PRIMARY KEY,
    hostname VARCHAR(40) NOT NULL,
    state    VARCHAR(16) NOT NULL
);

CREATE TABLE vm_alerts (
    alert_id INT PRIMARY KEY,
    vm_id    INT NOT NULL REFERENCES vm_instances(vm_id),
    severity VARCHAR(16) NOT NULL,
    fired_at TIMESTAMP NOT NULL
);

INSERT INTO vm_instances (vm_id, hostname, state) VALUES
    (10, 'etl-worker-01', 'running'),
    (20, 'etl-worker-02', 'running'),
    (30, 'clickhouse-01', 'running'),
    (40, 'sandbox-old',   'stopped'),
    (50, 'airflow-web',   'running'),
    (60, 'superset-app',  'running');

INSERT INTO vm_alerts (alert_id, vm_id, severity, fired_at) VALUES
    (1, 10, 'critical', '2026-11-10 08:15:00'),
    (2, 10, 'warning',  '2026-11-10 09:00:00'),
    (3, 10, 'critical', '2026-11-10 14:40:00'),
    (4, 20, 'warning',  '2026-11-10 11:20:00'),
    (5, 30, 'critical', '2026-11-09 23:50:00'),
    (6, 30, 'critical', '2026-11-11 00:05:00'),
    (7, 40, 'critical', '2026-11-10 12:00:00'),
    (8, 50, 'critical', '2026-11-10 16:05:00');
```

**Ожидаемый результат:**

```text
 vm_id |   hostname    | critical_cnt |  last_critical_ts
-------+---------------+--------------+---------------------
    10 | etl-worker-01 |            2 | 2026-11-10 14:40:00
    50 | airflow-web   |            1 | 2026-11-10 16:05:00
    20 | etl-worker-02 |            0 | NULL
    30 | clickhouse-01 |            0 | NULL
    60 | superset-app  |            0 | NULL
```

---

## 01-02. Посылки из манифеста, не прошедшие сканер сортировочного хаба

**Уровень:** `Medium-`

Перед выездом магистральной фуры формируется манифест отгрузки `courier_manifest`. На входе сортировочного хаба ленточный сканер пишет события прохода коробок в лог `hub_scans`. У сканера есть аппаратная особенность: если штрихкод замят или дал блик, лазер все равно регистрирует проход коробки на ленте, но записывает строку с `parcel_code = NULL`. Одна коробка может пройти через рамку повторно, а в общий лог попадают отправления из соседних рейсов.

Найдите все посылки из `courier_manifest`, которые еще ни разу не были успешно отсканированы на хабе. Выведите `parcel_code`, `route_zone`, `weight_kg`. Отсортируйте выдачу по убыванию `weight_kg`, а при одинаковом весе - по `parcel_code` по возрастанию.

```sql
DROP TABLE IF EXISTS hub_scans, courier_manifest CASCADE;

CREATE TABLE courier_manifest (
    parcel_code VARCHAR(16) PRIMARY KEY,
    route_zone  VARCHAR(16) NOT NULL,
    weight_kg   NUMERIC(6, 2) NOT NULL
);

CREATE TABLE hub_scans (
    scan_id     INT PRIMARY KEY,
    parcel_code VARCHAR(16),
    scanned_at  TIMESTAMP NOT NULL
);

INSERT INTO courier_manifest (parcel_code, route_zone, weight_kg) VALUES
    ('PKG-101', 'NORTH', 4.50),
    ('PKG-102', 'NORTH', 12.00),
    ('PKG-103', 'SOUTH', 2.30),
    ('PKG-104', 'WEST',  8.75),
    ('PKG-105', 'EAST',  12.00),
    ('PKG-106', 'SOUTH', 1.10),
    ('PKG-107', 'WEST',  5.40);

INSERT INTO hub_scans (scan_id, parcel_code, scanned_at) VALUES
    (1, 'PKG-101', '2026-11-12 07:10:00'),
    (2, NULL,      '2026-11-12 07:11:15'),
    (3, 'PKG-103', '2026-11-12 07:14:00'),
    (4, 'PKG-101', '2026-11-12 07:18:30'),
    (5, 'PKG-999', '2026-11-12 07:20:00'),
    (6, NULL,      '2026-11-12 07:22:45'),
    (7, 'PKG-106', '2026-11-12 07:25:10');
```

**Ожидаемый результат:**

```text
 parcel_code | route_zone | weight_kg
-------------+------------+-----------
 PKG-102     | NORTH      |     12.00
 PKG-105     | EAST       |     12.00
 PKG-104     | WEST       |      8.75
 PKG-107     | WEST       |      5.40
```

---

## 01-03. Расхождения параметров промокодов между CRM и биллингом

**Уровень:** `Medium-`

Маркетинг заводит акции в `crm_promos`, после чего интеграционный сервис реплицирует настройки в `billing_promos`. У каждого промокода три параметра: процент скидки `discount_pct`, лимит активаций `max_uses` и минимальная сумма корзины `min_basket`. Значение `NULL` в `max_uses` или `min_basket` означает отсутствие ограничения.

Из-за сбоя синхронизации часть настроек разъехалась. Нужна выборка промокодов, которые присутствуют в обеих системах одновременно, но отличаются хотя бы по одному из трех параметров. Ситуация, когда в одной таблице записано число, а в другой стоит `NULL`, считается расхождением; если же в обеих таблицах по одноименному полю стоит `NULL`, это поле совпадает. Промокоды, существующие только в одной из двух систем, включать в отчет не нужно.

Выведите столбцы `promo_code`, `crm_discount`, `bill_discount`, `crm_max_uses`, `bill_max_uses`, `crm_min_basket`, `bill_min_basket`. Отсортируйте строки по `promo_code` по возрастанию.

```sql
DROP TABLE IF EXISTS billing_promos, crm_promos CASCADE;

CREATE TABLE crm_promos (
    promo_code   VARCHAR(20) PRIMARY KEY,
    discount_pct INT NOT NULL,
    max_uses     INT,
    min_basket   NUMERIC(10, 2)
);

CREATE TABLE billing_promos (
    promo_code   VARCHAR(20) PRIMARY KEY,
    discount_pct INT NOT NULL,
    max_uses     INT,
    min_basket   NUMERIC(10, 2)
);

INSERT INTO crm_promos (
    promo_code, discount_pct, max_uses, min_basket
) VALUES
    ('WELCOME10', 10, NULL, 1000.00),
    ('VIP25',     25, 100,  5000.00),
    ('FLASH15',   15, 500,  1500.00),
    ('FREESHIP',   5, NULL, NULL),
    ('B2B30',     30, 50,   10000.00),
    ('SPRING20',  20, 200,  2000.00),
    ('DRAFT50',   50, 10,   3000.00);

INSERT INTO billing_promos (
    promo_code, discount_pct, max_uses, min_basket
) VALUES
    ('WELCOME10', 10, NULL, 1000.00),
    ('VIP25',     25, NULL, 5000.00),
    ('FLASH15',   12, 500,  1500.00),
    ('FREESHIP',   5, NULL, 800.00),
    ('B2B30',     30, 50,   10000.00),
    ('SPRING20',  20, 250,  NULL),
    ('LEGACY05',   5, 1000, 500.00);
```

**Ожидаемый результат:**

```text
 promo_code | crm_discount | bill_discount | crm_max_uses | bill_max_uses | crm_min_basket | bill_min_basket
------------+--------------+---------------+--------------+---------------+----------------+-----------------
 FLASH15    |           15 |            12 |          500 |           500 |        1500.00 |         1500.00
 FREESHIP   |            5 |             5 |         NULL |          NULL |           NULL |          800.00
 SPRING20   |           20 |            20 |          200 |           250 |        2000.00 |            NULL
 VIP25      |           25 |            25 |          100 |          NULL |        5000.00 |         5000.00
```

---

## 01-04. Плановый бюджет и фактический расход рекламных каналов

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
    (106, 'video',    35000);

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
 search   |             2 |         80000 |       38000 |       42000
 social   |             2 |         60000 |       55000 |        5000
 video    |             1 |         35000 |       39000 |       -4000
 telegram |             1 |         25000 |           0 |       25000
```

---

## 01-05. Сверка накладных поставщиков и траншей оплаты

**Уровень:** `Medium`

Бухгалтерия сверяет закупочные накладные `supply_invoices`. Товарный состав каждой накладной лежит в `supply_items` (стоимость позиции равна `qty * unit_cost`), а банковские транши оплаты - в `supply_payments`. По одной накладной бывает сразу несколько товарных строк и несколько платежей, причем часть траншей в банке отклоняется со статусом `'failed'`, а по новым поставкам платежей может не быть вовсе.

Выведите только те накладные, у которых полная стоимость товаров не сходится с суммой проведенных оплат (`pay_status = 'paid'`). В итоговой таблице нужны столбцы `invoice_id`, `vendor_name`, `items_total`, `paid_total` (при отсутствии успешных оплат ставьте `0`) и `balance_due` (`items_total - paid_total`).

Отсортируйте результат по убыванию `balance_due`, а при равенстве - по возрастанию `invoice_id`.

```sql
DROP TABLE IF EXISTS
    supply_payments, supply_items, supply_invoices
CASCADE;

CREATE TABLE supply_invoices (
    invoice_id  INT PRIMARY KEY,
    vendor_name VARCHAR(40) NOT NULL
);

CREATE TABLE supply_items (
    item_id    INT PRIMARY KEY,
    invoice_id INT NOT NULL REFERENCES supply_invoices(invoice_id),
    qty        INT NOT NULL,
    unit_cost  INT NOT NULL
);

CREATE TABLE supply_payments (
    payment_id INT PRIMARY KEY,
    invoice_id INT NOT NULL REFERENCES supply_invoices(invoice_id),
    amount     INT NOT NULL,
    pay_status VARCHAR(16) NOT NULL
);

INSERT INTO supply_invoices (invoice_id, vendor_name) VALUES
    (501, 'SeverStal'),
    (502, 'ElectroMir'),
    (503, 'PackLine'),
    (504, 'KabelOpt');

INSERT INTO supply_items (item_id, invoice_id, qty, unit_cost) VALUES
    (1, 501, 10,  1200),
    (2, 501, 5,   1600),
    (3, 502, 4,   2500),
    (4, 502, 6,   500),
    (5, 503, 100, 90),
    (6, 504, 20,  400);

INSERT INTO supply_payments (
    payment_id, invoice_id, amount, pay_status
) VALUES
    (10, 501, 20000, 'paid'),
    (11, 502, 5000,  'paid'),
    (12, 502, 3000,  'paid'),
    (13, 502, 5000,  'failed'),
    (14, 504, 5000,  'paid'),
    (15, 504, 4500,  'paid');
```

**Ожидаемый результат:**

```text
 invoice_id | vendor_name | items_total | paid_total | balance_due
------------+-------------+-------------+------------+-------------
        503 | PackLine    |        9000 |          0 |        9000
        502 | ElectroMir  |       13000 |       8000 |        5000
        504 | KabelOpt    |        8000 |       9500 |       -1500
```

---

## 01-06. Двусторонняя сверка эквайринга между stg и ods

**Уровень:** `Medium`

Ночной пайплайн забирает банковские транзакции эквайринга в сырую таблицу `stg_acquiring`, а затем раскладывает очищенные записи в `ods_acquiring`. Из-за повторных отправок сообщений брокером один и тот же `rrn_code` в `stg_acquiring` может встретиться несколько раз с полностью одинаковыми полями `terminal_id` и `amount`. В `ods_acquiring` ключ `rrn_code` уникален.

Постройте витрину расхождений между схлопнутым по дублям ретраев батчем `stg_acquiring` и слоем `ods_acquiring`. Совпадающие по сумме транзакции в выдачу попадать не должны. Для каждой проблемной записи выведите `rrn_code`, `stg_amount`, `ods_amount` и причину `diff_type`:

- `'missing_in_ods'` - запись пришла в `stg_acquiring`, но отсутствует в `ods_acquiring` (`ods_amount` равен `NULL`);
- `'extra_in_ods'` - запись есть в `ods_acquiring`, но ее нет в `stg_acquiring` (`stg_amount` равен `NULL`);
- `'amount_mismatch'` - ключ `rrn_code` есть в обоих слоях, но суммы `amount` различаются.

Отсортируйте результат по возрастанию `rrn_code`.

```sql
DROP TABLE IF EXISTS ods_acquiring, stg_acquiring CASCADE;

CREATE TABLE stg_acquiring (
    rrn_code    VARCHAR(20) NOT NULL,
    terminal_id VARCHAR(12) NOT NULL,
    amount      INT NOT NULL
);

CREATE TABLE ods_acquiring (
    rrn_code    VARCHAR(20) PRIMARY KEY,
    terminal_id VARCHAR(12) NOT NULL,
    amount      INT NOT NULL
);

INSERT INTO stg_acquiring (rrn_code, terminal_id, amount) VALUES
    ('RRN-101', 'T-01', 1500),
    ('RRN-101', 'T-01', 1500),
    ('RRN-102', 'T-01', 2400),
    ('RRN-102', 'T-01', 2400),
    ('RRN-103', 'T-02', 4900),
    ('RRN-104', 'T-02', 800),
    ('RRN-105', 'T-03', 3200),
    ('RRN-106', 'T-03', 6100);

INSERT INTO ods_acquiring (rrn_code, terminal_id, amount) VALUES
    ('RRN-101', 'T-01', 1500),
    ('RRN-103', 'T-02', 4500),
    ('RRN-104', 'T-02', 800),
    ('RRN-106', 'T-03', 6190),
    ('RRN-107', 'T-01', 1950);
```

**Ожидаемый результат:**

```text
 rrn_code | stg_amount | ods_amount |    diff_type
----------+------------+------------+-----------------
 RRN-102  |       2400 |       NULL | missing_in_ods
 RRN-103  |       4900 |       4500 | amount_mismatch
 RRN-105  |       3200 |       NULL | missing_in_ods
 RRN-106  |       6100 |       6190 | amount_mismatch
 RRN-107  |       NULL |       1950 | extra_in_ods
```

---

## 01-07. Стыковка магистральных рейсов грузовиков на транзитном хабе

**Уровень:** `Medium`

В расписании магистральной логистики `linehaul_legs` перечислены прямые плечи движения фур между хабами с временем выезда `dep_ts` и прибытия `arr_ts`. Диспетчерской системе нужно подобрать все допустимые связки из двух последовательных рейсов для перегрузки паллет через один транзитный хаб.

Пара рейсов подходит для стыковки, если выполняются три правила:

- хаб прибытия первого рейса совпадает с хабом отправления второго;
- конечный хаб второго рейса не совпадает с начальным хабом первого (возвратные маршруты вида `A -> B -> A` запрещены);
- время ожидания на транзитном хабе от `arr_ts` первого рейса до `dep_ts` второго составляет от `1` до `4` часов включительно (от `60` до `240` минут).

Выведите `first_leg_id`, `second_leg_id`, текстовый маршрут `route` формата `'MSK -> KZN -> EKB'` и целое число минут пересадки `layover_minutes`. Отсортируйте строки по возрастанию `layover_minutes`, затем по `first_leg_id` и `second_leg_id` по возрастанию.

```sql
DROP TABLE IF EXISTS linehaul_legs CASCADE;

CREATE TABLE linehaul_legs (
    leg_id   INT PRIMARY KEY,
    from_hub VARCHAR(8) NOT NULL,
    to_hub   VARCHAR(8) NOT NULL,
    dep_ts   TIMESTAMP NOT NULL,
    arr_ts   TIMESTAMP NOT NULL
);

INSERT INTO linehaul_legs (
    leg_id, from_hub, to_hub, dep_ts, arr_ts
) VALUES
    (10, 'MSK', 'KZN', '2026-11-14 02:00:00', '2026-11-14 10:00:00'),
    (11, 'KZN', 'EKB', '2026-11-14 11:00:00', '2026-11-14 21:00:00'),
    (12, 'KZN', 'UFA', '2026-11-14 14:00:00', '2026-11-14 20:30:00'),
    (13, 'KZN', 'PRM', '2026-11-14 10:45:00', '2026-11-14 18:00:00'),
    (14, 'KZN', 'MSK', '2026-11-14 12:30:00', '2026-11-14 20:30:00'),
    (15, 'KZN', 'SMR', '2026-11-14 09:30:00', '2026-11-14 15:00:00'),
    (16, 'KZN', 'CHE', '2026-11-14 14:15:00', '2026-11-14 23:00:00'),
    (17, 'SPB', 'MSK', '2026-11-13 18:00:00', '2026-11-14 00:30:00'),
    (18, 'EKB', 'NOV', '2026-11-14 23:15:00', '2026-11-15 14:00:00');
```

**Ожидаемый результат:**

```text
 first_leg_id | second_leg_id |       route       | layover_minutes
--------------+---------------+-------------------+-----------------
           10 |            11 | MSK -> KZN -> EKB |              60
           17 |            10 | SPB -> MSK -> KZN |              90
           11 |            18 | KZN -> EKB -> NOV |             135
           10 |            12 | MSK -> KZN -> UFA |             240
```

---

## 01-08. Сетка ежемесячной выручки открытых филиалов без пропусков

**Уровень:** `Medium`

Финансовый дашборд строит помесячную динамику продаж региональной сети и падает с ошибкой графика, если у какого-то филиала пропущен месяц без сделок. Календарная ось отчета задана таблицей `report_months` (поле `month_start` всегда хранит первое число месяца), список подразделений лежит в `branches`, а подписанные корпоративные договоры - в `b2b_contracts`.

Сформируйте плотную сетку по каждой паре открытого филиала (`is_open = true`) и месяца из `report_months`. Закрытые филиалы (`is_open = false`) в отчет не входят, даже если в базе остались их прошлые контракты. Для каждой ячейки сетки посчитайте количество договоров `contracts_cnt`, дата подписания `signed_date` которых попадает в соответствующий календарный месяц, и их общую сумму `revenue_sum` (`0`, если в этом месяце филиал ничего не подписал).

Выведите `branch_id`, `city`, `month_start`, `contracts_cnt`, `revenue_sum`. Отсортируйте строки по возрастанию `branch_id`, а внутри филиала - по возрастанию `month_start`.

```sql
DROP TABLE IF EXISTS b2b_contracts, branches, report_months CASCADE;

CREATE TABLE report_months (
    month_start DATE PRIMARY KEY
);

CREATE TABLE branches (
    branch_id INT PRIMARY KEY,
    city      VARCHAR(32) NOT NULL,
    is_open   BOOLEAN NOT NULL
);

CREATE TABLE b2b_contracts (
    contract_id  INT PRIMARY KEY,
    branch_id    INT NOT NULL REFERENCES branches(branch_id),
    signed_date  DATE NOT NULL,
    contract_sum INT NOT NULL
);

INSERT INTO report_months (month_start) VALUES
    ('2026-09-01'),
    ('2026-10-01');

INSERT INTO branches (branch_id, city, is_open) VALUES
    (1, 'Kazan',  TRUE),
    (2, 'Perm',   TRUE),
    (3, 'Samara', FALSE),
    (4, 'Tomsk',  TRUE);

INSERT INTO b2b_contracts (
    contract_id, branch_id, signed_date, contract_sum
) VALUES
    (101, 1, '2026-09-05', 150000),
    (102, 1, '2026-09-30', 250000),
    (103, 1, '2026-10-12', 180000),
    (104, 1, '2026-08-25', 300000),
    (105, 2, '2026-10-01', 210000),
    (106, 2, '2026-10-20', 90000),
    (107, 3, '2026-09-15', 120000);
```

**Ожидаемый результат:**

```text
 branch_id | city  | month_start | contracts_cnt | revenue_sum
-----------+-------+-------------+---------------+-------------
         1 | Kazan | 2026-09-01  |             2 |      400000
         1 | Kazan | 2026-10-01  |             1 |      180000
         2 | Perm  | 2026-09-01  |             0 |           0
         2 | Perm  | 2026-10-01  |             2 |      300000
         4 | Tomsk | 2026-09-01  |             0 |           0
         4 | Tomsk | 2026-10-01  |             0 |           0
```

---

## 01-09. Витрины хранилища, прошедшие все обязательные проверки качества

**Уровень:** `Medium+`

Перед открытием утренней отчетности оркестратор гоняет проверки качества по витринам из справочника `dwh_marts`. Набор правил описан в `dq_rules`: часть правил помечена как обязательные (`is_mandatory = true`), остальные носят справочный характер (`is_mandatory = false`). Результаты всех запусков складываются в `dq_check_runs`, причем в течение дня одно и то же правило на одной витрине могло запускаться несколько раз (например, упало утром, после чего витрину пересобрали и перезапустили тест).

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

## 01-10. Расхождение расчетного остатка на складе с актом инвентаризации

**Уровень:** `Medium+`

Складская учетная система ведет справочник номенклатуры `sku_catalog`, журнал приемок от поставщиков `inbound_receipts` и журнал сборок заказов `outbound_picks` (со статусами `'picked'` и `'cancelled'`). По итогам ночной ревизии кладовщики занесли фактические остатки на полках в ведомость `shelf_audit`, однако часть стеллажей пересчитать не успели, поэтому некоторых позиций в `shelf_audit` нет вообще.

Расчетный учетный остаток `book_qty` по каждому товару определяется как сумма всех приемок минус сумма отгрузок со статусом `'picked'` (отмененные сборки `'cancelled'` со склада не списывались; если движений по товару не было, его `book_qty` равен `0`).

Найдите все товары из `sku_catalog`, по которым либо отсутствует запись в акте `shelf_audit`, либо фактический остаток `counted_qty` не сходится с расчетным `book_qty`. Выведите `sku_id`, `sku_name`, `book_qty`, `counted_qty` и отклонение `discrepancy` (`counted_qty - book_qty`, либо `NULL`, если товар не попал в ведомость пересчета). Отсортируйте строки по возрастанию `sku_id`.

```sql
DROP TABLE IF EXISTS
    shelf_audit, outbound_picks, inbound_receipts, sku_catalog
CASCADE;

CREATE TABLE sku_catalog (
    sku_id   INT PRIMARY KEY,
    sku_name VARCHAR(40) NOT NULL
);

CREATE TABLE inbound_receipts (
    receipt_id INT PRIMARY KEY,
    sku_id     INT NOT NULL REFERENCES sku_catalog(sku_id),
    qty        INT NOT NULL
);

CREATE TABLE outbound_picks (
    pick_id     INT PRIMARY KEY,
    sku_id      INT NOT NULL REFERENCES sku_catalog(sku_id),
    qty         INT NOT NULL,
    pick_status VARCHAR(16) NOT NULL
);

CREATE TABLE shelf_audit (
    sku_id      INT PRIMARY KEY REFERENCES sku_catalog(sku_id),
    counted_qty INT NOT NULL
);

INSERT INTO sku_catalog (sku_id, sku_name) VALUES
    (101, 'SSD NVMe 1TB'),
    (102, 'DDR5 32GB Kit'),
    (103, 'SFP+ Cable 3m'),
    (104, 'RAID Controller'),
    (105, 'Thermal Paste');

INSERT INTO inbound_receipts (receipt_id, sku_id, qty) VALUES
    (1, 101, 30),
    (2, 101, 20),
    (3, 102, 25),
    (4, 102, 15),
    (5, 103, 15),
    (6, 104, 20);

INSERT INTO outbound_picks (pick_id, sku_id, qty, pick_status) VALUES
    (10, 101, 12, 'picked'),
    (11, 101, 8,  'picked'),
    (12, 102, 10, 'picked'),
    (13, 102, 8,  'cancelled'),
    (14, 104, 6,  'picked');

INSERT INTO shelf_audit (sku_id, counted_qty) VALUES
    (101, 30),
    (102, 27),
    (103, 0),
    (105, 4);
```

**Ожидаемый результат:**

```text
 sku_id |    sku_name     | book_qty | counted_qty | discrepancy
--------+-----------------+----------+-------------+-------------
    102 | DDR5 32GB Kit   |       30 |          27 |          -3
    103 | SFP+ Cable 3m   |       15 |           0 |         -15
    104 | RAID Controller |       14 |        NULL |        NULL
    105 | Thermal Paste   |        0 |           4 |           4
```

---

## 01-11. Активные подписки с недоплатой относительно цены тарифа

**Уровень:** `Medium+`

Служба безопасности биллинга проверяет корректность выданных доступов к платному сервису. Таблица `user_subscriptions` содержит подписки и полную стоимость периода `plan_price`. В `gateway_charges` лежат транзакции платежного шлюза трех типов (`charge_kind`): списание `'capture'`, возврат `'refund'` и отказ банка `'declined'`. В таблице `access_grants` ведется история выдачи токенов доступа: значение `NULL` в поле `revoked_at` означает, что токен сейчас активен. У одной подписки может быть несколько записей в `access_grants` (старые отозванные токены и сразу несколько действующих сессий на разных устройствах).

Чистая оплаченная сумма `net_paid` по подписке равна сумме всех `'capture'` минус сумма всех `'refund'` (записи `'declined'` баланс не меняют; если успешных операций не было, `net_paid` равен `0`).

Найдите подписки, у которых прямо сейчас действует хотя бы один неотмененный доступ (пустое поле `revoked_at`), но чистая оплата `net_paid` строго меньше цены тарифа `plan_price`. Выведите `sub_id`, `user_email`, `plan_price`, `net_paid` и сумму недоплаты `shortfall` (`plan_price - net_paid`). Отсортируйте строки по убыванию `shortfall`, а при равенстве - по возрастанию `sub_id`.

```sql
DROP TABLE IF EXISTS
    access_grants, gateway_charges, user_subscriptions
CASCADE;

CREATE TABLE user_subscriptions (
    sub_id     INT PRIMARY KEY,
    user_email VARCHAR(40) NOT NULL,
    plan_price INT NOT NULL
);

CREATE TABLE gateway_charges (
    charge_id   INT PRIMARY KEY,
    sub_id      INT NOT NULL REFERENCES user_subscriptions(sub_id),
    amount      INT NOT NULL,
    charge_kind VARCHAR(16) NOT NULL
);

CREATE TABLE access_grants (
    grant_id   INT PRIMARY KEY,
    sub_id     INT NOT NULL REFERENCES user_subscriptions(sub_id),
    granted_at TIMESTAMP NOT NULL,
    revoked_at TIMESTAMP
);

INSERT INTO user_subscriptions (sub_id, user_email, plan_price) VALUES
    (1, 'anna@corp.ru',  1000),
    (2, 'boris@corp.ru', 1500),
    (3, 'clara@corp.ru', 1200),
    (4, 'denis@corp.ru', 1000),
    (5, 'elena@corp.ru', 2000);

INSERT INTO gateway_charges (
    charge_id, sub_id, amount, charge_kind
) VALUES
    (101, 1, 600,  'capture'),
    (102, 2, 1500, 'capture'),
    (103, 2, 400,  'refund'),
    (104, 3, 1200, 'declined'),
    (105, 4, 600,  'capture'),
    (106, 4, 400,  'capture'),
    (107, 4, 400,  'declined'),
    (108, 5, 500,  'capture');

INSERT INTO access_grants (
    grant_id, sub_id, granted_at, revoked_at
) VALUES
    (201, 1, '2026-10-01 10:00:00', '2026-10-31 23:59:00'),
    (202, 1, '2026-11-01 09:00:00', NULL),
    (203, 1, '2026-11-02 18:30:00', NULL),
    (204, 2, '2026-11-01 12:00:00', NULL),
    (205, 3, '2026-11-05 08:15:00', NULL),
    (206, 4, '2026-11-03 14:00:00', NULL),
    (207, 5, '2026-11-01 11:00:00', '2026-11-04 19:00:00');
```

**Ожидаемый результат:**

```text
 sub_id |  user_email   | plan_price | net_paid | shortfall
--------+---------------+------------+----------+-----------
      3 | clara@corp.ru |       1200 |        0 |      1200
      1 | anna@corp.ru  |       1000 |      600 |       400
      2 | boris@corp.ru |       1500 |     1100 |       400
```

---

## 01-12. Сквозной аудит потерь микробатчей producer -> broker -> sink

**Уровень:** `Medium+`

Стриминговый конвейер доставляет микробатчи через три звена, и каждое звено пишет собственный журнал:

- `producer_batches` - сколько строк `produced_rows` отправил сервис-источник в батче `batch_id`;
- `broker_offsets` - сколько строк `accepted_rows` приняли отдельные партиции брокера по этому батчу (один батч раскладывается сразу по нескольким партициям, а при сетевом обрыве записей в брокере может не оказаться вовсе);
- `sink_commits` - попытки записи батча в целевое хранилище со статусами `'committed'` и `'aborted'` (учитывать в доставке можно только `'committed'`, откатившиеся транзакции `'aborted'` в приемнике не сохраняются).

По каждому `batch_id` из `producer_batches` сопоставьте исходное число строк `produced_rows`, суммарно принятое всеми партициями брокера `accepted_rows` (`0`, если записей нет) и суммарно записанное в приемник по успешным коммитам `written_rows` (`0`, если успешных коммитов нет). Оставьте в отчете только те батчи, где эти три числа не равны между собой, и определите звено первой аномалии `failure_stage`:

- `'broker_loss'` - если уже `accepted_rows` отличается от `produced_rows`;
- `'sink_loss'` - если брокер принял ровно `produced_rows`, но `written_rows` разошелся с этим числом.

Выведите `batch_id`, `topic_name`, `produced_rows`, `accepted_rows`, `written_rows`, `failure_stage`. Отсортируйте строки по возрастанию `batch_id`.

```sql
DROP TABLE IF EXISTS
    sink_commits, broker_offsets, producer_batches
CASCADE;

CREATE TABLE producer_batches (
    batch_id      VARCHAR(16) PRIMARY KEY,
    topic_name    VARCHAR(32) NOT NULL,
    produced_rows INT NOT NULL
);

CREATE TABLE broker_offsets (
    batch_id      VARCHAR(16) NOT NULL
        REFERENCES producer_batches(batch_id),
    partition_id  INT NOT NULL,
    accepted_rows INT NOT NULL,
    PRIMARY KEY (batch_id, partition_id)
);

CREATE TABLE sink_commits (
    commit_id    INT PRIMARY KEY,
    batch_id     VARCHAR(16) NOT NULL
        REFERENCES producer_batches(batch_id),
    commit_state VARCHAR(16) NOT NULL,
    written_rows INT NOT NULL
);

INSERT INTO producer_batches (
    batch_id, topic_name, produced_rows
) VALUES
    ('B-101', 'orders_cdc',   1000),
    ('B-102', 'orders_cdc',   800),
    ('B-103', 'payments_cdc', 500),
    ('B-104', 'payments_cdc', 400),
    ('B-105', 'clicks_raw',   1200);

INSERT INTO broker_offsets (
    batch_id, partition_id, accepted_rows
) VALUES
    ('B-101', 0, 600),
    ('B-101', 1, 400),
    ('B-102', 0, 450),
    ('B-102', 1, 300),
    ('B-103', 0, 250),
    ('B-103', 1, 250),
    ('B-105', 0, 1200);

INSERT INTO sink_commits (
    commit_id, batch_id, commit_state, written_rows
) VALUES
    (1, 'B-101', 'aborted',   1000),
    (2, 'B-101', 'committed', 600),
    (3, 'B-101', 'committed', 400),
    (4, 'B-102', 'committed', 750),
    (5, 'B-103', 'aborted',   200),
    (6, 'B-103', 'committed', 300),
    (7, 'B-105', 'aborted',   1200);
```

**Ожидаемый результат:**

```text
 batch_id |  topic_name  | produced_rows | accepted_rows | written_rows | failure_stage
----------+--------------+---------------+---------------+--------------+---------------
 B-102    | orders_cdc   |           800 |           750 |          750 | broker_loss
 B-103    | payments_cdc |           500 |           500 |          300 | sink_loss
 B-104    | payments_cdc |           400 |             0 |            0 | broker_loss
 B-105    | clicks_raw   |          1200 |          1200 |            0 | sink_loss
```

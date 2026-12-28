[Задачник](../README.md) / [Модуль 07](README.md)

# 07-05. Подневная загрузка коворкингов: разворот интервалов абонементов на календарь

**Уровень:** `Medium`

Операционный директор сети коворкингов оценивает ежедневную заполняемость площадок за контрольную пятидневку с `2026-03-11` по `2026-03-15` включительно. Все локации сети перечислены в справочнике `coworking_hubs`: идентификатор площадки `hub_id`, короткий код локации `hub_code` и общая вместимость в рабочих местах `capacity_seats`.

Оформленные корпоративные и индивидуальные абонементы хранятся в таблице `resident_contracts`: номер договора `contract_id`, идентификатор площадки `hub_id`, дата начала доступа `valid_from`, включительная дата последнего дня действия `valid_to` (для бессрочных действующих договоров поле содержит `NULL`), число закрепленных за клиентом мест `booked_seats` и статус договора `contract_state` (`'ACTIVE'` для действующих договоров и `'CANCELLED'` для заявок, аннулированных до старта).

В расчете занятости участвуют только договоры со статусом `'ACTIVE'`, период действия которых накрывает конкретный календарный день отчета (включая обе граничные даты `valid_from` и `valid_to`). Если в выбранный день на площадке нет ни одного активного абонемента, строка этой площадки за этот день все равно должна присутствовать в выдаче с нулями.

Выведите для каждой площадки из `coworking_hubs` и каждого календарного дня от `2026-03-11` до `2026-03-15` включительно:
- `hub_code` - код коворкинга;
- `report_day` - календарную дату дня из пятидневного окна;
- `active_contracts_cnt` - количество активных договоров на площадке в этот день (или `0`);
- `occupied_seats` - суммарное число занятых мест `booked_seats` по этим договорам (или `0`);
- `utilization_pct` - долю `occupied_seats` от вместимости `capacity_seats` в процентах, округленную до `1` знака после запятой (при отсутствии занятых мест или нулевой вместимости площадки выведите `0.0`).

Отсортируйте результат по возрастанию `hub_code`, а внутри площадки - по возрастанию `report_day`.

```sql
DROP TABLE IF EXISTS resident_contracts, coworking_hubs CASCADE;

CREATE TABLE coworking_hubs (
    hub_id         INT PRIMARY KEY,
    hub_code       VARCHAR(16) NOT NULL UNIQUE,
    capacity_seats INT NOT NULL
);

CREATE TABLE resident_contracts (
    contract_id    INT PRIMARY KEY,
    hub_id         INT NOT NULL REFERENCES coworking_hubs(hub_id),
    valid_from     DATE NOT NULL,
    valid_to       DATE,
    booked_seats   INT NOT NULL,
    contract_state VARCHAR(12) NOT NULL
);

INSERT INTO coworking_hubs (hub_id, hub_code, capacity_seats) VALUES
    (1, 'HUB-ARBAT', 20),
    (2, 'HUB-NEVA',  15),
    (3, 'HUB-URAL',  12);

INSERT INTO resident_contracts
    (contract_id, hub_id, valid_from, valid_to, booked_seats, contract_state)
VALUES
    (101, 1, '2026-03-01', NULL,         4, 'ACTIVE'),
    (102, 1, '2026-03-10', '2026-03-13', 4, 'ACTIVE'),
    (103, 1, '2026-03-13', '2026-03-20', 7, 'ACTIVE'),
    (104, 1, '2026-03-12', '2026-03-15', 5, 'CANCELLED'),
    (201, 2, '2026-03-01', '2026-03-10', 6, 'ACTIVE'),
    (202, 2, '2026-03-12', '2026-03-12', 5, 'ACTIVE'),
    (203, 2, '2026-03-14', NULL,         2, 'ACTIVE'),
    (204, 2, '2026-03-11', NULL,        10, 'CANCELLED');
```

**Ожидаемый результат:**

```text
 hub_code  | report_day | active_contracts_cnt | occupied_seats | utilization_pct
-----------+------------+----------------------+----------------+-----------------
 HUB-ARBAT | 2026-03-11 |                    2 |              8 |            40.0
 HUB-ARBAT | 2026-03-12 |                    2 |              8 |            40.0
 HUB-ARBAT | 2026-03-13 |                    3 |             15 |            75.0
 HUB-ARBAT | 2026-03-14 |                    2 |             11 |            55.0
 HUB-ARBAT | 2026-03-15 |                    2 |             11 |            55.0
 HUB-NEVA  | 2026-03-11 |                    0 |              0 |             0.0
 HUB-NEVA  | 2026-03-12 |                    1 |              5 |            33.3
 HUB-NEVA  | 2026-03-13 |                    0 |              0 |             0.0
 HUB-NEVA  | 2026-03-14 |                    1 |              2 |            13.3
 HUB-NEVA  | 2026-03-15 |                    1 |              2 |            13.3
 HUB-URAL  | 2026-03-11 |                    0 |              0 |             0.0
 HUB-URAL  | 2026-03-12 |                    0 |              0 |             0.0
 HUB-URAL  | 2026-03-13 |                    0 |              0 |             0.0
 HUB-URAL  | 2026-03-14 |                    0 |              0 |             0.0
 HUB-URAL  | 2026-03-15 |                    0 |              0 |             0.0
```

---

[<- 07-04](07-04-grocery-receipt-items-jsonb-unnest.md) | [Оглавление модуля](README.md) | [07-06 ->](07-06-nightlife-restaurant-operational-day-shift.md)

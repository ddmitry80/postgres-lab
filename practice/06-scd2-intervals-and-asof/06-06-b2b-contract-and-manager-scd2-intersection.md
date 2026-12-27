[Задачник](../README.md) / [Модуль 06](README.md)

# 06-06. Пересечение двух независимых историй SCD Type 2: тариф клиента и аккаунт-менеджер

**Уровень:** `Medium`

Финансовый контроллинг B2B-платформы собирает витрину для расчета квартальных бонусов коммерческого блока. История тарифных планов корпоративных клиентов ведется в биллинговой таблице `client_tier_scd2` (`tier_ver_id`, `client_id`, код тарифа `tier_code`, границы `valid_from` и `valid_to`), а история закрепления персональных менеджеров - отдельно в CRM-таблице `client_manager_scd2` (`mgr_ver_id`, `client_id`, логин сотрудника `manager_login`, границы `valid_from` и `valid_to`).

Обе таблицы используют полуоткрытые интервалы `[valid_from, valid_to)`, где `valid_to IS NULL` означает действующую открытую запись, а внутри каждой таблицы по отдельности версии одного клиента никогда не перекрываются. События в двух системах происходят в разные дни: клиент мог подключить самостоятельный тариф за несколько недель до выделения менеджера, сменить менеджера посреди действия тарифа или остаться на пару недель без куратора во время передачи портфеля.

Постройте единую хронологию периодов, на которых у клиента **одновременно** действовали и версия тарифа, и назначенный аккаунт-менеджер:

- началом общего отрезка `effective_from` служит более поздняя из двух дат старта пересекающихся версий;
- концом общего отрезка `effective_to` служит более ранняя из двух дат закрытия, а когда обе пересекающиеся версии остаются открытыми (`valid_to IS NULL`), поле `effective_to` тоже должно остаться `NULL`;
- периоды без второй стороны, а также точечные касания границ в одну дату (когда `valid_to` одной записи равен `valid_from` другой и общей длительности у них нет) в итоговую выборку попадать не должны.

Выведите колонки:

- `client_id` - идентификатор клиента;
- `tier_code` - код тарифа на общем отрезке;
- `manager_login` - логин закрепленного менеджера на общем отрезке;
- `effective_from` - дата начала совместного действия пары;
- `effective_to` - дата окончания совместного действия пары (`NULL` для открытого периода).

Отсортируйте результат по возрастанию `client_id`, `effective_from`.

```sql
DROP TABLE IF EXISTS client_tier_scd2 CASCADE;
DROP TABLE IF EXISTS client_manager_scd2 CASCADE;

CREATE TABLE client_tier_scd2 (
    tier_ver_id INT PRIMARY KEY,
    client_id   INT NOT NULL,
    tier_code   VARCHAR(16) NOT NULL,
    valid_from  DATE NOT NULL,
    valid_to    DATE,
    CHECK (valid_to IS NULL OR valid_to > valid_from)
);

CREATE TABLE client_manager_scd2 (
    mgr_ver_id    INT PRIMARY KEY,
    client_id     INT NOT NULL,
    manager_login VARCHAR(24) NOT NULL,
    valid_from    DATE NOT NULL,
    valid_to      DATE,
    CHECK (valid_to IS NULL OR valid_to > valid_from)
);

INSERT INTO client_tier_scd2
    (tier_ver_id, client_id, tier_code, valid_from, valid_to)
VALUES
    (1, 10, 'START',      '2025-01-01', '2025-04-01'),
    (2, 10, 'GROWTH',     '2025-04-01', '2025-09-01'),
    (3, 10, 'ENTERPRISE', '2025-09-01', NULL),
    (4, 20, 'START',      '2025-01-10', '2025-05-01'),
    (5, 20, 'GROWTH',     '2025-05-01', '2025-10-01'),
    (6, 30, 'PRO',        '2025-03-01', NULL);

INSERT INTO client_manager_scd2
    (mgr_ver_id, client_id, manager_login, valid_from, valid_to)
VALUES
    (101, 10, 'a.sokolov', '2025-02-15', '2025-06-01'),
    (102, 10, 'm.volkova', '2025-06-01', NULL),
    (103, 20, 'd.petrov',  '2025-01-10', '2025-05-01'),
    (104, 20, 'a.sokolov', '2025-05-01', NULL),
    (105, 30, 'e.kuzmina', '2025-03-01', '2025-05-01'),
    (106, 30, 'm.volkova', '2025-05-15', NULL);
```

**Ожидаемый результат:**

```text
 client_id | tier_code  | manager_login | effective_from | effective_to
-----------+------------+---------------+----------------+--------------
        10 | START      | a.sokolov     | 2025-02-15     | 2025-04-01
        10 | GROWTH     | a.sokolov     | 2025-04-01     | 2025-06-01
        10 | GROWTH     | m.volkova     | 2025-06-01     | 2025-09-01
        10 | ENTERPRISE | m.volkova     | 2025-09-01     | NULL
        20 | START      | d.petrov      | 2025-01-10     | 2025-05-01
        20 | GROWTH     | a.sokolov     | 2025-05-01     | 2025-10-01
        30 | PRO        | e.kuzmina     | 2025-03-01     | 2025-05-01
        30 | PRO        | m.volkova     | 2025-05-15     | NULL
```

---

[<- 06-05](06-05-scd2-broken-timeline-audit.md) | [Оглавление модуля](README.md) | [06-07 ->](06-07-marketplace-promo-price-asof-ttl.md)

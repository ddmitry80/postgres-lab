[Задачник](../README.md) / [Модуль 01](README.md)

# 01-11. Активные подписки с недоплатой относительно цены тарифа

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
    (105, 4, 500,  'capture'),
    (106, 4, 500,  'capture'),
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

[<- 01-10](01-10-warehouse-book-vs-shelf-audit.md) | [Оглавление модуля](README.md) | [01-12 ->](01-12-microbatch-pipeline-loss-audit.md)

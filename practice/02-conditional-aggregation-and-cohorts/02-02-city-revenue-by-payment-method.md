[Задачник](../README.md) / [Модуль 02](README.md)

# 02-02. Разворот выручки сети магазинов по способам оплаты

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
    (12, 'Samara',      'bnpl', 1000),
    (13, 'Ufa',         'card',    0);
```

**Ожидаемый результат:**

```text
 store_city  | card_rev | sbp_rev | bnpl_rev | total_rev | sbp_share_pct
-------------+----------+---------+----------+-----------+---------------
 Kazan       |     3500 |    1500 |     3000 |      8000 |          18.8
 Novosibirsk |     4000 |    2000 |        0 |      6000 |          33.3
 Perm        |     4000 |       0 |        0 |      4000 |           0.0
 Samara      |        0 |    3000 |     1000 |      4000 |          75.0
 Ufa         |        0 |       0 |        0 |         0 |          NULL
```

---

[<- 02-01](02-01-nightly-pipeline-reliability.md) | [Оглавление модуля](README.md) | [02-03 ->](02-03-marketplace-net-gmv-and-losses.md)

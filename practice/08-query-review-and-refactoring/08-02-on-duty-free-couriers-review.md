[Задачник](../README.md) / [Модуль 08](README.md)

# 08-02. Ревью выборки свободных курьеров на текущей смене

**Уровень:** `Medium-`

Диспетчерская экспресс-доставки отслеживает вышедших на линию курьеров по таблице смен `courier_shifts` и текущие заказы дня в таблице `current_orders`. Для ручного назначения срочных доставок нужен актуальный список курьеров, которые сейчас находятся на смене (`on_duty = TRUE`) и не ведут ни одного незавершенного заказа.

Пока новый заказ (`'NEW'`) или снятый с исполнителя заказ в сборке (`'PICKING'`) ждет курьера в очереди автоназначения, поле `courier_id` в `current_orders` остается пустым (`NULL`). Закрытые доставки имеют статус `'DONE'`, а курьер считается занятым, если за ним закреплен заказ в статусе `'PICKING'` или `'DELIVERING'`.

Выведите столбцы `courier_id`, `courier_name`, `zone_code`. Отсортируйте строки по `zone_code`, а затем по `courier_id`.

Стажер подготовил запрос ниже, но его выдача расходится с бизнес-требованиями. На ревью пришлите короткое объяснение своими словами, в чем именно ошибся стажер, и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS current_orders, courier_shifts CASCADE;

CREATE TABLE courier_shifts (
    courier_id   INT PRIMARY KEY,
    courier_name VARCHAR(40) NOT NULL,
    zone_code    VARCHAR(12) NOT NULL,
    on_duty      BOOLEAN NOT NULL
);

CREATE TABLE current_orders (
    order_id    INT PRIMARY KEY,
    courier_id  INT REFERENCES courier_shifts(courier_id),
    order_state VARCHAR(16) NOT NULL
);

INSERT INTO courier_shifts (courier_id, courier_name, zone_code, on_duty) VALUES
    (11, 'Илья Сомов',   'CENTER', TRUE),
    (12, 'Анна Ким',     'CENTER', TRUE),
    (13, 'Марат Алиев',  'NORTH',  TRUE),
    (14, 'Олег Фомин',   'NORTH',  FALSE),
    (15, 'Дарья Гусева', 'SOUTH',  TRUE),
    (16, 'Павел Зотов',  'CENTER', TRUE);

INSERT INTO current_orders (order_id, courier_id, order_state) VALUES
    (501, 11,   'DONE'),
    (502, 12,   'DELIVERING'),
    (503, 15,   'PICKING'),
    (504, NULL, 'NEW'),
    (505, NULL, 'PICKING'),
    (506, 15,   'DONE');
```

**Запрос стажера:**

```sql
SELECT
    s.courier_id,
    s.courier_name,
    s.zone_code
FROM courier_shifts AS s
WHERE s.on_duty = TRUE
  AND s.courier_id NOT IN (
      SELECT o.courier_id
      FROM current_orders AS o
      WHERE o.order_state IN ('PICKING', 'DELIVERING')
  )
ORDER BY s.zone_code, s.courier_id;
```

**Ожидаемый результат:**

```text
 courier_id | courier_name | zone_code
------------+--------------+-----------
         11 | Илья Сомов   | CENTER
         16 | Павел Зотов  | CENTER
         13 | Марат Алиев  | NORTH
```

---

[<- 08-01](08-01-push-campaign-opens-review.md) | [Оглавление модуля](README.md) | [08-03 ->](08-03-b2b-invoices-shipments-payments-review.md)

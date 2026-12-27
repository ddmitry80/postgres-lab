[Задачник](../README.md) / [Модуль 03](README.md)

# 03-08. Сводка эволюции заявки из журнала ревизий за один проход

**Уровень:** `Medium`

Сервис бронирования офисных переговорных пишет каждую правку заявки в таблицу аудита `booking_audit`: номер заявки `booking_id`, возрастающий номер ревизии `rev_no` (нумерация внутри заявки не обязана начинаться с единицы или идти без пропусков), код комнаты `room_code`, число участников `headcount` и статус `status`.

Соберите витрину истории заявок, где каждой `booking_id` соответствует ровно одна итоговая строка:

- `revisions_cnt` - общее количество ревизий заявки в журнале;
- `initial_room` и `initial_headcount` - запрошенная комната и вместимость из самой ранней ревизии (с минимальным `rev_no`);
- `final_room`, `final_headcount` и `final_status` - комната, вместимость и статус из самой поздней ревизии (с максимальным `rev_no`);
- `room_changed` - булев признак (`true`, если `final_room` отличается от `initial_room`, и `false`, если они совпадают, даже когда в промежуточных ревизиях выбиралась другая комната; в консоли `psql` булев тип отображается как `t` и `f`).

Выведите столбцы `booking_id`, `revisions_cnt`, `initial_room`, `initial_headcount`, `final_room`, `final_headcount`, `final_status`, `room_changed`. Отсортируйте результат по возрастанию `booking_id`.

```sql
DROP TABLE IF EXISTS booking_audit CASCADE;

CREATE TABLE booking_audit (
    booking_id INT NOT NULL,
    rev_no     INT NOT NULL,
    room_code  VARCHAR(16) NOT NULL,
    headcount  INT NOT NULL,
    status     VARCHAR(16) NOT NULL,
    PRIMARY KEY (booking_id, rev_no)
);

INSERT INTO booking_audit
    (booking_id, rev_no, room_code, headcount, status)
VALUES
    (1001, 1, 'A-101', 6,  'CREATED'),
    (1001, 2, 'A-101', 8,  'UPDATED'),
    (1001, 3, 'B-205', 12, 'CONFIRMED'),
    (1002, 1, 'C-301', 4,  'CONFIRMED'),
    (1003, 1, 'A-102', 10, 'CREATED'),
    (1003, 2, 'B-201', 14, 'UPDATED'),
    (1003, 3, 'A-102', 9,  'CONFIRMED'),
    (1004, 2, 'B-205', 12, 'CREATED'),
    (1004, 5, 'D-400', 20, 'CANCELLED'),
    (1005, 1, 'C-302', 5,  'CREATED'),
    (1005, 2, 'C-302', 6,  'CONFIRMED');
```

**Ожидаемый результат:**

```text
 booking_id | revisions_cnt | initial_room | initial_headcount | final_room | final_headcount | final_status | room_changed
------------+---------------+--------------+-------------------+------------+-----------------+--------------+--------------
       1001 |             3 | A-101        |                 6 | B-205      |              12 | CONFIRMED    | t
       1002 |             1 | C-301        |                 4 | C-301      |               4 | CONFIRMED    | f
       1003 |             3 | A-102        |                10 | A-102      |               9 | CONFIRMED    | f
       1004 |             2 | B-205        |                12 | D-400      |              20 | CANCELLED    | t
       1005 |             2 | C-302        |                 5 | C-302      |               6 | CONFIRMED    | f
```

---

[<- 03-07](03-07-primary-and-backup-suppliers.md) | [Оглавление модуля](README.md) | [03-09 ->](03-09-counterparty-golden-record.md) | [По слоям: 04-05 ->](../04-window-dynamics-and-frames/04-05-antifraud-rolling-24h-velocity.md)

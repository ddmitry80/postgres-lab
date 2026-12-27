[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-02. Выгрузка билетов и пассажиров по особо крупным бронированиям

**Уровень:** `Medium-`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Не более 1 индекса + SQL`

Служба корпоративного сопровождения сверяет список пассажиров по самым дорогим заказам в базе (`total_amount >= 1210000`), соединяя `bookings.bookings` и `bookings.tickets` по коду `book_ref`.

Под этот порог попадают считанные заказы, однако запрос долго выполняется и вычитывает десятки тысяч страниц с диска. Добейтесь быстрого соединения таблиц (не более одного индекса + `SQL`), сохранив столбцы `book_ref`, `total_amount`, `ticket_no`, `passenger_name` и сортировку по убыванию `total_amount`, а при равенстве - по возрастанию `book_ref, ticket_no`.

На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему) и ваше решение (`CREATE INDEX` + итоговый `SELECT`).

```sql
SELECT
    b.book_ref,
    b.total_amount,
    t.ticket_no,
    t.passenger_name
FROM bookings.bookings AS b
JOIN bookings.tickets AS t
    ON t.book_ref = b.book_ref
WHERE b.total_amount >= 1210000
ORDER BY b.total_amount DESC, b.book_ref, t.ticket_no;
```

**Ожидаемый результат:**

```text
 book_ref | total_amount |   ticket_no   |   passenger_name
----------+--------------+---------------+--------------------
 319D65   |   1308700.00 | 0005432661424 | ALEKSANDR FROLOV
 319D65   |   1308700.00 | 0005432661425 | EKATERINA POTAPOVA
 319D65   |   1308700.00 | 0005432661426 | OLESYA NAZAROVA
 319D65   |   1308700.00 | 0005432661427 | NIKITA PAVLOV
 BC7A15   |   1211000.00 | 0005433764303 | ANDREY YAKOVLEV
 BC7A15   |   1211000.00 | 0005433764304 | VIKTOR BORISOV
 BC7A15   |   1211000.00 | 0005433764305 | ANNA GERASIMOVA
 BC7A15   |   1211000.00 | 0005433764306 | DARYA MELNIKOVA
```

---

[<- qpt-01](qpt-01-sargable-daily-bookings-extract.md) | [Оглавление модуля](README.md) | [qpt-03 ->](qpt-03-noshow-composite-key-order.md)

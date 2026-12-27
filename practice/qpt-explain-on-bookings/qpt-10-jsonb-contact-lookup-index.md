[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-10. Розыск бронирований по электронным адресам в JSONB-профиле пассажиров

**Уровень:** `Medium+`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Не более 1 индекса + SQL`

Сервис клиентской поддержки ищет билеты и суммы заказов по списку точных адресов `email`, которые хранятся внутри `JSONB`-поля `contact_data` таблицы `bookings.tickets` (2.95 млн строк), и подтягивает реквизиты заказа из `bookings.bookings` (2.11 млн строк). На пачке из пяти обращений запрос читает десятки тысяч страниц с диска и нагружает оба воркера параллельным сканированием.

Добейтесь точечного поиска по списку непустых адресов `email`, добавив не более одного компактного и быстро строящегося индекса и при необходимости поправив `SELECT`. Запрос должен остаться эквивалентным исходному на любых допустимых данных схемы (в том числе при `contact_data IS NULL` и отсутствии ключа `email`), сохранив состав колонок, время `book_utc` в `UTC` и сортировку `email, t.ticket_no`.

На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему) и ваше решение (`CREATE INDEX` + итоговый `SELECT`).

```sql
SELECT
    t.contact_data ->> 'email' AS email,
    t.ticket_no,
    t.passenger_name,
    t.book_ref,
    b.book_date AT TIME ZONE 'UTC' AS book_utc,
    b.total_amount
FROM bookings.tickets t
JOIN bookings.bookings b
    ON b.book_ref = t.book_ref
WHERE COALESCE(t.contact_data ->> 'email', '') IN (
    'e.belova.07121974@postgrespro.ru',
    'ilya_krasnov_081985@postgrespro.ru',
    'zinaidaandreeva.111975@postgrespro.ru',
    'maksim-kulikov1961@postgrespro.ru',
    'v.gavrilov_081962@postgrespro.ru'
)
ORDER BY email, t.ticket_no;
```

**Ожидаемый результат:**

```text
                 email                 |   ticket_no   |   passenger_name    | book_ref |      book_utc       | total_amount
---------------------------------------+---------------+---------------------+----------+---------------------+--------------
 e.belova.07121974@postgrespro.ru      | 0005432000287 | ELENA BELOVA        | CDE08B   | 2016-07-31 03:16:00 |      6200.00
 ilya_krasnov_081985@postgrespro.ru    | 0005432000293 | ILYA KRASNOV        | 739B4E   | 2016-08-03 22:02:00 |      6200.00
 maksim-kulikov1961@postgrespro.ru     | 0005432000298 | MAKSIM KULIKOV      | 17E8A6   | 2016-08-08 06:58:00 |      6200.00
 v.gavrilov_081962@postgrespro.ru      | 0005432000299 | VYACHESLAV GAVRILOV | 5ED7AD   | 2016-08-09 11:40:00 |     12400.00
 zinaidaandreeva.111975@postgrespro.ru | 0005432000296 | ZINAIDA ANDREEVA    | FF599F   | 2016-08-06 18:55:00 |     24700.00
```

---

[<- qpt-09](qpt-09-partial-index-delayed-departures.md) | [Оглавление модуля](README.md) | [qpt-11 ->](qpt-11-correlated-subplan-fare-outliers.md)

[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-08. Топ часто летающих билетов сезона без пролива широких строк на диск

**Уровень:** `Medium`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Только SQL (схему менять нельзя)`

Витрина программы лояльности ищет 10 билетов с наибольшим числом совершенных перелетов (`status = 'Arrived'`) с плановым вылетом в июле 2017 года (`scheduled_departure` от `'2017-07-01 00:00:00+00'` включительно до `'2017-08-01 00:00:00+00'` исключительно). В выгрузку попадают `ticket_no`, имя пассажира `passenger_name`, телефон `phone` (`contact_data ->> 'phone'`), число перелетов за этот месяц `flights_cnt` и их суммарная стоимость `total_spend`. Строки упорядочены по убыванию `flights_cnt`, затем по убыванию `total_spend`, а при полном равенстве - по возрастанию `ticket_no`.

При стандартном `work_mem = '4MB'` запрос вычитывает все страницы широкой таблицы `tickets` вместе с `JSONB`-контактами и сбрасывает на диск сотни мегабайт временных блоков. Оптимизируйте `SELECT` без изменения схемы БД, сохранив точный результат и порядок строк. На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему) и переписанный `SELECT`.

```sql
SELECT
    t.ticket_no,
    t.passenger_name,
    t.contact_data ->> 'phone' AS phone,
    COUNT(*) AS flights_cnt,
    SUM(tf.amount) AS total_spend
FROM bookings.tickets t
JOIN bookings.ticket_flights tf ON tf.ticket_no = t.ticket_no
JOIN bookings.flights f ON f.flight_id = tf.flight_id
WHERE f.status = 'Arrived'
  AND f.scheduled_departure >= TIMESTAMPTZ '2017-07-01 00:00:00+00'
  AND f.scheduled_departure <  TIMESTAMPTZ '2017-08-01 00:00:00+00'
GROUP BY t.ticket_no, t.passenger_name, t.contact_data
ORDER BY flights_cnt DESC, total_spend DESC, t.ticket_no
LIMIT 10;
```

**Ожидаемый результат:**

```text
   ticket_no   |   passenger_name   |    phone     | flights_cnt | total_spend
---------------+--------------------+--------------+-------------+-------------
 0005432658533 | NIKOLAY KONOVALOV  | +70068828567 |           6 |   433200.00
 0005432664083 | SERGEY KUZNECOV    | +70771418672 |           6 |   433200.00
 0005432662997 | YULIYA DMITRIEVA   | +70131290139 |           6 |   432200.00
 0005432660791 | SNEZHANA NIKITINA  | +70601611411 |           6 |   423000.00
 0005432660764 | LYUBOV SCHERBAKOVA | +70330804925 |           6 |   422400.00
 0005432660767 | NIKITA KRASNOV     | +70236862225 |           6 |   422400.00
 0005432662989 | OLGA RODIONOVA     | +70387666673 |           6 |   420200.00
 0005435787322 | ANDREY SOROKIN     | +70768295669 |           6 |   417800.00
 0005435787323 | NIKOLAY KOROLEV    | +70648142907 |           6 |   417800.00
 0005432661859 | NADEZHDA FEDOROVA  | +70259797115 |           6 |   394000.00
```

---

[<- qpt-07](qpt-07-covering-index-cabin-revenue.md) | [Оглавление модуля](README.md) | [qpt-09 ->](qpt-09-partial-index-delayed-departures.md)

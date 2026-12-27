[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-03. Аудит неявки на посадку по серии регулярных рейсов маршрута

**Уровень:** `Medium-`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Не более 1 индекса + SQL`

Операционный монитор проверяет серию ежедневных вылетов рейса `PG0118` за период с `2017-08-10` по `2017-08-15` (в `UTC`) в рабочих статусах `'Arrived'`, `'Departed'`, `'On Time'` и `'Delayed'`. Отчет ищет проданные билеты бизнес-класса (`fare_conditions = 'Business'`), по которым в `bookings.boarding_passes` так и не появился посадочный талон.

За выбранные шесть суток по маршруту прошло всего 6 рейсов, но запрос сканирует миллионы строк и нагружает ввод-вывод. Ускорьте выполнение (не более одного индекса + `SQL`), сохранив вывод столбцов `flight_id`, `dep_date`, `ticket_no`, `fare_conditions`, `amount` и сортировку `f.scheduled_departure, tf.ticket_no`.

На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему штатные ключи не помогли) и ваше решение (`CREATE INDEX` + итоговый `SELECT`).

```sql
SELECT
    f.flight_id,
    (f.scheduled_departure AT TIME ZONE 'UTC')::date AS dep_date,
    tf.ticket_no,
    tf.fare_conditions,
    tf.amount
FROM bookings.flights AS f
JOIN bookings.ticket_flights AS tf
    ON tf.flight_id = f.flight_id
LEFT JOIN bookings.boarding_passes AS bp
    ON bp.flight_id = tf.flight_id
   AND bp.ticket_no = tf.ticket_no
WHERE f.flight_no = 'PG0118'
  AND f.status IN ('Arrived', 'Departed', 'On Time', 'Delayed')
  AND f.scheduled_departure >= TIMESTAMPTZ '2017-08-10 00:00:00+00'
  AND f.scheduled_departure <  TIMESTAMPTZ '2017-08-16 00:00:00+00'
  AND tf.fare_conditions = 'Business'
  AND bp.ticket_no IS NULL
ORDER BY f.scheduled_departure, tf.ticket_no;
```

**Ожидаемый результат:**

```text
 flight_id |  dep_date  |   ticket_no   | fare_conditions |  amount
-----------+------------+---------------+-----------------+----------
     20137 | 2017-08-15 | 0005432287260 | Business        | 16100.00
     20137 | 2017-08-15 | 0005432329313 | Business        | 16100.00
     20137 | 2017-08-15 | 0005432329315 | Business        | 16100.00
     20137 | 2017-08-15 | 0005432329320 | Business        | 16100.00
     20137 | 2017-08-15 | 0005433438972 | Business        | 16100.00
```

---

[<- qpt-02](qpt-02-unindexed-fk-vip-tickets.md) | [Оглавление модуля](README.md) | [qpt-04 ->](qpt-04-latest-high-value-bookings-topn.md)

[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-11. Поиск ценовых выбросов эконом-класса без коррелированных повторных проходов

**Уровень:** `Medium+`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Только SQL (схему менять нельзя)`

Группа тарифного аудита разбирает пачку клиентских претензий по трем билетам (`0005432226078`, `0005434190391`, `0005434516087`). Из всех полетных сегментов эконом-класса этих билетов запрос оставляет только те сегменты, цена которых превышает средний чек всего эконом-класса того же рейса (`flight_id`) более чем на `5%`, и выводит рядом округленный до копеек средний тариф эконома по рейсу `flight_econ_avg`.

Запрос работает поверх реплики источника, где создавать индексы запрещено. Даже на трех билетах проверка выполняется несколько секунд и вычитывает сотни тысяч буферов, а на пачке из сотни претензий упирается в таймаут.

Перепишите `SELECT` без изменения схемы БД так, чтобы сократить объем чтений `bookings.ticket_flights` до одного прохода и сохранить точный результат, округление `flight_econ_avg` и сортировку `tf.ticket_no, f.flight_id`.

На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему) и ваш переписанный `SELECT`.

```sql
SELECT
    tf.ticket_no,
    f.flight_id,
    f.flight_no,
    f.scheduled_departure AT TIME ZONE 'UTC' AS departure_utc,
    tf.amount,
    ROUND(
        (
            SELECT AVG(tf2.amount)
            FROM bookings.ticket_flights tf2
            WHERE tf2.flight_id = tf.flight_id
              AND tf2.fare_conditions = 'Economy'
        ),
        2
    ) AS flight_econ_avg
FROM bookings.ticket_flights tf
JOIN bookings.flights f
    ON f.flight_id = tf.flight_id
WHERE tf.ticket_no IN (
    '0005432226078',
    '0005434190391',
    '0005434516087'
)
  AND tf.fare_conditions = 'Economy'
  AND tf.amount > 1.05 * (
      SELECT AVG(tf3.amount)
      FROM bookings.ticket_flights tf3
      WHERE tf3.flight_id = tf.flight_id
        AND tf3.fare_conditions = 'Economy'
  )
ORDER BY tf.ticket_no, f.flight_id;
```

**Ожидаемый результат:**

```text
   ticket_no   | flight_id | flight_no |    departure_utc    |  amount  | flight_econ_avg
---------------+-----------+-----------+---------------------+----------+-----------------
 0005432226078 |     15069 | PG0208    | 2017-08-05 17:40:00 | 67700.00 |        61763.83
 0005434190391 |     58499 | PG0114    | 2017-08-05 11:20:00 | 26000.00 |        23900.00
 0005434516087 |     58499 | PG0114    | 2017-08-05 11:20:00 | 26000.00 |        23900.00
 0005434516087 |    123851 | PG0042    | 2017-08-13 06:30:00 | 26000.00 |        23840.00
```

---

[<- qpt-10](qpt-10-jsonb-contact-lookup-index.md) | [Оглавление модуля](README.md) | [qpt-12 ->](qpt-12-capstone-cabin-load-factor-mart.md)

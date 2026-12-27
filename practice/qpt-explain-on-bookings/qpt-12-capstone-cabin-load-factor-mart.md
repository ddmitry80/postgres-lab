[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-12. Рефакторинг витрины загрузки салонов и неявок

**Уровень:** `Medium+`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Не более 1 индекса + SQL`

Инженер смежной команды собрал витрину оперативного контроля загрузки салонов по контрольному списку регулярных номеров рейсов за сутки `2017-08-15` (по `UTC`, без отмененных рейсов `status <> 'Cancelled'`). Для каждого рейса витрина считает паспортную вместимость борта `seat_capacity` по `bookings.seats`, число проданных билетов `sold_tickets` и выручку `flight_revenue` по `bookings.ticket_flights`, число выданных посадочных талонов `boarded_cnt` по `bookings.boarding_passes` и процент фактической занятости кресел `load_factor_pct`.

В выборку за `2017-08-15` попадают всего семь рейсов (утренние уже прилетели, дневные идут на посадку, на вечерний регистрация еще не открыта), однако запрос выполняется около восьми секунд, читает более полумиллиона буферов и сбрасывает мегабайты временных данных на диск.

Проведите полный рефакторинг запроса и добавьте не более одного индекса, чтобы витрина собиралась за миллисекунды без временных файлов на диске и лишних проходов по таблицам фактов. Сохраните точный результат на любых допустимых данных схемы (включая рейсы с нулем проданных билетов или нулем выданных посадочных талонов), типы и имена колонок и порядок сортировки `f.scheduled_departure, f.flight_id`.

На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (перечислите узкие места плана и их причины) и ваше решение (`CREATE INDEX` + итоговый `SELECT`).

```sql
SELECT
    f.flight_id,
    f.flight_no,
    f.aircraft_code,
    f.scheduled_departure AT TIME ZONE 'UTC' AS departure_utc,
    COUNT(DISTINCT s.seat_no) AS seat_capacity,
    COUNT(DISTINCT tf.ticket_no) AS sold_tickets,
    COALESCE(
        (
            SELECT SUM(tf2.amount)
            FROM bookings.ticket_flights tf2
            WHERE tf2.flight_id = f.flight_id
        ),
        0.00
    ) AS flight_revenue,
    COUNT(DISTINCT bp.ticket_no) AS boarded_cnt,
    ROUND(
        100.0 * COUNT(DISTINCT bp.ticket_no)
        / NULLIF(COUNT(DISTINCT s.seat_no), 0),
        2
    ) AS load_factor_pct
FROM bookings.flights f
JOIN bookings.seats s
    ON s.aircraft_code = f.aircraft_code
LEFT JOIN bookings.ticket_flights tf
    ON tf.flight_id = f.flight_id
LEFT JOIN bookings.boarding_passes bp
    ON bp.flight_id = tf.flight_id
   AND bp.ticket_no = tf.ticket_no
WHERE f.flight_no IN (
    'PG0107', 'PG0118', 'PG0168', 'PG0208', 'PG0222', 'PG0225', 'PG0417'
)
  AND f.status <> 'Cancelled'
  AND (f.scheduled_departure AT TIME ZONE 'UTC')::date = DATE '2017-08-15'
GROUP BY
    f.flight_id,
    f.flight_no,
    f.aircraft_code,
    f.scheduled_departure
ORDER BY f.scheduled_departure, f.flight_id;
```

**Ожидаемый результат:**

```text
 flight_id | flight_no | aircraft_code |    departure_utc    | seat_capacity | sold_tickets | flight_revenue | boarded_cnt | load_factor_pct
-----------+-----------+---------------+---------------------+---------------+--------------+----------------+-------------+-----------------
      1888 | PG0222    | 773           | 2017-08-15 08:05:00 |           402 |          338 |    11373700.00 |         338 |           84.08
     34520 | PG0225    | 773           | 2017-08-15 09:50:00 |           402 |          342 |     6141000.00 |         342 |           85.07
     98650 | PG0417    | CR2           | 2017-08-15 16:50:00 |            50 |           22 |       90600.00 |           7 |           14.00
     20137 | PG0118    | SU9           | 2017-08-15 16:55:00 |            97 |           65 |      449300.00 |          15 |           15.46
    166349 | PG0107    | SU9           | 2017-08-15 16:55:00 |            97 |           65 |      570200.00 |          14 |           14.43
      8421 | PG0168    | 319           | 2017-08-15 17:05:00 |           116 |           45 |     3802800.00 |           1 |            0.86
     15182 | PG0208    | 763           | 2017-08-15 17:40:00 |           222 |          207 |    16101100.00 |           0 |            0.00
```

---

[<- qpt-11](qpt-11-correlated-subplan-fare-outliers.md) | [Оглавление модуля](README.md)

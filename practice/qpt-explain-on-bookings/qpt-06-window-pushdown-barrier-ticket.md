[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-06. Позиция посадки пассажира на фоне общей загрузки его рейсов

**Уровень:** `Medium`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Только SQL (схему менять нельзя)`

Служба наземного обслуживания разбирает обращения пассажиров по билетам `'0005432327186'` и `'0005432327190'` за июль и август 2017 года (`scheduled_departure` от `'2017-07-01 00:00:00+00'` включительно до `'2017-09-01 00:00:00+00'` исключительно). По каждому выданному посадочному талону этих билетов нужно вывести `ticket_no`, `flight_id`, `flight_no`, порядковый номер посадки `boarding_no`, общее число посадочных талонов на рейсе `boarded_on_flight` и относительную позицию пассажира в очереди `boarding_pct` (`ROUND(boarding_no * 100.0 / boarded_on_flight, 1)`), отсортировав строки по `ticket_no` и `flight_id`.

Точечная проверка двух билетов читает десятки тысяч страниц `boarding_passes` и проливает сортировку на диск. Перепишите запрос без изменения схемы и без создания новых индексов так, чтобы он опирался на штатные ключи таблиц `bookings` и возвращал тот же результат за миллисекунды. На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему) и переписанный `SELECT`.

```sql
SELECT
    q.ticket_no,
    q.flight_id,
    q.flight_no,
    q.boarding_no,
    q.boarded_on_flight,
    ROUND(q.boarding_no * 100.0 / q.boarded_on_flight, 1) AS boarding_pct
FROM (
    SELECT
        bp.ticket_no,
        bp.flight_id,
        f.flight_no,
        bp.boarding_no,
        COUNT(*) OVER (PARTITION BY bp.flight_id) AS boarded_on_flight
    FROM bookings.flights f
    JOIN bookings.boarding_passes bp ON bp.flight_id = f.flight_id
    WHERE f.scheduled_departure >= TIMESTAMPTZ '2017-07-01 00:00:00+00'
      AND f.scheduled_departure <  TIMESTAMPTZ '2017-09-01 00:00:00+00'
) q
WHERE q.ticket_no IN ('0005432327186', '0005432327190')
ORDER BY q.ticket_no, q.flight_id;
```

**Ожидаемый результат:**

```text
   ticket_no   | flight_id | flight_no | boarding_no | boarded_on_flight | boarding_pct
---------------+-----------+-----------+-------------+-------------------+--------------
 0005432327186 |     20034 | PG0118    |          49 |                61 |         80.3
 0005432327186 |    136618 | PG0480    |          70 |                82 |         85.4
 0005432327186 |    201754 | PG0119    |          32 |                58 |         55.2
 0005432327186 |    202842 | PG0481    |          39 |                85 |         45.9
 0005432327190 |     20034 | PG0118    |           2 |                61 |          3.3
 0005432327190 |    136812 | PG0480    |          94 |                96 |         97.9
 0005432327190 |    202014 | PG0119    |          37 |                69 |         53.6
 0005432327190 |    202842 | PG0481    |          40 |                85 |         47.1
```

---

[<- qpt-05](qpt-05-materialized-cte-airport-hub.md) | [Оглавление модуля](README.md) | [qpt-07 ->](qpt-07-covering-index-cabin-revenue.md)

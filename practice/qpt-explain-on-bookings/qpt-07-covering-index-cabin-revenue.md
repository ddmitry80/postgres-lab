[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-07. Покрывающий индекс для среза выручки по классам обслуживания

**Уровень:** `Medium`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Не более 1 индекса + SQL`

Коммерческий отдел регулярно пересчитывает срез проданных сегментов `segments_sold` и выручки `cabin_revenue` по номеру рейса `flight_no` и классу обслуживания `fare_conditions` для четырех маршрутов (`'PG0222'`, `'PG0223'`, `'PG0404'`, `'PG0405'`) за летний сезон 2017 года (`scheduled_departure` от `'2017-06-01 00:00:00+00'` включительно до `'2017-09-01 00:00:00+00'` исключительно). Результат сортируется по `flight_no`, затем по `fare_conditions`.

Нужные вылеты в `flights` отбираются по штатному индексу мгновенно, но дальше запрос читает все 70 тысяч страниц `ticket_flights`. Обычный индекс только по ключу соединения решает проблему лишь отчасти, потому что сегменты сотен рейсов за три месяца разбросаны по всей куче таблицы. Подберите один индекс (и при необходимости уточните `SELECT`) так, чтобы при подсчете агрегатов по `ticket_flights` движок вообще не обращался к страницам самой таблицы `ticket_flights`. На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему) и ваше решение.

```sql
SELECT
    f.flight_no,
    tf.fare_conditions,
    COUNT(*) AS segments_sold,
    SUM(tf.amount) AS cabin_revenue
FROM bookings.flights f
JOIN bookings.ticket_flights tf ON tf.flight_id = f.flight_id
WHERE f.flight_no IN ('PG0222', 'PG0223', 'PG0404', 'PG0405')
  AND f.scheduled_departure >= TIMESTAMPTZ '2017-06-01 00:00:00+00'
  AND f.scheduled_departure <  TIMESTAMPTZ '2017-09-01 00:00:00+00'
GROUP BY f.flight_no, tf.fare_conditions
ORDER BY f.flight_no, tf.fare_conditions;
```

**Ожидаемый результат:**

```text
 flight_no | fare_conditions | segments_sold | cabin_revenue
-----------+-----------------+---------------+---------------
 PG0222    | Business        |          2354 |  197029800.00
 PG0222    | Comfort         |          3750 |  177750000.00
 PG0222    | Economy         |         25180 |  705131600.00
 PG0223    | Business        |          2288 |  191505600.00
 PG0223    | Comfort         |          3591 |  170213400.00
 PG0223    | Economy         |         24565 |  687931100.00
 PG0404    | Business        |          1542 |   30840000.00
 PG0404    | Economy         |          7927 |   53515300.00
 PG0405    | Business        |          1517 |   30340000.00
 PG0405    | Economy         |          7522 |   50782000.00
```

---

[<- qpt-06](qpt-06-window-pushdown-barrier-ticket.md) | [Оглавление модуля](README.md) | [qpt-08 ->](qpt-08-temp-spill-narrow-preaggregation.md)

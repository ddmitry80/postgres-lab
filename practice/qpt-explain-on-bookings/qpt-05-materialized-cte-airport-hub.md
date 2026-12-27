[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-05. Баланс вылетающей и прилетающей выручки региональных хабов

**Уровень:** `Medium`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Только SQL (схему менять нельзя)`

Финансовая витрина сравнивает выручку и число проданных полетных сегментов бизнес-класса (`fare_conditions = 'Business'`) на вылет и на прилет по четырем региональным хабам (`'KZN'`, `'SVX'`, `'OVB'`, `'ROV'`) среди завершенных рейсов (`status = 'Arrived'`). В отчете выводятся аэропорт `airport_code` (только если по нему есть сегменты бизнес-класса и на вылет, и на прилет), число сегментов `dep_segments` и `arr_segments`, выручка `dep_revenue` и `arr_revenue`, а также сальдо `net_revenue_diff` (`dep_revenue - arr_revenue`). Строки отсортированы по убыванию `net_revenue_diff`, при равенстве - по возрастанию `airport_code`.

На реплике запрос выполняется больше пятнадцати секунд и сбрасывает на диск сотни мегабайт временных файлов, хотя итоговая сводка состоит всего из четырех строк. Ускорьте запрос без изменения схемы БД, сохранив точный состав столбцов, фильтрацию и порядок строк. На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему) и переписанный `SELECT`.

```sql
WITH seg AS (
    SELECT
        f.departure_airport,
        f.arrival_airport,
        tf.fare_conditions,
        tf.amount
    FROM bookings.flights f
    JOIN bookings.ticket_flights tf ON tf.flight_id = f.flight_id
    WHERE f.status = 'Arrived'
),
outbound AS (
    SELECT
        departure_airport AS airport_code,
        COUNT(*) AS dep_segments,
        SUM(amount) AS dep_revenue
    FROM seg
    WHERE fare_conditions = 'Business'
      AND departure_airport IN ('KZN', 'SVX', 'OVB', 'ROV')
    GROUP BY departure_airport
),
inbound AS (
    SELECT
        arrival_airport AS airport_code,
        COUNT(*) AS arr_segments,
        SUM(amount) AS arr_revenue
    FROM seg
    WHERE fare_conditions = 'Business'
      AND arrival_airport IN ('KZN', 'SVX', 'OVB', 'ROV')
    GROUP BY arrival_airport
)
SELECT
    o.airport_code,
    o.dep_segments,
    i.arr_segments,
    o.dep_revenue,
    i.arr_revenue,
    o.dep_revenue - i.arr_revenue AS net_revenue_diff
FROM outbound o
JOIN inbound i ON i.airport_code = o.airport_code
ORDER BY net_revenue_diff DESC, o.airport_code;
```

**Ожидаемый результат:**

```text
 airport_code | dep_segments | arr_segments |  dep_revenue  |  arr_revenue  | net_revenue_diff
--------------+--------------+--------------+---------------+---------------+------------------
 ROV          |        12591 |        12685 |  273259100.00 |  276606500.00 |      -3347400.00
 KZN          |        20143 |        20408 |  952443100.00 |  957232200.00 |      -4789100.00
 SVX          |        24180 |        24814 |  856951800.00 |  881481500.00 |     -24529700.00
 OVB          |        30919 |        31548 | 1970106500.00 | 2024455400.00 |     -54348900.00
```

---

[<- qpt-04](qpt-04-latest-high-value-bookings-topn.md) | [Оглавление модуля](README.md) | [qpt-06 ->](qpt-06-window-pushdown-barrier-ticket.md)

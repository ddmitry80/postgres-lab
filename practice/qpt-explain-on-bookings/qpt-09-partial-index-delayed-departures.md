[Задачник](../README.md) / [Практикум QPT](README.md)

# qpt-09. Компактный индекс оперативного табло задержанных рейсов с бюджетом на объем

**Уровень:** `Medium+`
**База:** `demo` (`bookings`, `SIZE=big`)
**Режим:** `Не более 1 индекса + SQL`

Диспетчерский сервис каждые 15 секунд опрашивает таблицу `bookings.flights` и со справочником `bookings.airports_data` выводит на оперативное табло десять самых ранних по плановому времени вылета задержанных рейсов (`status = 'Delayed'`), которые еще не отправились (`actual_departure IS NULL`). Активных задержек в расписании обычно считаные десятки, но при каждом опросе база просматривает все 215 тысяч строк `flights`.

Таблица `bookings.flights` живет в OLTP-контуре и постоянно получает обновления статусов и фактического времени вылета, поэтому администраторы БД ввели жесткий бюджет на объем: размер нового индекса не должен превышать `128 КБ` (`131 072` байта; проверить размер внутри транзакции DBeaver можно запросом `SELECT pg_relation_size('имя_индекса');`). Обычный индекс поверх всей таблицы весит несколько мегабайт и не пройдет приемку.

Ускорьте запрос в пределах одного индекса с соблюдением лимита `128 КБ`, сохранив состав столбцов, русское название города вылета `departure_city`, время `scheduled_utc` в `UTC` и порядок сортировки `f.scheduled_departure, f.flight_id`.

На ревью пришлите краткий диагноз по `EXPLAIN (ANALYZE, BUFFERS)` исходного запроса (в каком узле проблема и почему) и ваше решение (`CREATE INDEX` + итоговый `SELECT`).

```sql
SELECT
    f.flight_id,
    f.flight_no,
    f.departure_airport,
    ap.city ->> 'ru' AS departure_city,
    f.arrival_airport,
    f.scheduled_departure AT TIME ZONE 'UTC' AS scheduled_utc
FROM bookings.flights f
JOIN bookings.airports_data ap
    ON ap.airport_code = f.departure_airport
WHERE f.status = 'Delayed'
  AND f.actual_departure IS NULL
ORDER BY f.scheduled_departure, f.flight_id
LIMIT 10;
```

**Ожидаемый результат:**

```text
 flight_id | flight_no | departure_airport |    departure_city    | arrival_airport |    scheduled_utc
-----------+-----------+-------------------+----------------------+-----------------+---------------------
    151097 | PG0290    | VKT               | Воркута              | DME             | 2017-08-15 12:15:00
      7954 | PG0005    | DME               | Москва               | PKV             | 2017-08-15 12:40:00
     84836 | PG0611    | ROV               | Ростов-на-Дону       | KZN             | 2017-08-15 13:10:00
    147255 | PG0686    | OVS               | Советский            | LED             | 2017-08-15 14:00:00
      3442 | PG0212    | DME               | Москва               | ROV             | 2017-08-15 15:20:00
     49572 | PG0158    | SVO               | Москва               | BZK             | 2017-08-15 16:30:00
    194899 | PG0386    | BZK               | Брянск               | DME             | 2017-08-15 16:45:00
    110319 | PG0141    | KXK               | Комсомольск-на-Амуре | SVX             | 2017-08-16 04:00:00
    163465 | PG0595    | BAX               | Барнаул              | ASF             | 2017-08-16 05:35:00
     82629 | PG0130    | KUF               | Самара               | URS             | 2017-08-16 05:40:00
```

---

[<- qpt-08](qpt-08-temp-spill-narrow-preaggregation.md) | [Оглавление модуля](README.md) | [qpt-10 ->](qpt-10-jsonb-contact-lookup-index.md)

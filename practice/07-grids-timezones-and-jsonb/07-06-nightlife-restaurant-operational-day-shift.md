[Задачник](../README.md) / [Модуль 07](README.md)

# 07-06. Выручка ночных заведений по операционным сменам с переходом через полночь

**Уровень:** `Medium`

Финансовая служба ресторанного холдинга собирает сводку выручки круглосуточных баров и гастропабов за пятничную и субботнюю операционные смены `2026-06-05` и `2026-06-06`. Справочник заведений хранится в таблице `hospitality_venues`: идентификатор точки `venue_id`, название `venue_name`, часовой пояс города `tz_name` (например, `'Europe/Moscow'` или `'Asia/Yekaterinburg'`) и час утреннего переключения кассовой смены по местному времени `rollover_hour`.

В ночном общепите основная посадка продолжается после полуночи, поэтому операционные сутки заведения начинаются в `rollover_hour:00:00` местного времени и длятся до `rollover_hour:00:00` следующего утра. Например, при `rollover_hour = 5` чек, закрытый в субботу в `04:59:59` по часам города заведения, относится еще к пятничной операционной смене, тогда как чек, закрытый ровно в `05:00:00` утра субботы, открывает уже субботнюю смену.

Чеки со всех касс поступают в таблицу `venue_checks`: номер чека `check_id`, идентификатор заведения `venue_id`, момент закрытия счета `closed_at`, статус `check_status` (`'PAID'` для оплаченных счетов и `'VOID'` для аннулированных), сумма основного счета `bill_amount` и сумма безналичных чаевых `tips_amount` (если гость расплатился без чаевых, поле может содержать `0.00` или `NULL`).

В выручку и счетчик чеков входят только оплаченные счета со статусом `'PAID'`. Если у заведения в одну из двух смен (`2026-06-05` или `2026-06-06`) совсем не было оплаченных чеков, строка этой смены все равно должна остаться в отчете с нулевыми показателями.

Выведите для каждого заведения и каждой из двух операционных дат (`2026-06-05` и `2026-06-06`):
- `venue_id` - идентификатор заведения;
- `venue_name` - название заведения;
- `shift_date` - дату операционной смены;
- `paid_checks_cnt` - количество оплаченных чеков `'PAID'` в этой смене (или `0`);
- `bill_revenue` - сумму основного счета `bill_amount` по оплаченным чекам смены (или `0.00`);
- `tips_total` - сумму чаевых `tips_amount` по оплаченным чекам смены (или `0.00`).

Отсортируйте результат по возрастанию `venue_id`, а внутри заведения - по возрастанию `shift_date`.

```sql
DROP TABLE IF EXISTS venue_checks, hospitality_venues CASCADE;

CREATE TABLE hospitality_venues (
    venue_id      INT PRIMARY KEY,
    venue_name    VARCHAR(40) NOT NULL,
    tz_name       VARCHAR(40) NOT NULL,
    rollover_hour INT NOT NULL
);

CREATE TABLE venue_checks (
    check_id     INT PRIMARY KEY,
    venue_id     INT NOT NULL REFERENCES hospitality_venues(venue_id),
    closed_at    TIMESTAMPTZ NOT NULL,
    check_status VARCHAR(12) NOT NULL,
    bill_amount  NUMERIC(10,2) NOT NULL,
    tips_amount  NUMERIC(10,2)
);

INSERT INTO hospitality_venues
    (venue_id, venue_name, tz_name, rollover_hour)
VALUES
    (1, 'Bar Patriki',  'Europe/Moscow',      5),
    (2, 'Pub Ural',     'Asia/Yekaterinburg', 6),
    (3, 'Gastro Amber', 'Europe/Kaliningrad', 4);

INSERT INTO venue_checks
    (check_id, venue_id, closed_at, check_status, bill_amount, tips_amount)
VALUES
    (1001, 1, '2026-06-05 01:59:59+00', 'PAID', 3500.00, 300.00),
    (1002, 1, '2026-06-05 20:15:00+00', 'PAID', 4200.00, 450.00),
    (1003, 1, '2026-06-06 01:59:59+00', 'PAID', 4200.00, 450.00),
    (1004, 1, '2026-06-06 02:00:00+00', 'PAID', 1850.00, 150.00),
    (1005, 1, '2026-06-06 22:40:00+00', 'VOID', 9900.00,   0.00),
    (1006, 1, '2026-06-07 01:20:00+00', 'PAID', 6300.00, 600.00),
    (2001, 2, '2026-06-06 00:30:00+00', 'PAID', 3100.00,   NULL),
    (2002, 2, '2026-06-06 01:30:00+00', 'PAID', 2750.00, 250.00),
    (3001, 3, '2026-06-05 21:10:00+00', 'VOID', 5400.00,   0.00),
    (3002, 3, '2026-06-07 02:10:00+00', 'PAID', 1900.00, 200.00);
```

**Ожидаемый результат:**

```text
 venue_id |  venue_name  | shift_date | paid_checks_cnt | bill_revenue | tips_total
----------+--------------+------------+-----------------+--------------+------------
        1 | Bar Patriki  | 2026-06-05 |               2 |      8400.00 |     900.00
        1 | Bar Patriki  | 2026-06-06 |               2 |      8150.00 |     750.00
        2 | Pub Ural     | 2026-06-05 |               1 |      3100.00 |       0.00
        2 | Pub Ural     | 2026-06-06 |               1 |      2750.00 |     250.00
        3 | Gastro Amber | 2026-06-05 |               0 |         0.00 |       0.00
        3 | Gastro Amber | 2026-06-06 |               0 |         0.00 |       0.00
```

---

[<- 07-05](07-05-coworking-subscription-daily-active-headcount.md) | [Оглавление модуля](README.md) | [07-07 ->](07-07-kafka-iot-jsonb-batch-dedup-and-quarantine.md)

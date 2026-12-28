[Задачник](../README.md) / [Модуль 07](README.md)

# 07-09. Рабочие минуты реакции техподдержки с учетом локального графика и праздников

**Уровень:** `Medium+`

Служба качества B2B-облака контролирует соблюдение SLA первой реакции инженеров техподдержки по корпоративным обращениям. Заявки клиентов хранятся в таблице `support_tickets` (`ticket_id`, код регионального центра `center_code`, момент регистрации `opened_at`, момент первого ответа инженера `first_response_at` и норматив реакции в рабочих минутах `sla_limit_min`). Справочник центров `support_centers` связывает каждый `center_code` с его часовым поясом `tz_name` (например, `'Europe/Berlin'` или `'Asia/Vladivostok'`), а таблица `center_holidays` хранит региональные нерабочие праздничные даты `holiday_date` отдельно для каждого центра.

Каждый центр поддержки работает по собственному локальному календарю в часовом поясе `tz_name` с понедельника по пятницу строго с `09:00:00` до `18:00:00`, за вычетом дат этого центра из `center_holidays`. Счетчик SLA начисляет время только внутри рабочих смен закрепленного центра:

- если обращение поступило в пятницу за 20 минут до закрытия смены (`17:40` по местному времени центра), в субботу и воскресенье таймер стоит на паузе, понедельник числится региональным праздником этого центра в `center_holidays`, а инженер ответил во вторник в `09:35` местного времени, итоговое рабочее время реакции составит `20 + 35 = 55` минут;
- если заявка открыта до `09:00` или ответ дан после `18:00`, часы вне окна смены в расчет SLA не идут;
- если обращение открыто и получило первый ответ целиком вне рабочих смен (например, дежурный инженер ответил в субботу днем или ночью между `18:00` и `09:00`), заявка обязательно остается в отчете с результатом `0` рабочих минут.

Все отметки времени в потоке выровнены до целых минут (`:00` секунд). По каждому обращению из `support_tickets` выведите:

- `ticket_id` - идентификатор обращения;
- `center_code` - код регионального центра поддержки;
- `business_minutes` - целое число рабочих минут (`INT`) между `opened_at` и `first_response_at` по графику этого центра;
- `sla_limit_min` - плановый лимит реакции в рабочих минутах;
- `sla_breached` - признак нарушения SLA (`BOOLEAN`): `true` при строгом превышении `business_minutes > sla_limit_min`, иначе `false`.

Отсортируйте результат по возрастанию `ticket_id`.

```sql
DROP TABLE IF EXISTS support_tickets CASCADE;
DROP TABLE IF EXISTS center_holidays CASCADE;
DROP TABLE IF EXISTS support_centers CASCADE;

CREATE TABLE support_centers (
    center_code VARCHAR(12) PRIMARY KEY,
    tz_name     VARCHAR(40) NOT NULL
);

CREATE TABLE center_holidays (
    center_code  VARCHAR(12) NOT NULL REFERENCES support_centers (center_code),
    holiday_date DATE NOT NULL,
    PRIMARY KEY (center_code, holiday_date)
);

CREATE TABLE support_tickets (
    ticket_id         INT PRIMARY KEY,
    center_code       VARCHAR(12) NOT NULL
                      REFERENCES support_centers (center_code),
    opened_at         TIMESTAMPTZ NOT NULL,
    first_response_at TIMESTAMPTZ NOT NULL,
    sla_limit_min     INT NOT NULL CHECK (sla_limit_min > 0),
    CHECK (first_response_at >= opened_at)
);

INSERT INTO support_centers (center_code, tz_name) VALUES
    ('BER', 'Europe/Berlin'),
    ('MSK', 'Europe/Moscow'),
    ('VVO', 'Asia/Vladivostok');

INSERT INTO center_holidays (center_code, holiday_date) VALUES
    ('BER', '2026-04-06'),
    ('MSK', '2026-05-01'),
    ('VVO', '2026-04-08');

INSERT INTO support_tickets
    (ticket_id, center_code, opened_at, first_response_at, sla_limit_min)
VALUES
    (101, 'BER', '2026-04-03 15:40:00+00', '2026-04-07 07:35:00+00',  60),
    (102, 'MSK', '2026-04-06 05:30:00+00', '2026-04-06 08:00:00+00', 120),
    (103, 'VVO', '2026-04-07 06:30:00+00', '2026-04-08 23:45:00+00',  90),
    (104, 'MSK', '2026-04-04 09:10:00+00', '2026-04-04 10:25:00+00',  30),
    (105, 'BER', '2026-04-08 17:15:00+00', '2026-04-09 05:50:00+00',  45),
    (106, 'MSK', '2026-04-07 13:30:00+00', '2026-04-09 16:40:00+00', 900);
```

**Ожидаемый результат:**

```text
 ticket_id | center_code | business_minutes | sla_limit_min | sla_breached
-----------+-------------+------------------+---------------+--------------
       101 | BER         |               55 |            60 | f
       102 | MSK         |              120 |           120 | f
       103 | VVO         |              135 |            90 | t
       104 | MSK         |                0 |            30 | f
       105 | BER         |                0 |            45 | f
       106 | MSK         |             1170 |           900 | t
```

---

[<- 07-08](07-08-warehouse-stock-balance-locf-on-grid.md) | [Оглавление модуля](README.md) | [07-10 ->](07-10-marketplace-order-jsonb-patch-reconstruction.md)

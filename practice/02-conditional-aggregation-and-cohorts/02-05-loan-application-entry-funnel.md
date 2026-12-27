[Задачник](../README.md) / [Модуль 02](README.md)

# 02-05. Воронка оформления кредитной заявки по уникальным клиентам

**Уровень:** `Medium`

Продуктовая аналитика банка собирает клиентские события кредитной анкеты в таблицу `loan_funnel_events`. Поле `step_name` отражает четыре этапа воронки: просмотр экрана анкеты (`'view_form'`), заполнение паспортного блока (`'fill_passport'`), одобрение скорингом (`'scoring_ok'`) и подписание договора (`'contract_signed'`).

В сыром потоке есть две особенности: один и тот же пользователь `user_id` может отправлять повторные события одного шага при обновлении страницы, а часть клиентов попадает по прямой партнерской ссылке сразу на `'fill_passport'`, минуя `'view_form'`.

По каждому каналу привлечения `channel` постройте строгую когорту входа: на всех этапах воронки учитывайте только тех уникальных пользователей, у которых в этом же канале зафиксировано событие `'view_form'`. Наличие `'view_form'` у того же пользователя в другом канале не дает права включать его в когорту текущего канала. После отбора когорты входа каждый этап считается независимо (наличие всех промежуточных шагов у пользователя не требуется).

В отчете должны присутствовать все каналы из таблицы: выведите `channel`, число уникальных пользователей когорты входа на шагах `viewed_users`, `filled_users`, `scored_users`, `signed_users` и сквозную конверсию из просмотра анкеты в подписание договора `view_to_sign_pct` в процентах (округлить до 1 знака после запятой; если `viewed_users = 0`, вывести `NULL`). Отсортируйте результат по убыванию `viewed_users`, а при равенстве - по возрастанию `channel`.

```sql
DROP TABLE IF EXISTS loan_funnel_events CASCADE;

CREATE TABLE loan_funnel_events (
    event_id  INT PRIMARY KEY,
    user_id   INT NOT NULL,
    channel   VARCHAR(24) NOT NULL,
    step_name VARCHAR(24) NOT NULL
);

INSERT INTO loan_funnel_events (
    event_id, user_id, channel, step_name
) VALUES
    (1,  101, 'mobile_app',  'view_form'),
    (2,  101, 'mobile_app',  'view_form'),
    (3,  101, 'mobile_app',  'fill_passport'),
    (4,  101, 'mobile_app',  'scoring_ok'),
    (5,  101, 'mobile_app',  'contract_signed'),
    (6,  102, 'mobile_app',  'view_form'),
    (7,  102, 'mobile_app',  'fill_passport'),
    (8,  103, 'mobile_app',  'view_form'),
    (9,  201, 'partner_web', 'view_form'),
    (10, 201, 'partner_web', 'fill_passport'),
    (11, 201, 'partner_web', 'scoring_ok'),
    (12, 201, 'partner_web', 'contract_signed'),
    (13, 202, 'partner_web', 'view_form'),
    (14, 103, 'partner_web', 'fill_passport'),
    (15, 301, 'organic',     'view_form'),
    (16, 301, 'organic',     'fill_passport'),
    (17, 302, 'organic',     'fill_passport'),
    (18, 302, 'organic',     'scoring_ok'),
    (19, 303, 'branch_qr',   'fill_passport');
```

**Ожидаемый результат:**

```text
   channel   | viewed_users | filled_users | scored_users | signed_users | view_to_sign_pct
-------------+--------------+--------------+--------------+--------------+------------------
 mobile_app  |            3 |            2 |            1 |            1 |             33.3
 partner_web |            2 |            1 |            1 |            1 |             50.0
 organic     |            1 |            1 |            0 |            0 |              0.0
 branch_qr   |            0 |            0 |            0 |            0 |             NULL
```

---

[<- 02-04](02-04-s3-problematic-tenants.md) | [Оглавление модуля](README.md) | [02-06 ->](02-06-app-cohort-retention.md)

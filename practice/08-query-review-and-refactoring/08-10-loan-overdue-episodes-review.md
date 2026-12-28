[Задачник](../README.md) / [Модуль 08](README.md)

# 08-10. Ревью витрины непрерывных эпизодов просрочки по кредитам

**Уровень:** `Medium+`

Риск-аналитика банка строит сводку непрерывных серий просрочки по ежедневному журналу состояния кредитов `loan_daily_status`. В таблице хранятся идентификатор договора `loan_id`, дата среза `snap_date` и статус `status` (`'CURRENT'` - график соблюдается, `'OVERDUE'` - договор на просрочке). Снимки пишутся каждый календарный день без пропусков дат на всем периоде жизни кредита.

Отдельным эпизодом просрочки считается непрерывная цепочка соседних календарных дней со статусом `'OVERDUE'`. Если заемщик погасил задержанный платеж и вернулся в `'CURRENT'`, а спустя несколько дней или недель снова допустил просрочку, открывается новый независимый эпизод.

Соберите отчет только по тем договорам, у которых за историю наблюдений был хотя бы один день в статусе `'OVERDUE'`:
- `episodes_cnt` - количество отдельных непрерывных эпизодов просрочки;
- `total_overdue_days` - суммарное число дней в `'OVERDUE'` по всем эпизодам договора;
- `max_episode_days` - длительность самого долгого непрерывного эпизода просрочки в днях.

Выведите `loan_id`, `episodes_cnt`, `total_overdue_days`, `max_episode_days`. Отсортируйте результат по убыванию `max_episode_days`, а при равенстве - по возрастанию `loan_id`.

Стажер подготовил запрос ниже, но его логика искажает витрину и содержит узкие места для больших таблиц. На ревью пришлите короткое объяснение своими словами всех ошибок в запросе стажера и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS loan_daily_status CASCADE;

CREATE TABLE loan_daily_status (
    loan_id   INT,
    snap_date DATE,
    status    VARCHAR(12) NOT NULL,
    PRIMARY KEY (loan_id, snap_date)
);

INSERT INTO loan_daily_status (loan_id, snap_date, status) VALUES
    (501, '2026-02-01', 'CURRENT'),
    (501, '2026-02-02', 'OVERDUE'),
    (501, '2026-02-03', 'OVERDUE'),
    (501, '2026-02-04', 'OVERDUE'),
    (501, '2026-02-05', 'CURRENT'),
    (501, '2026-02-06', 'CURRENT'),
    (501, '2026-02-07', 'CURRENT'),
    (501, '2026-02-08', 'OVERDUE'),
    (501, '2026-02-09', 'OVERDUE'),
    (501, '2026-02-10', 'CURRENT'),
    (502, '2026-02-01', 'OVERDUE'),
    (502, '2026-02-02', 'OVERDUE'),
    (502, '2026-02-03', 'OVERDUE'),
    (502, '2026-02-04', 'OVERDUE'),
    (502, '2026-02-05', 'CURRENT'),
    (503, '2026-02-01', 'OVERDUE'),
    (503, '2026-02-02', 'CURRENT'),
    (503, '2026-02-03', 'OVERDUE'),
    (503, '2026-02-04', 'OVERDUE'),
    (503, '2026-02-05', 'CURRENT'),
    (503, '2026-02-06', 'OVERDUE'),
    (504, '2026-02-01', 'CURRENT'),
    (504, '2026-02-02', 'CURRENT');
```

**Запрос стажера:**

```sql
SELECT DISTINCT
    d.loan_id,
    SUM(
        CASE
            WHEN (d.snap_date - 1) NOT IN (
                SELECT s.snap_date
                FROM loan_daily_status AS s
                WHERE s.loan_id = d.loan_id
                  AND s.status = 'OVERDUE'
            ) THEN 1
            ELSE 0
        END
    ) AS episodes_cnt,
    COUNT(*) AS total_overdue_days,
    MAX(d.snap_date) - MIN(d.snap_date) + 1 AS max_episode_days
FROM loan_daily_status AS d
WHERE d.status = 'OVERDUE'
GROUP BY d.loan_id
ORDER BY max_episode_days DESC, d.loan_id ASC;
```

**Ожидаемый результат:**

```text
 loan_id | episodes_cnt | total_overdue_days | max_episode_days
---------+--------------+--------------------+------------------
     502 |            1 |                  4 |                4
     501 |            2 |                  5 |                3
     503 |            3 |                  4 |                2
```

---

[<- 08-09](08-09-merchant-daily-payouts-share-review.md) | [Оглавление модуля](README.md) | [08-11 ->](08-11-bnpl-antifraud-pit-features-review.md)

[Задачник](../README.md) / [Модуль 04](README.md)

# 04-05. Скоростной лимит антифрода: оборот карты за скользящие 24 часа до попытки перевода

**Уровень:** `Medium`

Платежный шлюз логирует все попытки переводов с банковских карт в таблицу `card_transfer_attempts`: идентификатор операции `attempt_id`, хэш карты `card_hash`, время запроса `attempted_at`, сумму `amount_rub` и итоговый статус `status` (`'APPROVED'` или `'DECLINED'`). В одну и ту же отметку времени по одной карте не бывает двух попыток.

Антифрод-правило проверяет каждую попытку перевода независимо от ее собственного статуса `status`. Для операции рассчитывается показатель `prior_24h_approved_rub` - сумма ранее прошедших переводов по этой же карте со статусом `'APPROVED'` на полуинтервале от `attempted_at - 24 часа` включительно до момента самой проверяемой попытки, не включая ее саму. Если одобренных переводов на этом отрезке не было, `prior_24h_approved_rub` равен `0.00`.

Найдите все попытки перевода (как одобренные, так и отклоненные), для которых `prior_24h_approved_rub + amount_rub > 100000.00`.

Выведите столбцы `attempt_id`, `card_hash`, `attempted_at`, `status`, `amount_rub`, `prior_24h_approved_rub`. Отсортируйте результат по возрастанию `card_hash`, затем по возрастанию `attempted_at`.

```sql
DROP TABLE IF EXISTS card_transfer_attempts CASCADE;

CREATE TABLE card_transfer_attempts (
    attempt_id   INT PRIMARY KEY,
    card_hash    VARCHAR(24) NOT NULL,
    attempted_at TIMESTAMP NOT NULL,
    amount_rub   NUMERIC(12, 2) NOT NULL,
    status       VARCHAR(16) NOT NULL,
    UNIQUE (card_hash, attempted_at)
);

INSERT INTO card_transfer_attempts
    (attempt_id, card_hash, attempted_at, amount_rub, status)
VALUES
    (1, 'CRD-101', '2026-04-10 08:55:00', 45000.00,  'APPROVED'),
    (2, 'CRD-101', '2026-04-10 09:00:00', 40000.00,  'APPROVED'),
    (3, 'CRD-101', '2026-04-10 18:30:00', 30000.00,  'APPROVED'),
    (4, 'CRD-101', '2026-04-11 09:00:00', 35000.00,  'APPROVED'),
    (5, 'CRD-204', '2026-04-10 12:00:00', 55000.00,  'APPROVED'),
    (6, 'CRD-204', '2026-04-10 12:15:00', 60000.00,  'DECLINED'),
    (7, 'CRD-204', '2026-04-10 14:00:00', 40000.00,  'APPROVED'),
    (8, 'CRD-309', '2026-04-11 10:00:00', 120000.00, 'DECLINED'),
    (9, 'CRD-309', '2026-04-11 11:00:00', 100000.00, 'APPROVED');
```

**Ожидаемый результат:**

```text
 attempt_id | card_hash |    attempted_at     |  status  | amount_rub | prior_24h_approved_rub
------------+-----------+---------------------+----------+------------+------------------------
          3 | CRD-101   | 2026-04-10 18:30:00 | APPROVED |   30000.00 |               85000.00
          4 | CRD-101   | 2026-04-11 09:00:00 | APPROVED |   35000.00 |               70000.00
          6 | CRD-204   | 2026-04-10 12:15:00 | DECLINED |   60000.00 |               55000.00
          8 | CRD-309   | 2026-04-11 10:00:00 | DECLINED |  120000.00 |                   0.00
```

---

[<- 04-04](04-04-cold-chamber-door-intervals.md) | [Оглавление модуля](README.md) | [04-06 ->](04-06-solar-inverter-baseline-drop.md)

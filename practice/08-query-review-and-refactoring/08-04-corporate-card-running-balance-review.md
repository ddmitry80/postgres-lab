[Задачник](../README.md) / [Модуль 08](README.md)

# 08-04. Ревью пооперационного баланса корпоративных карт

**Уровень:** `Medium-`

Казначейство строит выписку по корпоративным картам из журнала проводок `card_ledger`. Пополнения записываются в `amount_rub` со знаком плюс, а оплаты и банковские комиссии - со знаком минус. При оплате зарубежных сервисов банк проводит саму покупку и комиссию за конвертацию в одну и ту же секунду `posted_at` под последовательными номерами `entry_id` (хронология операций внутри одной секунды задается возрастанием `entry_id`).

Для каждой проводки выведите `card_id`, `entry_id`, `posted_at`, `amount_rub` и `balance_after` - точный остаток по этой карте сразу после проведения текущей строки. Отсортируйте результат по возрастанию `card_id`, `posted_at`, `entry_id`.

Стажер подготовил запрос ниже, но его выдача расходится с бизнес-требованиями. На ревью пришлите короткое объяснение своими словами, в чем именно ошибся стажер, и исправленный `SELECT`.

```sql
DROP TABLE IF EXISTS card_ledger CASCADE;

CREATE TABLE card_ledger (
    entry_id   INT PRIMARY KEY,
    card_id    INT NOT NULL,
    posted_at  TIMESTAMP NOT NULL,
    op_note    VARCHAR(30) NOT NULL,
    amount_rub NUMERIC(12,2) NOT NULL
);

INSERT INTO card_ledger (entry_id, card_id, posted_at, op_note, amount_rub) VALUES
    (1, 101, '2026-03-10 09:00:00', 'topup',        50000.00),
    (2, 202, '2026-03-10 10:00:00', 'topup',        20000.00),
    (3, 101, '2026-03-10 14:20:05', 'cloud_saas',  -12000.00),
    (4, 101, '2026-03-10 14:20:05', 'fx_fee',        -360.00),
    (5, 202, '2026-03-10 18:45:10', 'git_hosting',  -4500.00),
    (6, 202, '2026-03-10 18:45:10', 'fx_fee',        -135.00),
    (7, 101, '2026-03-11 11:15:00', 'taxi',          -840.00);
```

**Запрос стажера:**

```sql
SELECT
    card_id,
    entry_id,
    posted_at,
    amount_rub,
    SUM(amount_rub) OVER (
        PARTITION BY card_id
        ORDER BY posted_at
    ) AS balance_after
FROM card_ledger
ORDER BY card_id, posted_at, entry_id;
```

**Ожидаемый результат:**

```text
 card_id | entry_id |      posted_at      | amount_rub | balance_after
---------+----------+---------------------+------------+---------------
     101 |        1 | 2026-03-10 09:00:00 |   50000.00 |      50000.00
     101 |        3 | 2026-03-10 14:20:05 |  -12000.00 |      38000.00
     101 |        4 | 2026-03-10 14:20:05 |    -360.00 |      37640.00
     101 |        7 | 2026-03-11 11:15:00 |    -840.00 |      36800.00
     202 |        2 | 2026-03-10 10:00:00 |   20000.00 |      20000.00
     202 |        5 | 2026-03-10 18:45:10 |   -4500.00 |      15500.00
     202 |        6 | 2026-03-10 18:45:10 |    -135.00 |      15365.00
```

---

[<- 08-03](08-03-b2b-invoices-shipments-payments-review.md) | [Оглавление модуля](README.md) | [08-05 ->](08-05-orders-customer-segment-scd2-review.md) | [По слоям: 01-05 ->](../01-joins-grain-and-nulls/01-05-invoice-items-and-tranches.md)

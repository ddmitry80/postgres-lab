[Задачник](../README.md) / [Модуль 02](README.md)

# 02-10. Квартальная матрица миграции тарифов и чистого изменения MRR

**Уровень:** `Medium+`

В таблице `billing_snapshots` хранятся два снимка активных корпоративных подписок B2B-платформы: на начало квартала (`snap_point = 'q_start'`) и на конец квартала (`snap_point = 'q_end'`). У каждой активной подписки указаны уровень тарифа `tier_level` (`1`, `2` или `3`) и ежемесячный регулярный доход `mrr`.

Финансовому директору нужен отчет по когорте клиентов, присутствовавших на старте квартала (`'q_start'`). Новые аккаунты, которые появились только в снимке `'q_end'`, в этот когортный срез не включаются. Сгруппируйте стартовую базу по начальному уровню тарифа `start_tier` и рассчитайте:

- `start_accounts` - число аккаунтов на этом тарифе в начале квартала;
- `upgraded_cnt` - сколько из них к концу квартала перешли на более высокий `tier_level`;
- `kept_tier_cnt` - сколько остались на прежнем `tier_level` (даже если их `mrr` изменился за счет числа лицензий);
- `downgraded_cnt` - сколько перешли на более низкий `tier_level`;
- `churned_cnt` - сколько ушли в отток (отсутствуют в снимке `'q_end'`);
- `net_mrr_delta` - чистое изменение регулярной выручки этой группы за квартал: суммарный `mrr` этих аккаунтов в `'q_end'` (считая ушедших клиентов за `0`) минус их суммарный `mrr` в `'q_start'`.

Выведите столбцы `start_tier`, `start_accounts`, `upgraded_cnt`, `kept_tier_cnt`, `downgraded_cnt`, `churned_cnt`, `net_mrr_delta`. Отсортируйте результат по возрастанию `start_tier`.

```sql
DROP TABLE IF EXISTS billing_snapshots CASCADE;

CREATE TABLE billing_snapshots (
    account_id INT NOT NULL,
    snap_point VARCHAR(12) NOT NULL,
    tier_level INT NOT NULL,
    mrr        INT NOT NULL,
    PRIMARY KEY (account_id, snap_point)
);

INSERT INTO billing_snapshots (
    account_id, snap_point, tier_level, mrr
) VALUES
    (101, 'q_start', 1, 100),
    (101, 'q_end',   2, 250),
    (102, 'q_start', 1, 100),
    (102, 'q_end',   1, 100),
    (103, 'q_start', 1, 100),
    (201, 'q_start', 2, 250),
    (201, 'q_end',   3, 700),
    (202, 'q_start', 2, 250),
    (202, 'q_end',   2, 300),
    (203, 'q_start', 2, 250),
    (203, 'q_end',   1, 100),
    (204, 'q_start', 2, 250),
    (301, 'q_start', 3, 700),
    (301, 'q_end',   2, 300),
    (302, 'q_start', 3, 700),
    (401, 'q_end',   1, 100),
    (402, 'q_end',   3, 700);
```

**Ожидаемый результат:**

```text
 start_tier | start_accounts | upgraded_cnt | kept_tier_cnt | downgraded_cnt | churned_cnt | net_mrr_delta
------------+----------------+--------------+---------------+----------------+-------------+---------------
          1 |              3 |            1 |             1 |              0 |           1 |            50
          2 |              4 |            1 |             1 |              1 |           1 |           100
          3 |              2 |            0 |             0 |              1 |           1 |         -1100
```

---

[<- 02-09](02-09-darkstore-sla-and-compensations.md) | [Оглавление модуля](README.md) | [02-11 ->](02-11-basket-category-cooccurrence.md)

[Задачник](../README.md) / [Модуль 05](README.md)

# 05-03. Эпизоды отставания слотов логической репликации PostgreSQL

**Уровень:** `Medium-`

Дежурные инженеры БД разбирают историю задержек CDC-потоков по журналу мониторинга `replication_slot_samples`. Коллектор периодически опрашивает кластер - из-за колебаний нагрузки шаг между опросами плавает - и сохраняет номер записи `sample_id`, имя слота репликации `slot_name`, время замера `sampled_at` (уникальное в пределах слота), объем удерживаемого слотом журнального лога в мегабайтах `retained_wal_mb` и предупредительный порог `warn_limit_mb`.

Замер считается аварийным при строгом превышении порога: `retained_wal_mb > warn_limit_mb`. Значение ровно на границе `retained_wal_mb = warn_limit_mb` относится к штатному режиму.

Подряд идущие по времени `sampled_at` аварийные замеры одного слота образуют единый эпизод отставания. Как только между превышениями появляется хотя бы один штатный замер (`retained_wal_mb <= warn_limit_mb`), текущий эпизод завершается, и следующее превышение открывает уже новый эпизод.

По каждому эпизоду отставания рассчитайте четыре поля:
- `episode_start` - время первого аварийного замера эпизода;
- `episode_end` - время последнего аварийного замера серии (для одиночного всплеска совпадает с `episode_start`);
- `breach_samples_cnt` - количество аварийных замеров в эпизоде;
- `peak_wal_mb` - пиковый объем удерживаемого лога `retained_wal_mb`, достигнутый за время этого эпизода.

Выведите `slot_name`, `episode_start`, `episode_end`, `breach_samples_cnt`, `peak_wal_mb`. Отсортируйте строки по возрастанию `slot_name`, затем по возрастанию `episode_start`.

```sql
DROP TABLE IF EXISTS replication_slot_samples CASCADE;

CREATE TABLE replication_slot_samples (
    sample_id       INT PRIMARY KEY,
    slot_name       VARCHAR(32) NOT NULL,
    sampled_at      TIMESTAMP NOT NULL,
    retained_wal_mb INT NOT NULL,
    warn_limit_mb   INT NOT NULL,
    UNIQUE (slot_name, sampled_at)
);

INSERT INTO replication_slot_samples
    (sample_id, slot_name, sampled_at, retained_wal_mb, warn_limit_mb)
VALUES
    (1,  'cdc_orders',   '2026-03-20 14:00:00',  180,  500),
    (2,  'cdc_orders',   '2026-03-20 14:02:00',  540,  500),
    (3,  'cdc_orders',   '2026-03-20 14:05:00',  790,  500),
    (4,  'cdc_orders',   '2026-03-20 14:08:00',  500,  500),
    (5,  'cdc_orders',   '2026-03-20 14:12:00',  610,  500),
    (6,  'cdc_orders',   '2026-03-20 14:19:00',  950,  500),
    (7,  'cdc_orders',   '2026-03-20 14:28:00',  820,  500),
    (8,  'cdc_orders',   '2026-03-20 14:31:00',  210,  500),
    (9,  'cdc_payments', '2026-03-20 14:00:00',  400, 1000),
    (10, 'cdc_payments', '2026-03-20 14:04:00', 1250, 1000),
    (11, 'cdc_payments', '2026-03-20 14:09:00',  320, 1000),
    (12, 'cdc_payments', '2026-03-20 14:15:00', 1100, 1000),
    (13, 'cdc_payments', '2026-03-20 14:20:00', 1480, 1000),
    (14, 'cdc_users',    '2026-03-20 14:00:00',  300,  300);
```

**Ожидаемый результат:**

```text
  slot_name   |    episode_start    |     episode_end     | breach_samples_cnt | peak_wal_mb
--------------+---------------------+---------------------+--------------------+-------------
 cdc_orders   | 2026-03-20 14:02:00 | 2026-03-20 14:05:00 |                  2 |         790
 cdc_orders   | 2026-03-20 14:12:00 | 2026-03-20 14:28:00 |                  3 |         950
 cdc_payments | 2026-03-20 14:04:00 | 2026-03-20 14:04:00 |                  1 |        1250
 cdc_payments | 2026-03-20 14:15:00 | 2026-03-20 14:20:00 |                  2 |        1480
```

---

[<- 05-02](05-02-courier-daily-delivery-streaks.md) | [Оглавление модуля](README.md) | [05-04 ->](05-04-billing-sequence-number-gaps.md)

[Задачник](../README.md) / [Модуль 04](README.md)

# 04-10. Момент максимальной просадки свободного пула GPU от исторического пика каждого кластера

**Уровень:** `Medium+`

Планировщик вычислительной платформы периодически записывает в таблицу `gpu_pool_snapshots` код кластера `cluster_code`, отметку времени `snap_ts` и текущее число свободных ускорителей `free_gpus` (`free_gpus >= 0`). Со временем в кластеры могут добавляться новые стойки, поэтому инфраструктурная команда оценивает просадку свободного пула каждого снимка строго относительно максимума, который уже достигался у этого кластера к моменту `snap_ts`.

Для каждого снимка кластера определите:
- `running_peak_free` - наибольшее значение `free_gpus` среди всех снимков этого кластера от начала его истории по текущий `snap_ts` включительно;
- `step_delta_gpus` - разность между текущим `free_gpus` и `free_gpus` непосредственно предшествующего по времени снимка этого же кластера (для самого первого снимка кластера - `NULL`);
- `drawdown_pct` - относительную глубину просадки от накопленного пика в процентах: `ROUND((running_peak_free - free_gpus) * 100.0 / NULLIF(running_peak_free, 0), 1)`.

По каждому кластеру, у которого хотя бы на одном снимке свободный пул опускался ниже уже достигнутого пика (`running_peak_free > free_gpus`), выберите один снимок с наибольшей долей просадки до округления `(running_peak_free - free_gpus)::NUMERIC / running_peak_free` (при точной ничьей возьмите более ранний по `snap_ts`). Кластеры, где число свободных карт на всей истории только росло или оставалось прежним, в выдачу не попадают.

Выведите столбцы `cluster_code`, `worst_snap_ts` (время выбранного снимка `snap_ts`), `running_peak_free`, `free_gpus`, `step_delta_gpus`, `drawdown_pct`. Отсортируйте результат по возрастанию `cluster_code`.

```sql
DROP TABLE IF EXISTS gpu_pool_snapshots CASCADE;

CREATE TABLE gpu_pool_snapshots (
    cluster_code VARCHAR(20) NOT NULL,
    snap_ts      TIMESTAMP NOT NULL,
    free_gpus    INT NOT NULL,
    PRIMARY KEY (cluster_code, snap_ts)
);

INSERT INTO gpu_pool_snapshots (cluster_code, snap_ts, free_gpus) VALUES
    ('batch-dev',  '2026-04-15 08:00:00', 16),
    ('batch-dev',  '2026-04-15 09:00:00', 16),
    ('batch-dev',  '2026-04-15 10:00:00', 24),
    ('batch-dev',  '2026-04-15 11:00:00', 32),
    ('infer-west', '2026-04-15 08:00:00',  0),
    ('infer-west', '2026-04-15 09:00:00', 30),
    ('infer-west', '2026-04-15 10:00:00', 15),
    ('infer-west', '2026-04-15 11:00:00', 50),
    ('infer-west', '2026-04-15 12:00:00', 25),
    ('train-eu',   '2026-04-15 08:00:00', 40),
    ('train-eu',   '2026-04-15 09:00:00', 28),
    ('train-eu',   '2026-04-15 10:00:00', 12),
    ('train-eu',   '2026-04-15 11:00:00', 80),
    ('train-eu',   '2026-04-15 12:00:00', 32);
```

**Ожидаемый результат:**

```text
 cluster_code |    worst_snap_ts    | running_peak_free | free_gpus | step_delta_gpus | drawdown_pct
--------------+---------------------+-------------------+-----------+-----------------+--------------
 infer-west   | 2026-04-15 10:00:00 |                30 |        15 |             -15 |         50.0
 train-eu     | 2026-04-15 10:00:00 |                40 |        12 |             -16 |         70.0
```

---

[<- 04-09](04-09-fx-settlement-forward-fill.md) | [Оглавление модуля](README.md) | [04-11 ->](04-11-conveyor-dual-window-overload.md)

[Задачник](../README.md) / [Модуль 04](README.md)

# 04-09. Переоценка клиринговых выплат по последнему опубликованному курсу в нерабочие банковские дни

**Уровень:** `Medium+`

Платежный шлюз перечисляет выручку зарубежным мерчантам каждый календарный день и фиксирует дневные итоги в таблице `fx_clearing_days`: код валюты `currency`, дату клиринга `clearing_date`, официальный курс к рублю `published_rate` и сумму выплат в валюте `payout_amount`. Официальный курс публикуется только в банковские рабочие дни. В выходные и праздники (иногда два-три дня подряд), а также в первые дни после подключения новой валюты до выхода первой котировки в поле `published_rate` стоит `NULL`.

Для бухгалтерской переоценки каждой строке журнала нужно сопоставить рабочий курс `effective_rate`: если в дату `clearing_date` курс опубликован, берется `published_rate`, иначе подставляется самый свежий ранее опубликованный курс этой же валюты. Если с начала истории валюты по текущую дату включительно ни одной публикации курса еще не было, `effective_rate` остается `NULL`.

По найденному `effective_rate` рассчитайте еще два показателя:
- `rate_step_diff` - изменение `effective_rate` относительно `effective_rate` предыдущей по дате строки этой же валюты (`effective_rate - prev_effective_rate`; для первой записи валюты и для строк, где предыдущий `effective_rate` был `NULL`, выведите `NULL`);
- `payout_base_rub` - рублевый эквивалент выплаты `ROUND(payout_amount * effective_rate, 2)` (или `NULL`, если `effective_rate` неизвестен).

Выведите столбцы `currency`, `clearing_date`, `published_rate`, `effective_rate`, `rate_step_diff`, `payout_base_rub`. Отсортируйте результат по возрастанию `currency`, затем по возрастанию `clearing_date`.

```sql
DROP TABLE IF EXISTS fx_clearing_days CASCADE;

CREATE TABLE fx_clearing_days (
    currency       VARCHAR(8) NOT NULL,
    clearing_date  DATE NOT NULL,
    published_rate NUMERIC(10,4),
    payout_amount  NUMERIC(12,2) NOT NULL,
    PRIMARY KEY (currency, clearing_date)
);

INSERT INTO fx_clearing_days
    (currency, clearing_date, published_rate, payout_amount)
VALUES
    ('AED', '2026-05-01', NULL,    2000.00),
    ('AED', '2026-05-02', NULL,    1000.00),
    ('AED', '2026-05-03', 24.4000, 3000.00),
    ('AED', '2026-05-04', 24.1000, 1500.00),
    ('AED', '2026-05-05', NULL,     900.00),
    ('AED', '2026-05-06', 24.6500, 1200.00),
    ('EUR', '2026-04-30', 98.5000, 1200.00),
    ('EUR', '2026-05-01', NULL,     800.00),
    ('EUR', '2026-05-02', NULL,     650.00),
    ('EUR', '2026-05-03', NULL,     400.00),
    ('EUR', '2026-05-04', 97.2000, 1500.00),
    ('EUR', '2026-05-05', NULL,     500.00);
```

**Ожидаемый результат:**

```text
 currency | clearing_date | published_rate | effective_rate | rate_step_diff | payout_base_rub
----------+---------------+----------------+----------------+----------------+-----------------
 AED      | 2026-05-01    |           NULL |           NULL |           NULL |            NULL
 AED      | 2026-05-02    |           NULL |           NULL |           NULL |            NULL
 AED      | 2026-05-03    |        24.4000 |        24.4000 |           NULL |        73200.00
 AED      | 2026-05-04    |        24.1000 |        24.1000 |        -0.3000 |        36150.00
 AED      | 2026-05-05    |           NULL |        24.1000 |         0.0000 |        21690.00
 AED      | 2026-05-06    |        24.6500 |        24.6500 |         0.5500 |        29580.00
 EUR      | 2026-04-30    |        98.5000 |        98.5000 |           NULL |       118200.00
 EUR      | 2026-05-01    |           NULL |        98.5000 |         0.0000 |        78800.00
 EUR      | 2026-05-02    |           NULL |        98.5000 |         0.0000 |        64025.00
 EUR      | 2026-05-03    |           NULL |        98.5000 |         0.0000 |        39400.00
 EUR      | 2026-05-04    |        97.2000 |        97.2000 |        -1.3000 |       145800.00
 EUR      | 2026-05-05    |           NULL |        97.2000 |         0.0000 |        48600.00
```

---

[<- 04-08](04-08-feature-flag-config-epochs.md) | [Оглавление модуля](README.md) | [04-10 ->](04-10-gpu-cluster-capacity-drawdown.md)

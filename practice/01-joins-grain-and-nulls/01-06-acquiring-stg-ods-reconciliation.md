[Задачник](../README.md) / [Модуль 01](README.md)

# 01-06. Двусторонняя сверка эквайринга между stg и ods

**Уровень:** `Medium`

Ночной пайплайн забирает банковские транзакции эквайринга в сырую таблицу `stg_acquiring`, а затем раскладывает очищенные записи в `ods_acquiring`. Из-за повторных отправок сообщений брокером один и тот же `rrn_code` в `stg_acquiring` может встретиться несколько раз с одинаковой суммой `amount` (поле `terminal_id` справочное и в классификации расхождений сумм не участвует). В `ods_acquiring` ключ `rrn_code` уникален.

Постройте витрину расхождений между схлопнутым по дублям ретраев батчем `stg_acquiring` и слоем `ods_acquiring`. Совпадающие по сумме транзакции в выдачу попадать не должны. Для каждой проблемной записи выведите `rrn_code`, `stg_amount`, `ods_amount` и причину `diff_type`:

- `'missing_in_ods'` - запись пришла в `stg_acquiring`, но отсутствует в `ods_acquiring` (`ods_amount` равен `NULL`);
- `'extra_in_ods'` - запись есть в `ods_acquiring`, но ее нет в `stg_acquiring` (`stg_amount` равен `NULL`);
- `'amount_mismatch'` - ключ `rrn_code` есть в обоих слоях, но суммы `amount` различаются.

Отсортируйте результат по возрастанию `rrn_code`.

```sql
DROP TABLE IF EXISTS ods_acquiring, stg_acquiring CASCADE;

CREATE TABLE stg_acquiring (
    rrn_code    VARCHAR(20) NOT NULL,
    terminal_id VARCHAR(12) NOT NULL,
    amount      INT NOT NULL
);

CREATE TABLE ods_acquiring (
    rrn_code    VARCHAR(20) PRIMARY KEY,
    terminal_id VARCHAR(12) NOT NULL,
    amount      INT NOT NULL
);

INSERT INTO stg_acquiring (rrn_code, terminal_id, amount) VALUES
    ('RRN-101', 'T-01', 1500),
    ('RRN-101', 'T-01', 1500),
    ('RRN-102', 'T-01', 2400),
    ('RRN-102', 'T-01', 2400),
    ('RRN-103', 'T-02', 4900),
    ('RRN-104', 'T-02', 800),
    ('RRN-105', 'T-03', 3200),
    ('RRN-106', 'T-03', 6100);

INSERT INTO ods_acquiring (rrn_code, terminal_id, amount) VALUES
    ('RRN-101', 'T-01', 1500),
    ('RRN-103', 'T-02', 4500),
    ('RRN-104', 'T-02', 800),
    ('RRN-106', 'T-03', 6190),
    ('RRN-107', 'T-01', 1950);
```

**Ожидаемый результат:**

```text
 rrn_code | stg_amount | ods_amount |    diff_type
----------+------------+------------+-----------------
 RRN-102  |       2400 |       NULL | missing_in_ods
 RRN-103  |       4900 |       4500 | amount_mismatch
 RRN-105  |       3200 |       NULL | missing_in_ods
 RRN-106  |       6100 |       6190 | amount_mismatch
 RRN-107  |       NULL |       1950 | extra_in_ods
```

---

[<- 01-05](01-05-invoice-items-and-tranches.md) | [Оглавление модуля](README.md) | [01-07 ->](01-07-linehaul-hub-layovers.md)

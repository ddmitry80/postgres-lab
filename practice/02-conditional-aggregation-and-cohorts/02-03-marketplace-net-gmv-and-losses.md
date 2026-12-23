[Задачник](../README.md) / [Модуль 02](README.md)

# 02-03. Чистый оборот и нагрузка возвратов по категориям маркетплейса

**Уровень:** `Medium-`

Биллинг маркетплейса фиксирует все операции продавцов в журнале проводок `merchant_ledger`. В поле `op_type` встречаются четыре типа записей: продажа (`'sale'`), возврат товара (`'refund'`), принудительный возврат через банк (`'chargeback'`) и удержанная комиссия площадки (`'commission'`). Все суммы `amount` хранятся положительными целыми числами.

По каждой товарной категории `category` рассчитайте:

- `gross_sales` - валовые продажи (сумма операций `'sale'`, при отсутствии продаж `0`);
- `loss_total` - суммарные потери на возвратах и чарджбэках (`'refund'` и `'chargeback'`, при отсутствии потерь `0`);
- `net_gmv` - чистый товарный оборот, равный разности `gross_sales - loss_total` (комиссия площадки `'commission'` в расчет товарного оборота не входит);
- `loss_rate_pct` - отношение `loss_total` к `gross_sales` в процентах, округленное до 2 знаков после запятой (если `gross_sales = 0`, вывести `NULL`).

Выведите столбцы `category`, `gross_sales`, `loss_total`, `net_gmv`, `loss_rate_pct`. Отсортируйте результат по убыванию `net_gmv`, а при равенстве - по возрастанию `category`.

```sql
DROP TABLE IF EXISTS merchant_ledger CASCADE;

CREATE TABLE merchant_ledger (
    entry_id INT PRIMARY KEY,
    category VARCHAR(24) NOT NULL,
    op_type  VARCHAR(16) NOT NULL,
    amount   INT NOT NULL
);

INSERT INTO merchant_ledger (entry_id, category, op_type, amount) VALUES
    (1,  'electronics', 'sale',       50000),
    (2,  'electronics', 'sale',       30000),
    (3,  'electronics', 'refund',      6000),
    (4,  'electronics', 'chargeback',  2000),
    (5,  'electronics', 'commission',  4000),
    (6,  'apparel',     'sale',       20000),
    (7,  'apparel',     'sale',       15000),
    (8,  'apparel',     'refund',      5000),
    (9,  'apparel',     'refund',      2500),
    (10, 'apparel',     'commission',  3500),
    (11, 'groceries',   'sale',       12000),
    (12, 'groceries',   'commission',   900),
    (13, 'vintage',     'refund',      1500),
    (14, 'vintage',     'chargeback',   500),
    (15, 'vintage',     'commission',   100);
```

**Ожидаемый результат:**

```text
  category   | gross_sales | loss_total | net_gmv | loss_rate_pct
-------------+-------------+------------+---------+---------------
 electronics |       80000 |       8000 |   72000 |         10.00
 apparel     |       35000 |       7500 |   27500 |         21.43
 groceries   |       12000 |          0 |   12000 |          0.00
 vintage     |           0 |       2000 |   -2000 |          NULL
```

---

[<- 02-02](02-02-city-revenue-by-payment-method.md) | [Оглавление модуля](README.md) | [02-04 ->](02-04-s3-problematic-tenants.md)

[Задачник](../README.md) / [Модуль 02](README.md)

# 02-11. Совместная встречаемость товарных категорий в кассовых чеках

**Уровень:** `Medium+`

Команда категорийного менеджмента изучает кросс-продажи по таблице товарных позиций кассовых чеков `pos_basket_lines`. В одном чеке `receipt_id` может пробиваться сразу несколько разных товаров одной и той же категории `category_code`, а часть чеков состоит всего из одной категории.

Найдите все пары различных товарных категорий `(cat_a, cat_b)` в строгом алфавитном порядке `cat_a < cat_b`, которые встретились вместе как минимум в `2` разных чеках. Для каждой такой пары рассчитайте:

- `pair_receipts` - количество уникальных чеков, содержащих одновременно `cat_a` и `cat_b`;
- `conf_a_to_b_pct` - долю `pair_receipts` среди всех уникальных чеков таблицы (включая однокатегорийные чеки), в которых присутствует категория `cat_a`, в процентах с округлением до 1 знака после запятой;
- `conf_b_to_a_pct` - аналогичную долю `pair_receipts` среди всех уникальных чеков, в которых присутствует категория `cat_b`, в процентах с округлением до 1 знака после запятой.

Выведите столбцы `cat_a`, `cat_b`, `pair_receipts`, `conf_a_to_b_pct`, `conf_b_to_a_pct`. Отсортируйте результат по убыванию `pair_receipts`, а при равенстве - по возрастанию `cat_a`, затем по возрастанию `cat_b`.

```sql
DROP TABLE IF EXISTS pos_basket_lines CASCADE;

CREATE TABLE pos_basket_lines (
    line_id       INT PRIMARY KEY,
    receipt_id    INT NOT NULL,
    category_code VARCHAR(24) NOT NULL,
    qty           INT NOT NULL
);

INSERT INTO pos_basket_lines (
    line_id, receipt_id, category_code, qty
) VALUES
    (1,  101, 'bread',  1),
    (2,  101, 'milk',   1),
    (3,  101, 'milk',   2),
    (4,  101, 'butter', 1),
    (5,  102, 'bread',  2),
    (6,  102, 'milk',   1),
    (7,  102, 'butter', 1),
    (8,  103, 'bread',  1),
    (9,  103, 'milk',   1),
    (10, 103, 'coffee', 1),
    (11, 104, 'milk',   1),
    (12, 104, 'coffee', 1),
    (13, 104, 'coffee', 1),
    (14, 104, 'snacks', 3),
    (15, 105, 'bread',  1),
    (16, 106, 'butter', 1),
    (17, 106, 'snacks', 2);
```

**Ожидаемый результат:**

```text
 cat_a  | cat_b  | pair_receipts | conf_a_to_b_pct | conf_b_to_a_pct
--------+--------+---------------+-----------------+-----------------
 bread  | milk   |             3 |            75.0 |            75.0
 bread  | butter |             2 |            50.0 |            66.7
 butter | milk   |             2 |            66.7 |            50.0
 coffee | milk   |             2 |           100.0 |            50.0
```

---

[<- 02-10](02-10-quarterly-tier-migration-mrr.md) | [Оглавление модуля](README.md) | [02-12 ->](02-12-telemetry-sensor-degradation.md)

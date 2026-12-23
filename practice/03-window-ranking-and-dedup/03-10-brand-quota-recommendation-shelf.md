[Задачник](../README.md) / [Модуль 03](README.md)

# 03-10. Полка рекомендаций с квотой на один бренд (двухступенчатое ранжирование)

**Уровень:** `Medium+`

Модель персональных рекомендаций выгружает кандидатов для витрины категорий в таблицу `reco_candidates`: категория `category_id`, товар `item_id`, бренд `brand` и скоринговый балл `score`.

Чтобы один популярный бренд не занимал всю карточку категории, витрина собирается в два шага:

1. Сначала внутри каждой пары `(category_id, brand)` товары упорядочиваются по убыванию `score` (при равенстве балла - по возрастанию `item_id`), и все товары после первых двух позиций бренда отбрасываются.
2. Из оставшихся после брендовой квоты кандидатов внутри каждой `category_id` формируется финальная полка размером не более `4` позиций (`shelf_pos` от `1` до `4`) по тому же правилу сортировки: по убыванию `score`, а при равенстве - по возрастанию `item_id`.

Выведите столбцы `category_id`, `shelf_pos`, `item_id`, `brand`, `score`. Отсортируйте результат по возрастанию `category_id`, затем по возрастанию `shelf_pos`.

```sql
DROP TABLE IF EXISTS reco_candidates CASCADE;

CREATE TABLE reco_candidates (
    category_id INT NOT NULL,
    item_id     INT PRIMARY KEY,
    brand       VARCHAR(24) NOT NULL,
    score       NUMERIC(5, 3) NOT NULL
);

INSERT INTO reco_candidates (category_id, item_id, brand, score) VALUES
    (10, 101, 'Apex',   0.980),
    (10, 102, 'Apex',   0.950),
    (10, 103, 'Apex',   0.940),
    (10, 104, 'Apex',   0.910),
    (10, 105, 'Bora',   0.890),
    (10, 107, 'Bora',   0.860),
    (10, 106, 'Bora',   0.860),
    (10, 108, 'Core',   0.860),
    (20, 201, 'Zenith', 0.920),
    (20, 202, 'Zenith', 0.880),
    (20, 203, 'Zenith', 0.850),
    (20, 204, 'Nova',   0.810);
```

**Ожидаемый результат:**

```text
 category_id | shelf_pos | item_id | brand  | score
-------------+-----------+---------+--------+-------
          10 |         1 |     101 | Apex   | 0.980
          10 |         2 |     102 | Apex   | 0.950
          10 |         3 |     105 | Bora   | 0.890
          10 |         4 |     106 | Bora   | 0.860
          20 |         1 |     201 | Zenith | 0.920
          20 |         2 |     202 | Zenith | 0.880
          20 |         3 |     204 | Nova   | 0.810
```

---

[<- 03-09](03-09-counterparty-golden-record.md) | [Оглавление модуля](README.md) | [03-11 ->](03-11-regional-store-revenue-quartiles.md)

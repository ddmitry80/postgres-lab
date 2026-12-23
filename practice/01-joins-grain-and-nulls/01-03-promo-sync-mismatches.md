[Задачник](../README.md) / [Модуль 01](README.md)

# 01-03. Расхождения параметров промокодов между CRM и биллингом

**Уровень:** `Medium-`

Маркетинг заводит акции в `crm_promos`, после чего интеграционный сервис реплицирует настройки в `billing_promos`. У каждого промокода три параметра: процент скидки `discount_pct`, лимит активаций `max_uses` и минимальная сумма корзины `min_basket`. Значение `NULL` в `max_uses` или `min_basket` означает отсутствие ограничения.

Из-за сбоя синхронизации часть настроек разъехалась. Нужна выборка промокодов, которые присутствуют в обеих системах одновременно, но отличаются хотя бы по одному из трех параметров. Ситуация, когда в одной таблице записано число, а в другой стоит `NULL`, считается расхождением; если же в обеих таблицах по одноименному полю стоит `NULL`, это поле совпадает. Промокоды, существующие только в одной из двух систем, включать в отчет не нужно.

Выведите столбцы `promo_code`, `crm_discount`, `bill_discount`, `crm_max_uses`, `bill_max_uses`, `crm_min_basket`, `bill_min_basket`. Отсортируйте строки по `promo_code` по возрастанию.

```sql
DROP TABLE IF EXISTS billing_promos, crm_promos CASCADE;

CREATE TABLE crm_promos (
    promo_code   VARCHAR(20) PRIMARY KEY,
    discount_pct INT NOT NULL,
    max_uses     INT,
    min_basket   NUMERIC(10, 2)
);

CREATE TABLE billing_promos (
    promo_code   VARCHAR(20) PRIMARY KEY,
    discount_pct INT NOT NULL,
    max_uses     INT,
    min_basket   NUMERIC(10, 2)
);

INSERT INTO crm_promos (
    promo_code, discount_pct, max_uses, min_basket
) VALUES
    ('WELCOME10', 10, NULL, 1000.00),
    ('VIP25',     25, 100,  5000.00),
    ('FLASH15',   15, 500,  1500.00),
    ('FREESHIP',   5, NULL, NULL),
    ('B2B30',     30, 50,   10000.00),
    ('SPRING20',  20, 200,  2000.00),
    ('DRAFT50',   50, 10,   3000.00);

INSERT INTO billing_promos (
    promo_code, discount_pct, max_uses, min_basket
) VALUES
    ('WELCOME10', 10, NULL, 1000.00),
    ('VIP25',     25, NULL, 5000.00),
    ('FLASH15',   12, 500,  1500.00),
    ('FREESHIP',   5, NULL, 800.00),
    ('B2B30',     30, 50,   10000.00),
    ('SPRING20',  20, 250,  NULL),
    ('LEGACY05',   5, 1000, 500.00);
```

**Ожидаемый результат:**

```text
 promo_code | crm_discount | bill_discount | crm_max_uses | bill_max_uses | crm_min_basket | bill_min_basket
------------+--------------+---------------+--------------+---------------+----------------+-----------------
 FLASH15    |           15 |            12 |          500 |           500 |        1500.00 |         1500.00
 FREESHIP   |            5 |             5 |         NULL |          NULL |           NULL |          800.00
 SPRING20   |           20 |            20 |          200 |           250 |        2000.00 |            NULL
 VIP25      |           25 |            25 |          100 |          NULL |        5000.00 |         5000.00
```

---

[<- 01-02](01-02-unscanned-manifest-parcels.md) | [Оглавление модуля](README.md) | [01-04 ->](01-04-channel-budget-vs-spend.md)

[Задачник](../README.md) / [Модуль 03](README.md)

# 03-09. Сборка "золотой карточки" контрагента из неполных обновлений

**Уровень:** `Medium+`

В таблицу `stg_counterparties` поступают события обновления анкет контрагентов из нескольких внешних систем: суррогатный номер пакета `record_id`, ИНН `inn`, наименование `company_name`, КПП `kpp`, почта для сверки `contact_email` и отметка времени `updated_at`.

Интеграционные шины присылают частичные пакеты: актуальное поле `company_name` заполнено в каждом сообщении, но в `kpp` или `contact_email` часто приходит `NULL`. Пустое поле в свежем пакете означает "без изменений в этом источнике" и не должно затирать ранее полученное непустое значение.

Соберите по одной "золотой карточке" на каждый `inn`:

- старшинство записей всегда определяется по убыванию `updated_at`, а при совпадении времени - по убыванию `record_id`;
- `company_name` и `last_updated_at` (значение `updated_at`) возьмите из самой свежей записи по этому `inn`;
- для `kpp` и `contact_email` независимо выберите самое свежее непустое (`IS NOT NULL`) значение за всю историю этого `inn` (если поле вообще ни разу не заполнялось, оставьте `NULL`).

Выведите столбцы `inn`, `company_name`, `kpp`, `contact_email`, `last_updated_at`. Отсортируйте результат по возрастанию `inn`.

```sql
DROP TABLE IF EXISTS stg_counterparties CASCADE;

CREATE TABLE stg_counterparties (
    record_id     INT PRIMARY KEY,
    inn           VARCHAR(12) NOT NULL,
    company_name  VARCHAR(60) NOT NULL,
    kpp           VARCHAR(9),
    contact_email VARCHAR(60),
    updated_at    TIMESTAMP NOT NULL
);

INSERT INTO stg_counterparties
    (record_id, inn, company_name, kpp, contact_email, updated_at)
VALUES
    (1,  '7701234567',   'OOO Vector',
     '770101001', NULL,                '2026-03-01 10:00:00'),
    (2,  '7701234567',   'OOO Vector',
     '770201001', 'info@vector.ru',    '2026-03-05 14:30:00'),
    (11, '7701234567',   'OOO Vector',
     '770101001', 'hq@vector.ru',      '2026-03-08 12:00:00'),
    (3,  '7701234567',   'OOO Vector Tech',
     NULL,        'b2b@vector.ru',     '2026-03-10 09:15:00'),
    (4,  '540112233445', 'IP Orlov P.S.',
     NULL,        'orlov@biz.example', '2026-03-02 11:00:00'),
    (5,  '540112233445', 'IP Orlov Pavel',
     NULL,        NULL,                '2026-03-12 16:40:00'),
    (6,  '6658001122',   'AO UralStal',
     '665801001', 'old@ural.example',  '2026-03-04 08:20:00'),
    (7,  '6658001122',   'AO UralStal Prom',
     '667101001', 'corp@ural.example', '2026-03-08 18:00:00'),
    (8,  '6658001122',   'AO UralStal Group',
     NULL,        'sale@ural.example', '2026-03-08 18:00:00'),
    (9,  '1655009988',   'OOO KamaLogistic',
     '165501001', NULL,                '2026-03-03 13:10:00'),
    (10, '1655009988',   'OOO KamaLogistic',
     NULL,        NULL,                '2026-03-09 17:05:00');
```

**Ожидаемый результат:**

```text
     inn      |   company_name    |    kpp    |   contact_email   |   last_updated_at
--------------+-------------------+-----------+-------------------+---------------------
 1655009988   | OOO KamaLogistic  | 165501001 | NULL              | 2026-03-09 17:05:00
 540112233445 | IP Orlov Pavel    | NULL      | orlov@biz.example | 2026-03-12 16:40:00
 6658001122   | AO UralStal Group | 667101001 | sale@ural.example | 2026-03-08 18:00:00
 7701234567   | OOO Vector Tech   | 770101001 | b2b@vector.ru     | 2026-03-10 09:15:00
```

---

[<- 03-08](03-08-booking-revision-evolution.md) | [Оглавление модуля](README.md) | [03-10 ->](03-10-brand-quota-recommendation-shelf.md)

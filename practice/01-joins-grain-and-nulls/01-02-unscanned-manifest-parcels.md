[Задачник](../README.md) / [Модуль 01](README.md)

# 01-02. Посылки из манифеста, не прошедшие сканер сортировочного хаба

**Уровень:** `Medium-`

Перед выездом магистральной фуры формируется манифест отгрузки `courier_manifest`. На входе сортировочного хаба ленточный сканер пишет события прохода коробок в лог `hub_scans`. У сканера есть аппаратная особенность: если штрихкод замят или дал блик, лазер все равно регистрирует проход коробки на ленте, но записывает строку с `parcel_code = NULL`. Одна коробка может пройти через рамку повторно, а в общий лог попадают отправления из соседних рейсов.

Найдите все посылки из `courier_manifest`, которые еще ни разу не были успешно отсканированы на хабе. Выведите `parcel_code`, `route_zone`, `weight_kg`. Отсортируйте выдачу по убыванию `weight_kg`, а при одинаковом весе - по `parcel_code` по возрастанию.

```sql
DROP TABLE IF EXISTS hub_scans, courier_manifest CASCADE;

CREATE TABLE courier_manifest (
    parcel_code VARCHAR(16) PRIMARY KEY,
    route_zone  VARCHAR(16) NOT NULL,
    weight_kg   NUMERIC(6, 2) NOT NULL
);

CREATE TABLE hub_scans (
    scan_id     INT PRIMARY KEY,
    parcel_code VARCHAR(16),
    scanned_at  TIMESTAMP NOT NULL
);

INSERT INTO courier_manifest (parcel_code, route_zone, weight_kg) VALUES
    ('PKG-101', 'NORTH', 4.50),
    ('PKG-102', 'NORTH', 12.00),
    ('PKG-103', 'SOUTH', 2.30),
    ('PKG-104', 'WEST',  8.75),
    ('PKG-105', 'EAST',  12.00),
    ('PKG-106', 'SOUTH', 1.10),
    ('PKG-107', 'WEST',  5.40);

INSERT INTO hub_scans (scan_id, parcel_code, scanned_at) VALUES
    (1, 'PKG-101', '2026-11-12 07:10:00'),
    (2, NULL,      '2026-11-12 07:11:15'),
    (3, 'PKG-103', '2026-11-12 07:14:00'),
    (4, 'PKG-101', '2026-11-12 07:18:30'),
    (5, 'PKG-999', '2026-11-12 07:20:00'),
    (6, NULL,      '2026-11-12 07:22:45'),
    (7, 'PKG-106', '2026-11-12 07:25:10');
```

**Ожидаемый результат:**

```text
 parcel_code | route_zone | weight_kg
-------------+------------+-----------
 PKG-102     | NORTH      |     12.00
 PKG-105     | EAST       |     12.00
 PKG-104     | WEST       |      8.75
 PKG-107     | WEST       |      5.40
```

---

[<- 01-01](01-01-vm-critical-alerts.md) | [Оглавление модуля](README.md) | [01-03 ->](01-03-promo-sync-mismatches.md)

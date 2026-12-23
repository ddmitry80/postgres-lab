-- Три изолированные базы в одном учебном контейнере:
--   demo     - под дампы авиаперелетов bookings (DEV1 / QPT); дампы пересоздают только ее
--   dwh      - под практику моделирования хранилищ (stg / ods / dds / dm)
--   practice - под ежедневный задачник SQL Medium

CREATE DATABASE demo;
CREATE DATABASE dwh;
CREATE DATABASE practice;

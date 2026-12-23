COMPOSE ?= docker compose
DB ?= practice
SIZE ?= small

.DEFAULT_GOAL := help
.PHONY: help up down ps logs psql psql-practice psql-demo psql-dwh \
	bookings-download bookings-load bookings-drop reset-practice clean

help:
	@echo "Управление стендом postgres-lab (порт по умолчанию: 127.0.0.1:5434)"
	@echo ""
	@echo "Контейнер и консоль SQL:"
	@echo "  make up                        - запустить PostgreSQL (создаст БД demo, dwh, practice)"
	@echo "  make down                      - остановить контейнер с сохранением данных"
	@echo "  make ps                        - показать статус контейнера"
	@echo "  make logs                      - показать логи PostgreSQL"
	@echo "  make psql [DB=practice]        - открыть psql в выбранной БД (practice | demo | dwh)"
	@echo "  make psql-practice             - открыть psql в БД задачника (practice)"
	@echo "  make psql-demo                 - открыть psql в демобазе (demo)"
	@echo "  make psql-dwh                  - открыть psql в БД моделирования (dwh)"
	@echo ""
	@echo "Демобаза авиаперелетов bookings (для курсов DEV1 и QPT):"
	@echo "  make bookings-download [SIZE=small|medium|big] - скачать дамп Postgres Pro"
	@echo "  make bookings-load             - загрузить скачанный дамп в БД demo (не трогает dwh и practice)"
	@echo "  make bookings-drop             - очистить БД demo после курса, освободив место на диске"
	@echo ""
	@echo "Сброс:"
	@echo "  make reset-practice            - пересоздать пустую БД practice (не трогает demo и dwh)"
	@echo "  make clean                     - остановить контейнер и УДАЛИТЬ том со всеми тремя БД"

up:
	$(COMPOSE) up -d --wait

down:
	$(COMPOSE) down --remove-orphans

ps:
	$(COMPOSE) ps

logs:
	$(COMPOSE) logs -f --tail=200

psql:
	bash ./scripts/psql.sh "$(DB)"

psql-practice:
	bash ./scripts/psql.sh practice

psql-demo:
	bash ./scripts/psql.sh demo

psql-dwh:
	bash ./scripts/psql.sh dwh

bookings-download:
	SIZE="$(SIZE)" bash ./scripts/download_bookings.sh

bookings-load: up
	@if [ ! -f data/bookings/bookings.sql ]; then \
		echo "Дамп data/bookings/bookings.sql не найден. Сначала выполните: make bookings-download SIZE=$(SIZE)" >&2; \
		exit 1; \
	fi
	@echo "Закрываю активные сессии к БД demo и готовлю ее к перезаливке..."
	@bash ./scripts/psql.sh postgres -v ON_ERROR_STOP=1 \
		-c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'demo' AND pid <> pg_backend_pid();" \
		-c "DROP DATABASE IF EXISTS demo;" \
		-c "CREATE DATABASE demo;" >/dev/null
	@echo "Загружаю data/bookings/bookings.sql в БД demo (для big это займет пару минут)..."
	@bash ./scripts/psql.sh postgres -v ON_ERROR_STOP=1 < data/bookings/bookings.sql >/dev/null
	@echo "Проверка загрузки (число рейсов в bookings.flights):"
	@bash ./scripts/psql.sh demo -c "SELECT COUNT(*) AS flights_count FROM bookings.flights;"

bookings-drop: up
	@bash ./scripts/psql.sh postgres -v ON_ERROR_STOP=1 \
		-c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'demo' AND pid <> pg_backend_pid();" \
		-c "DROP DATABASE IF EXISTS demo;" \
		-c "CREATE DATABASE demo;" >/dev/null
	@echo "БД demo очищена и пересоздана пустой (БД dwh и practice не затронуты)."

reset-practice: up
	@bash ./scripts/psql.sh postgres -v ON_ERROR_STOP=1 \
		-c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'practice' AND pid <> pg_backend_pid();" \
		-c "DROP DATABASE IF EXISTS practice;" \
		-c "CREATE DATABASE practice;" >/dev/null
	@echo "БД practice пересоздана пустой."

clean:
	$(COMPOSE) down -v --remove-orphans

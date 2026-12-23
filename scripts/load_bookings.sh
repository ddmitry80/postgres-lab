#!/usr/bin/env bash
set -euo pipefail

# Загрузка или очистка демобазы bookings в БД demo (работает в Linux, macOS, WSL2 и Git Bash на Windows).
# Примеры:
#   bash ./scripts/load_bookings.sh          # загрузить data/bookings/bookings.sql в БД demo
#   bash ./scripts/load_bookings.sh --drop   # очистить БД demo, освободив место на диске

mode="${1:-load}"

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd -- "${script_dir}/.." && pwd)"
dump_file="${repo_dir}/data/bookings/bookings.sql"

reset_demo_db() {
    bash "${script_dir}/psql.sh" postgres -v ON_ERROR_STOP=1 \
        -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'demo' AND pid <> pg_backend_pid();" \
        -c "DROP DATABASE IF EXISTS demo;" \
        -c "CREATE DATABASE demo;" >/dev/null
}

case "${mode}" in
    load)
        if [ ! -f "${dump_file}" ]; then
            echo "Дамп data/bookings/bookings.sql не найден." >&2
            echo "Сначала скачайте его: bash ./scripts/download_bookings.sh small" >&2
            exit 1
        fi
        echo "Закрываю активные сессии к БД demo и готовлю ее к перезаливке..."
        reset_demo_db
        echo "Загружаю data/bookings/bookings.sql в БД demo (для big это займет пару минут)..."
        bash "${script_dir}/psql.sh" postgres -v ON_ERROR_STOP=1 < "${dump_file}" >/dev/null
        echo "Проверка загрузки (число рейсов в bookings.flights):"
        bash "${script_dir}/psql.sh" demo -c "SELECT COUNT(*) AS flights_count FROM bookings.flights;"
        ;;
    --drop|drop)
        reset_demo_db
        echo "БД demo очищена и пересоздана пустой (БД dwh и practice не затронуты)."
        ;;
    *)
        echo "Неизвестный режим '${mode}'. Используйте без аргументов для загрузки или --drop для очистки." >&2
        exit 1
        ;;
esac

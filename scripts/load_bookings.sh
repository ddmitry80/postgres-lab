#!/usr/bin/env bash
set -euo pipefail

# Загрузка или очистка демобазы bookings в БД demo (Linux, macOS, WSL2, Windows Git Bash).
# Примеры:
#   bash ./scripts/load_bookings.sh          # загрузить data/bookings/bookings.sql в БД demo
#   bash ./scripts/load_bookings.sh --drop   # очистить БД demo и удалить распакованный дамп с диска

export MSYS_NO_PATHCONV=1

mode="${1:-load}"

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd -- "${script_dir}/.." && pwd)"
cd -- "${repo_dir}"
dump_file="${repo_dir}/data/bookings/bookings.sql"
size_file="${repo_dir}/data/bookings/current_size.txt"

docker compose up -d --wait

case "${mode}" in
    load)
        if [ ! -s "${dump_file}" ]; then
            echo "Непустой дамп data/bookings/bookings.sql не найден." >&2
            echo "Сначала скачайте его: bash ./scripts/download_bookings.sh small" >&2
            exit 1
        fi
        dump_size="unknown"
        if [ -f "${size_file}" ]; then
            dump_size="$(tr -d '\r\n' < "${size_file}")"
        fi
        echo "Загружаю дамп bookings (размер: ${dump_size}) в БД demo."
        echo "Открытые подключения к БД demo будут закрыты (БД dwh и practice не затрагиваются)..."
        {
            printf '%s\n' "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'demo' AND pid <> pg_backend_pid();"
            printf '%s\n' "SELECT 'CREATE DATABASE demo' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'demo')\\gexec"
            cat "${dump_file}"
        } | bash "${script_dir}/psql.sh" postgres --no-psqlrc -v ON_ERROR_STOP=1 >/dev/null
        echo "Обновляю карту видимости страниц и статистику планировщика (VACUUM ANALYZE)..."
        bash "${script_dir}/psql.sh" demo --no-psqlrc -v ON_ERROR_STOP=1 -c "VACUUM ANALYZE;" >/dev/null
        echo "Проверка загрузки (число рейсов в bookings.flights):"
        bash "${script_dir}/psql.sh" demo -c "SELECT COUNT(*) AS flights_count FROM bookings.flights;"
        ;;
    --drop|drop)
        bash "${script_dir}/psql.sh" postgres --no-psqlrc -v ON_ERROR_STOP=1 \
            -c "DROP DATABASE IF EXISTS demo WITH (FORCE);" \
            -c "CREATE DATABASE demo;" >/dev/null
        rm -rf "${repo_dir}/data/bookings"
        echo "БД demo пересоздана пустой, временный дамп data/bookings/ удален с диска (БД dwh и practice не затронуты)."
        ;;
    *)
        echo "Неизвестный режим '${mode}'. Используйте без аргументов для загрузки или --drop для очистки." >&2
        exit 1
        ;;
esac

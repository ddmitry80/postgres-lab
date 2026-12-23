#!/usr/bin/env bash
set -euo pipefail

# Запуск psql внутри контейнера стенда.
# Примеры:
#   ./scripts/psql.sh                     # интерактивный psql в БД practice
#   ./scripts/psql.sh demo                # интерактивный psql в БД demo
#   ./scripts/psql.sh practice -c "..."   # выполнить команду в БД practice
#   ./scripts/psql.sh practice < task.sql # выполнить SQL из STDIN

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd -- "${script_dir}/.." && pwd)"

if [ -f "${repo_dir}/.env" ]; then
    set -a
    # shellcheck disable=SC1091
    . "${repo_dir}/.env"
    set +a
fi

db_name="practice"
if [ $# -gt 0 ] && [[ "$1" != -* ]]; then
    db_name="$1"
    shift
fi

compose() {
    docker compose -f "${repo_dir}/docker-compose.yml" --project-directory "${repo_dir}" "$@"
}

if [ -t 0 ] && [ -t 1 ]; then
    compose exec -it db psql -U "${POSTGRES_USER:-postgres}" -d "${db_name}" "$@"
else
    compose exec -T db psql -U "${POSTGRES_USER:-postgres}" -d "${db_name}" "$@"
fi

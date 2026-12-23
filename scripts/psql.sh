#!/usr/bin/env bash
set -euo pipefail

# Запуск psql внутри контейнера стенда (Linux, macOS, WSL2, Windows Git Bash).
# Примеры:
#   bash ./scripts/psql.sh                     # интерактивный psql в БД practice
#   bash ./scripts/psql.sh demo                # интерактивный psql в БД demo
#   bash ./scripts/psql.sh practice -c "..."   # выполнить команду в БД practice
#   bash ./scripts/psql.sh practice < task.sql # выполнить SQL из STDIN

export MSYS_NO_PATHCONV=1

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd -- "${script_dir}/.." && pwd)"

db_name="practice"
if [ $# -gt 0 ] && [[ "$1" != -* ]]; then
    db_name="$1"
    shift
fi

compose_args=(-f "${repo_dir}/docker-compose.yml" --project-directory "${repo_dir}")

# Интерактивный TTY нужен только когда не переданы флаги (-c / -f) и оба потока подключены к терминалу.
if [ $# -eq 0 ] && [ -t 0 ] && [ -t 1 ]; then
    if [[ "${OSTYPE:-}" == msys* || "${OSTYPE:-}" == cygwin* ]]; then
        if command -v winpty >/dev/null 2>&1; then
            exec winpty docker compose "${compose_args[@]}" exec -it db psql -U postgres -d "${db_name}"
        else
            echo "В Git Bash (MinTTY) для интерактивного psql запустите через Windows Terminal или установите winpty." >&2
            exit 1
        fi
    fi
    exec docker compose "${compose_args[@]}" exec -it db psql -U postgres -d "${db_name}"
else
    exec docker compose "${compose_args[@]}" exec -T db psql -U postgres -d "${db_name}" "$@"
fi

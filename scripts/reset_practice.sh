#!/usr/bin/env bash
set -euo pipefail

# Пересоздание пустой БД practice без затрагивания demo и dwh (работает в Linux, macOS, WSL2 и Git Bash).

export MSYS_NO_PATHCONV=1

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd -- "${script_dir}/.." && pwd)"

docker compose -f "${repo_dir}/docker-compose.yml" --project-directory "${repo_dir}" up -d --wait

bash "${script_dir}/psql.sh" postgres --no-psqlrc -v ON_ERROR_STOP=1 \
    -c "DROP DATABASE IF EXISTS practice WITH (FORCE);" \
    -c "CREATE DATABASE practice;" >/dev/null

echo "БД practice очищена и пересоздана пустой (БД demo и dwh не затронуты)."

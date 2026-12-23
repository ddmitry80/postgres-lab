#!/usr/bin/env bash
set -euo pipefail

# Скачивание классической демобазы bookings от Postgres Pro (small | medium | big).
# Примеры:
#   bash ./scripts/download_bookings.sh small
#   SIZE=big bash ./scripts/download_bookings.sh

size="${1:-${SIZE:-small}}"

case "${size}" in
    small|medium|big) ;;
    *)
        echo "Неизвестный размер '${size}'. Допустимые значения: small, medium, big." >&2
        echo "  small  - ~22 МБ архив (~300 МБ в БД, 1 месяц рейсов): быстрый старт и DEV1" >&2
        echo "  medium - ~62 МБ архив (~700 МБ в БД, 3 месяца рейсов): средняя нагрузка" >&2
        echo "  big    - ~232 МБ архив (~2.5 ГБ в БД, 1 год рейсов): анализ планов в курсе QPT" >&2
        exit 1
        ;;
esac

if ! command -v unzip >/dev/null 2>&1; then
    echo "Не найдена утилита unzip. Установите ее (например: sudo apt install unzip) и повторите запуск." >&2
    exit 1
fi

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd -- "${script_dir}/.." && pwd)"
target_dir="${repo_dir}/data/bookings"
archive_name="demo-${size}-en.zip"
url="https://edu.postgrespro.com/${archive_name}"

mkdir -p "${target_dir}"
tmp_dir="$(mktemp -d "${target_dir}/tmp.XXXXXX")"
trap 'rm -rf "${tmp_dir}"' EXIT

echo "Скачиваю ${url} ..."
if command -v curl >/dev/null 2>&1; then
    curl -fL --retry 3 -o "${tmp_dir}/${archive_name}" "${url}"
elif command -v wget >/dev/null 2>&1; then
    wget -O "${tmp_dir}/${archive_name}" "${url}"
else
    echo "Не найден ни curl, ни wget. Установите curl и повторите запуск." >&2
    exit 1
fi

echo "Распаковываю ${archive_name} ..."
unzip -q "${tmp_dir}/${archive_name}" -d "${tmp_dir}"

sql_files=("${tmp_dir}"/demo-*.sql)
if [ ! -e "${sql_files[0]}" ] || [ ! -s "${sql_files[0]}" ]; then
    echo "В архиве ${archive_name} не найден непустой SQL-дамп demo-*.sql." >&2
    exit 1
fi

mv "${sql_files[0]}" "${target_dir}/bookings.sql"
printf '%s\n' "${size}" > "${target_dir}/current_size.txt"

echo "Готово: дамп (${size}) сохранен в data/bookings/bookings.sql."
echo "Чтобы загрузить его в БД demo, выполните:"
echo "  make bookings-load              (Linux / macOS / WSL2)"
echo "  bash ./scripts/load_bookings.sh (Git Bash без make)"

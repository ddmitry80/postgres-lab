#!/usr/bin/env python3
"""
Проверка карточек задач и документации postgres-lab.

Режимы:
1. В ветке main (или с флагом --ddl-only, когда папка project/solutions отсутствует):
   - проверяет все .md файлы репозитория на отсутствие машинной типографики, штампов
     и битых локальных Markdown-ссылок;
   - проверяет структуру карточек practice/<модуль>/<код>-*.md, оглавления модулей,
     цепочку переходов (включая горизонтальные слои на -04 и -08), отсутствие дублей кодов,
     наличие DROP TABLE IF EXISTS ... CASCADE и ширину строк SQL <= 82 символов;
   - дважды подряд выполняет DDL + INSERT каждой карточки в контейнере PostgreSQL 17
     внутри изолированной схемы с ROLLBACK (гарантия полной идемпотентности DROP TABLE).
2. В ветке maintainer (или при передаче --solutions-dir с файлами solutions_*.sql):
   - проверяет полное совпадение множества кодов карточек и эталонных решений;
   - выполняет эталонный SQL-запрос к каждой задаче и сверяет вывод psql с блоком
     "Ожидаемый результат" (а с флагом --update обновляет его).
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

FORBIDDEN_CHARS = {
    "\u2014": "длинное тире (—)",
    "\u2013": "среднее тире (–)",
    "\u00ab": "левая елочка («)",
    "\u00bb": "правая елочка (»)",
    "\u2026": "троеточие одним знаком (…)",
    "\u00a0": "неразрывный пробел (NBSP)",
    "ё": "буква ё",
    "Ё": "буква Ё",
}

FORBIDDEN_PATTERNS = [
    (re.compile(r"не просто\s", re.IGNORECASE), "оборот 'не просто ...'"),
    (re.compile(r"\bданн(?:ый|ая|ое|ой|ом|ому)\b", re.IGNORECASE), "канцелярит 'данный/данная/...'"),
    (re.compile(r"\bявля(?:ется|ются)\b", re.IGNORECASE), "канцелярит 'является/являются'"),
    (re.compile(r"\bосуществля(?:ет|ется|ют|ются)\b", re.IGNORECASE), "канцелярит 'осуществляется'"),
    (re.compile(r"\bв рамках\b", re.IGNORECASE), "канцелярит 'в рамках'"),
    (re.compile(r"\bкроме того\b", re.IGNORECASE), "связка-пустышка 'кроме того'"),
    (re.compile(r"\bстоит отметить\b", re.IGNORECASE), "связка-пустышка 'стоит отметить'"),
    (re.compile(r"\bдавайте\b", re.IGNORECASE), "ассистентский зачин 'давайте'"),
]

EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF]")
CARD_HEADING_RE = re.compile(r"^# ((?:\d{2}|qpt)-\d{2})\.\s+(.+)$", re.MULTILINE)
SQL_BLOCK_RE = re.compile(r"```sql\n(.*?)\n```", re.DOTALL)
RESULT_BLOCK_RE = re.compile(
    r"(\*\*Ожидаемый результат:\*\*\s*\n\n```text\n)(.*?)(\n```)",
    re.DOTALL,
)
SOLUTION_SPLIT_RE = re.compile(r"^--\s*TASK\s+((?:\d{2}|qpt)-\d{2})\b[^\n]*$", re.MULTILINE)
READONLY_FORBIDDEN_SQL_RE = re.compile(
    r"\b(DROP|TRUNCATE|DELETE|UPDATE|INSERT|ALTER|CREATE)\b",
    re.IGNORECASE,
)
FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
MD_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)")


def strip_code_spans(text: str) -> str:
    def _blank_newlines(match: re.Match[str]) -> str:
        return "\n" * match.group(0).count("\n")

    without_fences = FENCED_CODE_RE.sub(_blank_newlines, text)
    return INLINE_CODE_RE.sub("", without_fences)


def check_markdown_links(md_path: Path, text: str, repo_dir: Path, label: str) -> list[str]:
    errors: list[str] = []
    clean_text = strip_code_spans(text)
    for line_no, line in enumerate(clean_text.splitlines(), start=1):
        for m in MD_LINK_RE.finditer(line):
            raw_target = m.group(2).strip()
            if not raw_target or raw_target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_path_str = raw_target.split("#", 1)[0]
            if not target_path_str:
                continue
            resolved = (md_path.parent / target_path_str).resolve()
            try:
                resolved.relative_to(repo_dir)
            except ValueError:
                errors.append(f"{label}:{line_no}: ссылка '{raw_target}' выходит за пределы репозитория")
                continue
            if not resolved.exists():
                errors.append(f"{label}:{line_no}: битая локальная ссылка '{raw_target}'")
    return errors


def check_practice_navigation(repo_dir: Path, card_by_id: dict[str, Path]) -> list[str]:
    errors: list[str] = []
    practice_readme = repo_dir / "practice" / "README.md"
    practice_readme_text = practice_readme.read_text(encoding="utf-8") if practice_readme.exists() else ""

    modules: dict[str, list[tuple[int, str, Path]]] = {}
    for task_id, card_path in sorted(card_by_id.items()):
        mod_num, seq_str = task_id.split("-")
        modules.setdefault(mod_num, []).append((int(seq_str), task_id, card_path))

    for mod_num, items in sorted(modules.items()):
        items.sort()
        mod_dir = items[0][2].parent
        mod_rel = str(mod_dir.relative_to(repo_dir))
        mod_readme = mod_dir / "README.md"
        if not mod_readme.exists():
            errors.append(f"{mod_rel}: отсутствует README.md модуля")
        else:
            mod_readme_link = f"{mod_dir.name}/README.md"
            if f"({mod_readme_link})" not in practice_readme_text:
                errors.append(f"practice/README.md: нет ссылки на модуль ({mod_readme_link})")
            mod_readme_text = mod_readme.read_text(encoding="utf-8")
            for _, task_id, card_path in items:
                if f"({card_path.name})" not in mod_readme_text:
                    errors.append(f"{mod_rel}/README.md: нет ссылки на карточку {task_id} ({card_path.name})")

        for idx, (_, task_id, card_path) in enumerate(items):
            rel = str(card_path.relative_to(repo_dir))
            footer = card_path.read_text(encoding="utf-8").strip().splitlines()[-1]
            if idx > 0:
                prev_id, prev_path = items[idx - 1][1], items[idx - 1][2]
                expected_prev = f"[<- {prev_id}]({prev_path.name})"
                if expected_prev not in footer:
                    errors.append(f"{rel}: в нижней навигации ожидается '{expected_prev}'")
            if idx + 1 < len(items):
                next_id, next_path = items[idx + 1][1], items[idx + 1][2]
                expected_next = f"[{next_id} ->]({next_path.name})"
                if expected_next not in footer:
                    errors.append(f"{rel}: в нижней навигации ожидается '{expected_next}'")

    # Проверка кольца горизонтальных слоев на карточках -04 и -08 для номерных модулей из 12 задач
    layered_mods = [
        mod_num
        for mod_num, items in sorted(modules.items())
        if mod_num.isdigit() and [seq for seq, _, _ in items] == list(range(1, 13))
    ]
    for idx, mod_num in enumerate(layered_mods):
        is_last = idx + 1 == len(layered_mods)
        next_mod = layered_mods[0] if is_last else layered_mods[idx + 1]
        transitions = [
            (f"{mod_num}-04", f"{next_mod}-05" if is_last else f"{next_mod}-01"),
            (f"{mod_num}-08", f"{next_mod}-09" if is_last else f"{next_mod}-05"),
        ]
        for src_id, dst_id in transitions:
            src_path = card_by_id[src_id]
            dst_path = card_by_id[dst_id]
            rel_target = os.path.relpath(dst_path, start=src_path.parent).replace(os.sep, "/")
            expected_layer = f"[По слоям: {dst_id} ->]({rel_target})"
            footer = src_path.read_text(encoding="utf-8").strip().splitlines()[-1]
            if expected_layer not in footer:
                src_rel = str(src_path.relative_to(repo_dir))
                errors.append(f"{src_rel}: ожидается ссылка перехода по слоям '{expected_layer}'")

    return errors


def check_text_hygiene(text: str, label: str) -> list[str]:
    errors: list[str] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for ch, desc in FORBIDDEN_CHARS.items():
            if ch in line:
                errors.append(f"{label}:{line_no}: найден запрещенный символ: {desc}")
        m_emoji = EMOJI_RE.search(line)
        if m_emoji:
            errors.append(f"{label}:{line_no}: найдено эмодзи '{m_emoji.group(0)}'")
        for rx, desc in FORBIDDEN_PATTERNS:
            if rx.search(line):
                errors.append(f"{label}:{line_no}: найден штамп: {desc}")
    return errors


def load_all_solutions(sol_dir: Path) -> dict[str, str]:
    solutions: dict[str, str] = {}
    for sol_file in sorted(sol_dir.glob("solutions_*.sql")):
        raw = sol_file.read_text(encoding="utf-8")
        matches = list(SOLUTION_SPLIT_RE.finditer(raw))
        for idx, m in enumerate(matches):
            task_id = m.group(1)
            start = m.end()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(raw)
            sql = raw[start:end].strip()
            if not sql.endswith(";"):
                sql += ";"
            if task_id in solutions:
                raise ValueError(f"Дублируется решение для задачи {task_id} в {sol_file}")
            solutions[task_id] = sql
    return solutions


def run_in_postgres(
    repo_dir: Path,
    ddl_sql: str,
    query_sql: str | None,
    schema_name: str,
) -> str:
    # Выполняем ddl_sql дважды подряд, чтобы гарантировать идемпотентность DROP TABLE IF EXISTS
    parts = [
        "\\set ON_ERROR_STOP on",
        "\\set QUIET on",
        "\\pset footer off",
        "\\pset null 'NULL'",
        "\\pset format aligned",
        "\\pset linestyle ascii",
        "BEGIN;",
        "SET LOCAL lock_timeout = '5s';",
        "SET LOCAL client_min_messages TO warning;",
        f"CREATE SCHEMA {schema_name};",
        f"SET LOCAL search_path TO {schema_name};",
        ddl_sql,
        ddl_sql,
    ]
    if query_sql is not None:
        parts.extend(["\\set QUIET off", query_sql, "\\set QUIET on"])
    parts.extend(["ROLLBACK;", ""])

    proc = subprocess.run(
        [
            "docker",
            "compose",
            "-f",
            str(repo_dir / "docker-compose.yml"),
            "--project-directory",
            str(repo_dir),
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            "postgres",
            "-d",
            "practice",
            "--no-psqlrc",
        ],
        input="\n".join(parts),
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Ошибка PostgreSQL:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
    lines = [line.rstrip() for line in proc.stdout.strip("\n").splitlines()]
    return "\n".join(lines)


def has_bookings_big(repo_dir: Path) -> bool:
    proc = subprocess.run(
        [
            "docker",
            "compose",
            "-f",
            str(repo_dir / "docker-compose.yml"),
            "--project-directory",
            str(repo_dir),
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            "postgres",
            "-d",
            "demo",
            "--no-psqlrc",
            "-tAc",
            "SELECT COUNT(*) FROM bookings.flights;",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    return proc.returncode == 0 and proc.stdout.strip() == "214867"


def run_in_demo_bookings(repo_dir: Path, sql_script: str) -> str:
    parts = [
        "\\set ON_ERROR_STOP on",
        "\\set QUIET on",
        "\\pset footer off",
        "\\pset null 'NULL'",
        "\\pset format aligned",
        "\\pset linestyle ascii",
        "BEGIN;",
        "SET LOCAL lock_timeout = '30s';",
        "SET LOCAL client_min_messages TO warning;",
        "SET LOCAL search_path TO bookings, public;",
        sql_script,
        "ROLLBACK;",
        "",
    ]
    proc = subprocess.run(
        [
            "docker",
            "compose",
            "-f",
            str(repo_dir / "docker-compose.yml"),
            "--project-directory",
            str(repo_dir),
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            "postgres",
            "-d",
            "demo",
            "--no-psqlrc",
        ],
        input="\n".join(parts),
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Ошибка PostgreSQL (demo):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
    lines = [line.rstrip() for line in proc.stdout.strip("\n").splitlines()]
    return "\n".join(lines)


def main() -> int:
    repo_default = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Проверка документации и задач postgres-lab")
    parser.add_argument("--repo-dir", type=Path, default=repo_default)
    parser.add_argument("--solutions-dir", type=Path, default=None)
    parser.add_argument("--ddl-only", action="store_true", help="Проверить только текст и DDL+INSERT без эталонных запросов")
    parser.add_argument("--no-db", action="store_true", help="Проверить только текст и структуру карточек без подключения к PostgreSQL")
    parser.add_argument("--require-bookings", action="store_true", help="Требовать загруженную демобазу bookings (SIZE=big) для карточек qpt-*")
    parser.add_argument("--update", action="store_true", help="Обновить блоки Ожидаемый результат из вывода psql")
    parser.add_argument("--max-sql-width", type=int, default=82)
    args = parser.parse_args()

    repo_dir: Path = args.repo_dir.resolve()
    if args.solutions_dir is not None:
        sol_dir = args.solutions_dir.resolve()
        if not sol_dir.is_dir() or not any(sol_dir.glob("solutions_*.sql")):
            print(f"Ошибка: в указанном --solutions-dir ({sol_dir}) не найдены файлы solutions_*.sql.", file=sys.stderr)
            return 2
        use_solutions = not args.ddl_only
    else:
        sol_dir = repo_dir / "project" / "solutions"
        use_solutions = (not args.ddl_only) and sol_dir.is_dir() and any(sol_dir.glob("solutions_*.sql"))

    if args.update and (not use_solutions or args.no_db):
        print("Флаг --update требует подключения к PostgreSQL и папки с эталонными решениями (--solutions-dir).", file=sys.stderr)
        return 2

    solutions = load_all_solutions(sol_dir) if use_solutions else {}
    errors: list[str] = []

    md_files = sorted(
        p for p in repo_dir.rglob("*.md")
        if not any(part.startswith(".") for part in p.relative_to(repo_dir).parts)
        and p.relative_to(repo_dir).parts[0] != "solutions"
        and p.name != "my_progress.md"
    )
    for md_file in md_files:
        rel = str(md_file.relative_to(repo_dir))
        md_text = md_file.read_text(encoding="utf-8")
        errors.extend(check_text_hygiene(md_text, rel))
        errors.extend(check_markdown_links(md_file, md_text, repo_dir, rel))

    card_files = sorted(
        p for p in (repo_dir / "practice").glob("*/*.md")
        if p.name != "README.md"
    )
    if not card_files:
        errors.append("Не найдено ни одной карточки задачи в practice/*/*.md")

    seen_ids: dict[str, str] = {}
    card_by_id: dict[str, Path] = {}
    pid = os.getpid()
    demo_big_ready: bool | None = None
    skipped_demo_cards = 0
    for card_path in card_files:
        rel = str(card_path.relative_to(repo_dir))
        text = card_path.read_text(encoding="utf-8")

        m_head = CARD_HEADING_RE.search(text)
        if not m_head:
            errors.append(f"{rel}: отсутствует заголовок вида '# XX-YY. Название' или '# qpt-YY. Название'")
            continue
        task_id = m_head.group(1)
        is_qpt = task_id.startswith("qpt-")
        if task_id in seen_ids:
            errors.append(f"{rel}: дублируется код задачи {task_id} (уже есть в {seen_ids[task_id]})")
            continue
        seen_ids[task_id] = rel
        card_by_id[task_id] = card_path

        if not card_path.name.startswith(f"{task_id}-"):
            errors.append(f"{rel}: имя файла должно начинаться с '{task_id}-'")

        sql_blocks = SQL_BLOCK_RE.findall(text)
        if not sql_blocks:
            errors.append(f"{rel}: отсутствует блок ```sql ... ```")
            continue
        is_review = task_id.startswith("08-")
        expected_sql_blocks = 2 if is_review else 1
        if len(sql_blocks) != expected_sql_blocks:
            errors.append(
                f"{rel}: ожидается SQL-блоков: {expected_sql_blocks}, найдено: {len(sql_blocks)}"
            )
            continue
        ddl_sql = sql_blocks[0]
        intern_sql = sql_blocks[1] if is_review else None

        if is_qpt:
            m_forbid = READONLY_FORBIDDEN_SQL_RE.search(ddl_sql)
            if m_forbid:
                errors.append(
                    f"{rel}: SQL-блок карточки qpt-* должен содержать только исходный SELECT (найдено '{m_forbid.group(1)}')"
                )
        elif "DROP TABLE IF EXISTS" not in ddl_sql.upper() or "CASCADE" not in ddl_sql.upper():
            errors.append(f"{rel}: SQL-блок должен содержать DROP TABLE IF EXISTS ... CASCADE")

        if intern_sql is not None:
            m_forbid_intern = READONLY_FORBIDDEN_SQL_RE.search(intern_sql)
            if m_forbid_intern:
                errors.append(
                    f"{rel}: блок запроса стажера должен содержать только SELECT (найдено '{m_forbid_intern.group(1)}')"
                )

        for blk_idx, sql_blk in enumerate(sql_blocks, start=1):
            for ln, sql_line in enumerate(sql_blk.splitlines(), start=1):
                if len(sql_line) > args.max_sql_width:
                    errors.append(
                        f"{rel}: блок SQL #{blk_idx}, строка {ln} длиннее {args.max_sql_width} символов ({len(sql_line)}): {sql_line}"
                    )

        res_m = RESULT_BLOCK_RE.search(text)
        if not res_m:
            errors.append(f"{rel}: отсутствует блок '**Ожидаемый результат:**' с ```text ... ```")
            continue

        query_sql: str | None = None
        if use_solutions:
            if task_id not in solutions:
                errors.append(f"{rel}: нет эталонного запроса для {task_id} в {sol_dir}")
                continue
            query_sql = solutions[task_id]

        if args.no_db:
            continue

        if is_qpt:
            if demo_big_ready is None:
                demo_big_ready = has_bookings_big(repo_dir)
            if not demo_big_ready:
                if args.require_bookings or args.update:
                    errors.append(
                        f"{rel}: в БД demo не загружена база bookings (SIZE=big), необходимая для проверки qpt-*"
                    )
                else:
                    skipped_demo_cards += 1
                continue
            try:
                baseline_table = run_in_demo_bookings(repo_dir, ddl_sql)
                actual_table = (
                    run_in_demo_bookings(repo_dir, query_sql)
                    if query_sql is not None
                    else baseline_table
                )
            except RuntimeError as exc:
                errors.append(f"{rel}: {exc}")
                continue
            if query_sql is not None and baseline_table != actual_table:
                errors.append(
                    f"{rel}: вывод исходного запроса карточки расходится с выводом эталонного решения.\n"
                    f"--- Исходный запрос ---\n{baseline_table}\n--- Эталон ---\n{actual_table}"
                )
                continue
            should_compare_result = True
        else:
            schema_name = f"_verify_{task_id.replace('-', '_')}_{pid}"
            try:
                actual_table = run_in_postgres(repo_dir, ddl_sql, query_sql, schema_name)
                intern_table = (
                    run_in_postgres(repo_dir, ddl_sql, intern_sql, f"{schema_name}_intern")
                    if intern_sql is not None
                    else None
                )
            except RuntimeError as exc:
                errors.append(f"{rel}: {exc}")
                continue
            should_compare_result = query_sql is not None
            if intern_table is not None:
                ref_table = (
                    actual_table
                    if query_sql is not None
                    else "\n".join(line.rstrip() for line in res_m.group(2).splitlines())
                )
                if intern_table == ref_table:
                    errors.append(
                        f"{rel}: запрос стажера выдал эталонный результат (баг не проявляется на данных карточки)"
                    )
                    continue

        if should_compare_result:
            if len(actual_table.splitlines()) < 3:
                errors.append(f"{rel}: запрос вернул пустой результат")
                continue
            current_table = "\n".join(line.rstrip() for line in res_m.group(2).splitlines())
            if args.update:
                if current_table != actual_table:
                    updated = text[: res_m.start(2)] + actual_table + text[res_m.end(2) :]
                    card_path.write_text(updated, encoding="utf-8")
            elif current_table != actual_table:
                errors.append(
                    f"{rel}: таблица 'Ожидаемый результат' расходится с выводом PostgreSQL.\n"
                    f"--- В файле ---\n{current_table}\n--- PostgreSQL ---\n{actual_table}"
                )

    if card_by_id:
        errors.extend(check_practice_navigation(repo_dir, card_by_id))

    if use_solutions:
        orphan_sols = sorted(set(solutions.keys()) - set(seen_ids.keys()))
        if orphan_sols:
            errors.append(f"В {sol_dir} есть решения без карточек: {', '.join(orphan_sols)}")

    if errors:
        print(f"FAIL: найдено замечаний: {len(errors)}", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    if args.no_db:
        mode_str = "только текст и структура карточек (--no-db)"
    elif use_solutions:
        mode_str = "текст + двойной DDL + эталонные SQL-решения"
    else:
        mode_str = "текст + двойной DDL (без эталонных решений)"
    skip_note = f", пропущено без demo big: {skipped_demo_cards}" if skipped_demo_cards else ""
    print(f"OK: проверено файлов Markdown: {len(md_files)}, карточек задач: {len(card_files)} ({mode_str}{skip_note}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

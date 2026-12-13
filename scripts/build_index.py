#!/usr/bin/env python3
"""Сканирует папку works/ и создаёт works.json для сайта.

Структура: works/<Класс>/<Предмет>/<Ученик>/<файлы работ>
Запуск локально:  python3 scripts/build_index.py
На GitHub запускается автоматически при каждой загрузке файла.
"""
import json
import subprocess
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKS = ROOT / "works"

TYPES = {
    ".sb3": "scratch", ".sb2": "scratch",
    ".link": "link", ".url": "link",
    ".pptx": "slides", ".ppt": "slides", ".odp": "slides",
    ".pdf": "pdf",
    ".docx": "doc", ".doc": "doc", ".xlsx": "doc", ".xls": "doc",
    ".png": "image", ".svg": "image", ".jpg": "image", ".jpeg": "image", ".gif": "image", ".webp": "image",
    ".mp4": "video", ".webm": "video",
    ".py": "code", ".js": "code", ".java": "code", ".cpp": "code", ".c": "code",
    ".cs": "code", ".txt": "code", ".css": "code", ".json": "code",
    ".html": "web", ".htm": "web",
}
EXAMPLE_DIRS = {"образец", "образцы"}  # папка с образцом задания от учителя
IGNORE = {".gitkeep", ".ds_store", "thumbs.db", "desktop.ini", "readme.md", "описание.txt"}


def file_date(path: Path) -> str:
    """Дата последнего коммита файла (на GitHub) или дата изменения (локально)."""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", str(path)],
            cwd=ROOT, capture_output=True, text=True, timeout=10,
        ).stdout.strip()
        if out:
            return out
    except Exception:
        pass
    return date.fromtimestamp(path.stat().st_mtime).isoformat()


def nice_title(stem: str) -> str:
    return stem.replace("_", " ").replace("-", " ").strip() or stem


def read_note(folder: Path) -> str:
    note = folder / "описание.txt"
    return note.read_text(encoding="utf-8").strip() if note.exists() else ""


def natural(p: Path):
    """Сортировка «по-человечески»: 4А, 5Б, 10 класс (а не 10, 4, 5)."""
    import re
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def collect_works(sdir: Path, subject: str) -> list:
    works = []
    for f in sorted(sdir.rglob("*")):
        if (not f.is_file() or f.name.lower() in IGNORE or f.name.startswith((".", "~$"))
                or f.suffix.lower() == ".tmp"):
            continue
        kind = TYPES.get(f.suffix.lower(), "file")
        item = {
            "title": nice_title(f.stem),
            "subject": subject,
            "file": f.relative_to(ROOT).as_posix(),
            "type": kind,
            "ext": f.suffix.lower().lstrip("."),
            "date": file_date(f),
            "size": f.stat().st_size,
        }
        if kind == "link":
            url = ""
            for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = line.strip()
                if line.startswith("URL="):
                    line = line[4:]
                if line.startswith("http"):
                    url = line
                    break
            item["url"] = url
        works.append(item)
    return works


def subdirs(p: Path) -> list:
    return sorted((d for d in p.iterdir() if d.is_dir() and not d.name.startswith(".")), key=natural)


def main() -> None:
    """works/<Класс>/<Предмет>/<Ученик>/<файлы>.
    Ученик с одинаковым именем в разных предметах одного класса = один ученик."""
    classes = []
    if WORKS.exists():
        for cdir in subdirs(WORKS):
            subjects = []
            students = {}
            for subj in subdirs(cdir):
                sub = {"name": subj.name, "note": read_note(subj), "examples": []}
                subjects.append(sub)
                for sdir in subdirs(subj):
                    if sdir.name.lower() in EXAMPLE_DIRS:
                        sub["examples"] = collect_works(sdir, subj.name)
                        continue
                    st = students.setdefault(sdir.name, {"name": sdir.name, "notes": {}, "subjects": [], "works": []})
                    st["subjects"].append(subj.name)
                    note = read_note(sdir)
                    if note:
                        st["notes"][subj.name] = note
                    st["works"].extend(collect_works(sdir, subj.name))
            for st in students.values():
                st["works"].sort(key=lambda w: w["date"], reverse=True)
            # порядок как в файле список.txt класса (если его нет — по алфавиту)
            order_file = cdir / "список.txt"
            order = []
            if order_file.exists():
                order = [l.strip() for l in order_file.read_text(encoding="utf-8").splitlines() if l.strip()]
            pos = {n: i for i, n in enumerate(order)}
            ordered = [students[k] for k in sorted(students, key=lambda n: (pos.get(n, len(pos)), n.lower()))]
            classes.append({"name": cdir.name, "note": read_note(cdir),
                            "subjects": subjects, "students": ordered})

    data = {"generated": datetime.now().strftime("%Y-%m-%d %H:%M"), "classes": classes}
    (ROOT / "works.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    total = sum(len(s["works"]) for c in classes for s in c["students"])
    print(f"works.json: классов {len(classes)}, работ {total}")


if __name__ == "__main__":
    main()

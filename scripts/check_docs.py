import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DOCUMENTS = [
    "README.md",
    "docs/ru/README.md",
]

for language in ("en", "ru"):
    for name in ("SKILLS", "PROJECTS", "IDEAS", "PRINCIPLES"):
        DOCUMENTS.append(f"docs/{language}/{name}.md")

ASSETS = [
    "assets/logo.png",
    "assets/banner.png",
]

errors = []


def check_files():
    for name in DOCUMENTS + ASSETS:
        path = ROOT / name

        if not path.is_file():
            errors.append(f"Missing file: {name}")
        elif path.stat().st_size == 0:
            errors.append(f"Empty file: {name}")
        else:
            print(f"[OK] {name}")


def check_links():
    pattern = r"!?\[[^\]]*\]\(([^)]+)\)"

    for name in DOCUMENTS:
        path = ROOT / name

        if not path.is_file():
            continue

        content = path.read_text(encoding="utf-8")

        for target in re.findall(pattern, content):
            if target.startswith(("https://", "http://", "#")):
                continue

            target = target.split("#", 1)[0]
            destination = (path.parent / target).resolve()

            if not destination.is_relative_to(ROOT):
                errors.append(f"External path: {name} -> {target}")
            elif not destination.exists():
                errors.append(f"Broken link: {name} -> {target}")


def check_translation(name, pattern, expected):
    results = []

    for language in ("en", "ru"):
        path = ROOT / "docs" / language / name

        if not path.is_file():
            return

        content = path.read_text(encoding="utf-8")
        rows = re.findall(pattern, content, re.MULTILINE)

        if len(rows) != expected:
            errors.append(
                f"{language}/{name}: expected {expected} rows, "
                f"found {len(rows)}"
            )

        results.append(rows)

    if results[0] != results[1]:
        errors.append(f"Translation mismatch: {name}")
    elif all(len(rows) == expected for rows in results):
        print(f"[OK] Translation tables: {name}")


def main():
    print("=== DOCUMENTATION VALIDATOR 0.1 ===")
    print()

    check_files()
    check_links()

    check_translation(
        "SKILLS.md",
        r"^\| .+ \| [0-4] — (?:Planned|Beginner|Practicing|Independent|Advanced) \|$",
        25,
    )

    check_translation(
        "PROJECTS.md",
        r"^\| .+ \| (?:ACTIVE|CONCEPT|ARCHIVED) \|$",
        6,
    )

    print()

    if errors:
        for error in errors:
            print(f"[ERROR] {error}")

        print(f"\nRESULT: FAIL ({len(errors)} errors)")
        return 1

    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())

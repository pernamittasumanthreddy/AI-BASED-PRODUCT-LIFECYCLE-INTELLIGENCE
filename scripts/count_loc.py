"""Measure actual meaningful source LOC across the repository (excluding deps, migrations, builds, datasets)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {
    "node_modules", ".git", "__pycache__", "dist", "build", ".pytest_cache",
    "migrations", "datasets", "models", "reports", "media", "staticfiles", "venv", ".venv",
}
EXT_MAP = {
    ".py": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript (TSX)",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".css": "CSS",
    ".html": "HTML",
    ".md": "Markdown Docs",
}


def count_file(path: Path) -> int:
    count = 0
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        count += 1
    return count


def main() -> None:
    totals: dict[str, int] = {}
    test_loc = 0
    files_counted = 0
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(part in EXCLUDE_DIRS for part in p.parts):
            continue
        lang = EXT_MAP.get(p.suffix.lower())
        if not lang:
            continue
        loc = count_file(p)
        files_counted += 1
        totals[lang] = totals.get(lang, 0) + loc
        if "test" in p.name.lower() or "tests" in p.parts:
            test_loc += loc

    code_total = sum(v for k, v in totals.items() if k != "Markdown Docs")
    print(f"Files counted: {files_counted}")
    for lang, val in sorted(totals.items(), key=lambda x: -x[1]):
        print(f"  {lang:<20} {val:>7}")
    print("-" * 30)
    print(f"  {'Test LOC (subset)':<20} {test_loc:>7}")
    print(f"  {'Source Code LOC':<20} {code_total:>7}")


if __name__ == "__main__":
    main()

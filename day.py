"""Create today's log from the template and refresh the stats table in README.md.

Usage:
    python day.py            # today's log
    python day.py 2026-12-21 # a log for a specific date (catch-up)
"""
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOGS = ROOT / "logs"
TEMPLATE = ROOT / "templates" / "daily.md"
README = ROOT / "README.md"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def logged_dates():
    days = []
    for f in LOGS.rglob("*.md"):
        if DATE_RE.match(f.stem):
            days.append(date.fromisoformat(f.stem))
    return sorted(set(days))


def streaks(days):
    if not days:
        return 0, 0
    longest = run = 1
    for prev, cur in zip(days, days[1:]):
        run = run + 1 if cur - prev == timedelta(days=1) else 1
        longest = max(longest, run)
    # current streak counts only if the last entry is today or yesterday
    current = run if (date.today() - days[-1]).days <= 1 else 0
    return current, longest


def update_readme(days):
    current, longest = streaks(days)
    last = days[-1].isoformat() if days else "—"
    table = (
        "<!-- STATS:START -->\n"
        "| Days logged | Current streak | Longest streak | Last entry |\n"
        "|---|---|---|---|\n"
        f"| {len(days)} | {current} 🔥 | {longest} | {last} |\n"
        "<!-- STATS:END -->"
    )
    text = README.read_text(encoding="utf-8")
    text = re.sub(r"<!-- STATS:START -->.*?<!-- STATS:END -->", table, text, flags=re.S)
    README.write_text(text, encoding="utf-8")
    return current, longest


def main():
    day = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
    path = LOGS / f"{day:%Y}" / f"{day:%m}" / f"{day.isoformat()}.md"

    if path.exists():
        print(f"Already exists: {path.relative_to(ROOT)}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        day_number = len([d for d in logged_dates() if d < day]) + 1
        body = TEMPLATE.read_text(encoding="utf-8")
        body = body.replace("{date}", day.isoformat()).replace("{day}", str(day_number))
        path.write_text(body, encoding="utf-8")
        print(f"Created: {path.relative_to(ROOT)}  (Day {day_number})")

    days = logged_dates()
    current, longest = update_readme(days)
    print(f"Days logged: {len(days)} | Current streak: {current} | Longest: {longest}")


if __name__ == "__main__":
    main()

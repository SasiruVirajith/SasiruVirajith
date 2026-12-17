"""Draws the Activity section from public GitHub data.

Runs daily in .github/workflows/activity.yml. Locally:  python tools/build_activity.py
"""
import json
import os
import re
import urllib.request
from datetime import date
from pathlib import Path

from design import HEADER_H, THEMES, header, svg, text, text_width

USER = os.environ.get("GITHUB_USER", "SasiruVirajith")
OUT = Path(__file__).resolve().parent.parent / "assets"


def fetch(url):
    headers = {"User-Agent": "profile-activity"}
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode()


def contributions():
    """Returns {(row, col): (date, level, count)} from the public contribution calendar."""
    html = fetch(f"https://github.com/users/{USER}/contributions")
    days = {}
    for m in re.finditer(r'<td[^>]*?data-date="([\d-]+)"[^>]*?id="contribution-day-component-(\d+)-(\d+)"[^>]*?data-level="(\d)"', html):
        d, row, col, level = m.groups()
        days[f"contribution-day-component-{row}-{col}"] = [date.fromisoformat(d), int(row), int(col), int(level), 0]
    for m in re.finditer(r'<tool-tip[^>]*for="(contribution-day-component-\d+-\d+)"[^>]*>(\d+) contributions? on', html):
        if m.group(1) in days:
            days[m.group(1)][4] = int(m.group(2))
    if not days:
        raise SystemExit("No contribution data found; GitHub may have changed the page.")
    return sorted(days.values())


def current_streak(days):
    counts = [c for *_, c in days]
    i = len(counts) - 1
    if counts and counts[-1] == 0:  # today may simply not have activity yet
        i -= 1
    run = 0
    while i >= 0 and counts[i]:
        run, i = run + 1, i - 1
    return run


def api(path):
    return json.loads(fetch(f"https://api.github.com/{path}"))


def summary(days):
    """Contribution volume and momentum from the calendar; the rest from the GitHub API."""
    counts = [c for *_, c in days]
    streak = current_streak(days)
    repos = api(f"users/{USER}/repos?type=owner&per_page=100")
    stars = sum(r["stargazers_count"] for r in repos if not r["fork"])
    merged = api(f"search/issues?q=author:{USER}+type:pr+is:merged+-user:{USER}&per_page=1")["total_count"]
    day = lambda n: "day" if n == 1 else "days"
    return [(f"{sum(counts):,}", "", "Contributions, last 12 months"),
            (f"{sum(counts[-90:]):,}", "", "In the last 90 days"),
            (f"{streak}", day(streak), "Current streak"),
            (f"{len(repos)}", "", "Public repositories"),
            (f"{stars}", "", "Stars on my repositories"),
            (f"{merged}", "", "Merged PRs to other repos")]


def render(t, metrics):
    """The portfolio's "Proof of work.": six facts in a three-column grid of hairline rows."""
    W, top, cols, row_h = 1200, HEADER_H, 3, 146
    out = [header("Proof of work.", t, right="Updated daily from GitHub")]
    col_w = W / cols
    for i, (value, unit, label) in enumerate(metrics):
        r, c = divmod(i, cols)
        x, y = c * col_w, top + r * row_h
        vw = text_width(value, 56, 700, -0.04)
        out.append(text(x - 2, y + 88, value, 56, t["accent"] if i == 0 else t["ink"], 700, -0.04))
        if unit:
            out.append(text(x + vw + 8, y + 88, unit, 21, t["muted"], 500))
        out.append(text(x, y + 120, label.upper(), 15, t["faint"], 500, 0.08, mono=True))
    rows = -(-len(metrics) // cols)
    for r in range(1, rows):
        out.append(f'<rect y="{top + r * row_h}" width="{W}" height="1" fill="{t["line"]}"/>')
    alt = "Proof of work. " + ", ".join(f"{l}: {v} {u}".strip() for v, u, l in metrics) + "."
    return svg(W, top + rows * row_h, alt, "".join(out))


def main():
    days = contributions()
    metrics = summary(days)
    for name, t in THEMES.items():
        (OUT / f"activity-{name}.svg").write_text(render(t, metrics), encoding="utf-8")
    print(", ".join(f"{l}: {v} {u}".strip() for v, u, l in metrics))


if __name__ == "__main__":
    main()

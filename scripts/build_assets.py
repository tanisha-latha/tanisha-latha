"""Build assets/languages.svg, the "Most Used Languages" card in the README.

    GITHUB_TOKEN=... python scripts/build_assets.py

Any token works for public repos. Set INCLUDE_PRIVATE=1 with a personal token
that can read your private repos to count those too.
"""

import json
import os
import urllib.request
from html import escape
from pathlib import Path

USER = "tanisha-latha"
OUT = Path(__file__).resolve().parent.parent / "assets" / "languages.svg"

# Same colours the old github-readme-stats card used.
BG = "#051a2b"
TITLE = "#c084fc"
TEXT = "#7dd3c0"
SANS = "'Segoe UI',Ubuntu,'Helvetica Neue',Sans-Serif"

# Markup and styling files inflate byte counts without saying much about the work.
EXCLUDED = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Makefile", "Dockerfile", "Shell", "Batchfile", "PowerShell"}

# GitHub linguist colours.
COLORS = {
    "Python": "#3572A5",
    "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6",
    "Java": "#b07219",
    "Vue": "#41b883",
    "R": "#198CE7",
    "SQL": "#e38c00",
    "Go": "#00ADD8",
    "Rust": "#dea584",
    "C++": "#f34b7d",
    "Kotlin": "#A97BFF",
    "Svelte": "#ff3e00",
}


def api(path: str, token: str):
    req = urllib.request.Request(f"https://api.github.com{path}")
    req.add_header("Accept", "application/vnd.github+json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def totals() -> dict[str, int]:
    token = os.environ.get("GITHUB_TOKEN", "")
    if os.environ.get("INCLUDE_PRIVATE") == "1":
        repos = api("/user/repos?affiliation=owner&per_page=100", token)
    else:
        repos = api(f"/users/{USER}/repos?type=owner&per_page=100", token)
    out: dict[str, int] = {}
    for repo in repos:
        if repo["fork"] or repo["name"] == USER:
            continue
        for lang, size in api(f"/repos/{repo['full_name']}/languages", token).items():
            if lang not in EXCLUDED:
                out[lang] = out.get(lang, 0) + size
    return out


def main() -> None:
    t = totals()
    total = sum(t.values())
    top = sorted(t.items(), key=lambda kv: -kv[1])
    if len(top) > 6:
        top = top[:5] + [("Other", sum(v for _, v in top[5:]))]

    w = 320
    rows = (len(top) + 1) // 2
    h = 90 + rows * 25
    bar_x, bar_y, bar_w = 25, 55, w - 50

    segs, x = [], bar_x
    for lang, size in top:
        sw = bar_w * size / total
        segs.append(f'<rect x="{x:.2f}" y="{bar_y}" width="{sw + 0.5:.2f}" height="8" fill="{COLORS.get(lang, "#8b949e")}"/>')
        x += sw

    legend = []
    for i, (lang, size) in enumerate(top):
        lx = 25 + (i % 2) * 140
        ly = 92 + (i // 2) * 25
        legend.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{COLORS.get(lang, "#8b949e")}"/>')
        legend.append(f'<text x="{lx + 17}" y="{ly}" class="lang">{escape(lang)} {100 * size / total:.1f}%</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Most used languages">
  <style>
    .title {{ font: 600 18px {SANS}; fill: {TITLE}; }}
    .lang {{ font: 400 11px {SANS}; fill: {TEXT}; }}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="4.5" fill="{BG}"/>
  <text x="25" y="35" class="title">Most Used Languages</text>
  <clipPath id="bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="8" rx="5"/></clipPath>
  <g clip-path="url(#bar)">{"".join(segs)}</g>
  {chr(10).join("  " + l for l in legend).strip()}
</svg>
"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote {OUT.name}: " + ", ".join(f"{k} {100 * v / total:.1f}%" for k, v in top))


if __name__ == "__main__":
    main()

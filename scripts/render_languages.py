"""Draw assets/languages.svg from the languages of the owner's public repositories.

Run weekly by .github/workflows/profile.yml. Only public, non-fork repositories
are read. Notebooks, markup and build files are left out because their byte
counts say little about the code written (notebook outputs alone can dwarf it).
"""

import time
from collections import Counter
from datetime import datetime, timezone
from urllib.error import URLError

from profile_theme import FAINT, MONO, MUTED, SANS, TEXT, esc, frame, svg, traces
from update_profile import OWNER, ROOT, fetch

IGNORED = {
    "Jupyter Notebook", "HTML", "CSS", "SCSS", "TeX", "Makefile", "CMake",
    "Dockerfile", "Procfile", "Batchfile", "PowerShell", "Shell",
}
PALETTE = ["#55dacf", "#f4af6f", "#73baff", "#f27da2", "#a8d672", "#b59cf5", "#f2d96b"]
OTHER = "#56717e"
TOP = len(PALETTE)
WIDTH, HEIGHT = 900, 178


def fetch_retry(path, **params):
    for attempt in range(4):
        try:
            return fetch(path, **params)
        except URLError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def collect():
    repos = [
        repo for repo in fetch_retry(f"/users/{OWNER}/repos", type="owner", per_page=100)
        if not (repo["private"] or repo["fork"] or repo["archived"])
    ]
    totals, used_in = Counter(), Counter()
    for repo in repos:
        for language, size in fetch_retry(f"/repos/{repo['full_name']}/languages").items():
            if language not in IGNORED:
                totals[language] += size
                used_in[language] += 1
    return len(repos), totals, used_in


def render(repo_count, totals, used_in):
    grand = sum(totals.values()) or 1
    ranked = totals.most_common()
    shown = ranked[:TOP]
    rest = sum(size for _, size in ranked[TOP:])
    segments = [(name, size, PALETTE[i]) for i, (name, size) in enumerate(shown)]
    if rest:
        segments.append((f"Other ({len(ranked) - TOP})", rest, OTHER))

    stamp = datetime.now(timezone.utc).strftime("%d %b %Y")
    parts = [
        frame(WIDTH, HEIGHT),
        traces(WIDTH - 170, 16, count=3, length=120),
        f'<text x="30" y="44" font-family="{SANS}" font-size="22" font-weight="600" fill="{TEXT}">Languages I write</text>',
        f'<text x="30" y="68" font-family="{SANS}" font-size="13.5" fill="{MUTED}">'
        f"{repo_count} public repositories · {len(totals)} languages · updated {stamp}</text>",
    ]

    x0, bar_w, bar_y = 30, WIDTH - 60, 86
    parts.append(f'<clipPath id="bar"><rect x="{x0}" y="{bar_y}" width="{bar_w}" height="12" rx="6"/></clipPath>')
    parts.append(f'<g clip-path="url(#bar)"><rect x="{x0}" y="{bar_y}" width="{bar_w}" height="12" fill="#1a2d38"/>')
    x = x0
    for index, (_, size, color) in enumerate(segments):
        w = bar_w * size / grand
        gap = 2 if index < len(segments) - 1 else 0
        parts.append(f'<rect x="{x:.2f}" y="{bar_y}" width="{max(w - gap, 1):.2f}" height="12" fill="{color}"/>')
        x += w
    parts.append("</g>")

    column = bar_w / 4
    for index, (name, size, color) in enumerate(segments):
        cx = x0 + (index % 4) * column
        cy = 128 + (index // 4) * 28
        share = 100 * size / grand
        label = name if name.startswith("Other") else f"{name}"
        repos = "" if name.startswith("Other") else f" · {used_in[name]} repo{'s' if used_in[name] != 1 else ''}"
        parts.append(
            f'<rect x="{cx}" y="{cy - 10}" width="10" height="10" rx="2" fill="{color}"/>'
            f'<text x="{cx + 18}" y="{cy}" font-family="{SANS}" font-size="14" fill="{TEXT}">{esc(label)}'
            f'<tspan font-family="{MONO}" font-size="12" fill="{MUTED}">  {share:.1f}%</tspan>'
            f'<tspan font-size="11.5" fill="{FAINT}">{repos}</tspan></text>'
        )

    summary = ", ".join(f"{name} {100 * size / grand:.0f}%" for name, size, _ in segments)
    return svg(WIDTH, HEIGHT, "".join(parts), f"Languages across public repositories: {summary}")


def main():
    (ROOT / "assets" / "languages.svg").write_text(render(*collect()), encoding="utf-8")


if __name__ == "__main__":
    main()

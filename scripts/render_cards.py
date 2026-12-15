"""Draw the featured project cards in assets/cards/.

Edit PROJECTS and run `python3 scripts/render_cards.py`. Each card is a plain
SVG; the README links each image to its project.
"""

import textwrap
from pathlib import Path

from profile_theme import AMBER, FRAME, MONO, MUTED, SANS, TEAL, TEXT, esc, frame, svg, traces

PROJECTS = [
    {
        "file": "aca-simulation-lab",
        "kicker": "Computer architecture",
        "title": "ACA Simulation Lab",
        "text": "An interactive lab for comparing Scoreboarding and Tomasulo scheduling, "
                "testing cache replacement policies, and exploring MESI coherence and "
                "false sharing with configurable traces.",
        "tags": ["React", "TypeScript", "Python", "FastAPI"],
    },
    {
        "file": "lensecho",
        "kicker": "Wearables · iOS",
        "title": "LensEcho",
        "text": "An iPhone and Apple Watch companion for Ray-Ban Meta Gen 3. It sends "
                "glasses photos to Codex, plays spoken replies over Bluetooth, syncs answers "
                "to the watch, and handles Persian voice follow-ups.",
        "tags": ["Swift", "watchOS", "Meta Wearables SDK", "Node.js", "Piper"],
    },
    {
        "file": "inkedlin",
        "kicker": "Full stack · team project",
        "title": "InkedLin",
        "text": "A professional networking app with profiles, a feed, comments, messaging, "
                "and job listings. I worked on the Java server, PostgreSQL access, and post "
                "handling behind the JavaFX desktop client.",
        "tags": ["Java", "JavaFX", "PostgreSQL", "Maven"],
    },
    {
        "file": "nava",
        "kicker": "Android · team project",
        "title": "Nava",
        "text": "A team Android app for music streaming and messaging. I built paginated "
                "search, playback and playlist interactions, and real-time conversations.",
        "tags": ["Kotlin", "Jetpack Compose", "Media3", "Supabase"],
    },
]

WIDTH, HEIGHT = 440, 244
PAD = 26
WRAP = 52
CHAR = 6.6  # forced advance of one tag character  # characters per line at 14px in a 388px column
ROOT = Path(__file__).resolve().parents[1]


def arrow(x, y):
    return (
        f'<path d="M{x} {y + 12} L{x + 12} {y} M{x + 3} {y} H{x + 12} V{y + 9}" '
        f'fill="none" stroke="{TEAL}" stroke-width="2" stroke-linecap="square"/>'
    )


def pills(tags, y):
    parts, x = [], PAD
    for tag in tags:
        w = round(len(tag) * CHAR + 14)
        if x + w > WIDTH - PAD:
            break
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="6" fill="#132c36" stroke="#2a5f62"/>'
            f'<text x="{x + w / 2}" y="{y + 16}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="11" fill="#9eeae1" textLength="{len(tag) * CHAR}" lengthAdjust="spacingAndGlyphs">{esc(tag)}</text>'
        )
        x += w + 6
    return "".join(parts)


def card(index, project):
    lines = textwrap.wrap(project["text"], WRAP)
    if len(lines) > 4:
        raise ValueError(f"{project['title']}: description needs {len(lines)} lines, max 4")
    body = "".join(
        f'<tspan x="{PAD}" dy="{0 if i == 0 else 20}">{esc(line)}</tspan>' for i, line in enumerate(lines)
    )
    parts = [
        frame(WIDTH, HEIGHT, cut=12),
        traces(WIDTH - 150, 18, count=2, length=70),
        f'<rect x="{PAD}" y="30" width="3" height="11" fill="{AMBER}"/>',
        f'<text x="{PAD + 10}" y="40" font-family="{MONO}" font-size="11" letter-spacing="1.6" fill="{AMBER}">'
        f'{index + 1:02d}  {esc(project["kicker"].upper())}</text>',
        arrow(WIDTH - PAD - 12, 30),
        f'<text x="{PAD}" y="74" font-family="{SANS}" font-size="23" font-weight="650" fill="{TEXT}">{esc(project["title"])}</text>',
        f'<line x1="{PAD}" y1="88" x2="{PAD + 36}" y2="88" stroke="{FRAME}" stroke-width="2"/>',
        f'<text x="{PAD}" y="114" font-family="{SANS}" font-size="14" fill="{MUTED}">{body}</text>',
        pills(project["tags"], HEIGHT - PAD - 24),
    ]
    alt = f'{project["title"]}: {project["text"]} Built with {", ".join(project["tags"])}.'
    return svg(WIDTH, HEIGHT, "".join(parts), alt)


def main():
    out = ROOT / "assets" / "cards"
    out.mkdir(parents=True, exist_ok=True)
    for index, project in enumerate(PROJECTS):
        (out / f"{project['file']}.svg").write_text(card(index, project), encoding="utf-8")


if __name__ == "__main__":
    main()

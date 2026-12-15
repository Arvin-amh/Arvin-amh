"""Draw the typing line under the banner.

Edit LINES and run `python3 scripts/render_typing.py` to regenerate
assets/typing.svg (animated) and assets/typing-static.svg (reduced motion).
Plain SVG with SMIL, so it needs no fonts, scripts or outside services.
"""

from pathlib import Path

from profile_theme import AMBER, FAINT, MONO, TEXT, esc, frame, svg, traces

LINES = [
    "Head TA @ Amirkabir University of Technology",
    "Building processor & cache simulators",
    "iPhone + Apple Watch companion for Ray-Ban Meta",
    "Systems · Embedded · Mobile · Desktop",
    "Teaching computer systems with hands-on code",
]

WIDTH, HEIGHT = 900, 64
SIZE, CHAR = 20, 12  # font size and the fixed advance forced with textLength
X0, BASE = 66, 39
TYPE, DELETE, HOLD, GAP = 0.055, 0.022, 1.9, 0.35
ROOT = Path(__file__).resolve().parents[1]


def timeline():
    """(time, visible characters, line index) at every discrete step."""
    steps, t = [], 0.0
    for index, line in enumerate(LINES):
        n = len(line)
        for c in range(n + 1):
            steps.append((t, c, index))
            t += TYPE if c < n else HOLD
        for c in range(n - 1, -1, -1):
            steps.append((t, c, index))
            t += DELETE if c else GAP
    return steps, t


def animate(attribute, values, times, total):
    key_times = ";".join(f"{v / total:.5f}" for v in times)
    return (
        f'<animate attributeName="{attribute}" values="{";".join(values)}" keyTimes="{key_times}" '
        f'dur="{total:.3f}s" calcMode="discrete" repeatCount="indefinite"/>'
    )


def chrome(body):
    prompt = f'<text x="38" y="{BASE}" font-family="{MONO}" font-size="{SIZE}" font-weight="700" fill="{AMBER}">›</text>'
    label = f'<text x="{WIDTH - 34}" y="{BASE - 1}" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{FAINT}">~/arvin-amh</text>'
    return frame(WIDTH, HEIGHT, cut=10) + traces(WIDTH - 250, 14, count=2, length=90) + prompt + label + body


def text(index, line, extra=""):
    return (
        f'<text x="{X0}" y="{BASE}" font-family="{MONO}" font-size="{SIZE}" fill="{TEXT}" '
        f'textLength="{len(line) * CHAR}" lengthAdjust="spacing" xml:space="preserve">{esc(line)}{extra}</text>'
    )


def animated():
    steps, total = timeline()
    times = [t for t, _, _ in steps]
    widths = animate("width", [str(c * CHAR) for _, c, _ in steps], times, total)
    cursor_x = animate("x", [str(X0 + c * CHAR + 2) for _, c, _ in steps], times, total)
    lines = []
    for index, line in enumerate(LINES):
        shown = ["visible" if i == index else "hidden" for _, _, i in steps]
        lines.append(text(index, line, animate("visibility", shown, times, total)))
    body = (
        f'<defs><clipPath id="typed"><rect x="{X0}" y="10" width="0" height="44">{widths}</rect></clipPath></defs>'
        f'<g clip-path="url(#typed)">{"".join(lines)}</g>'
        f'<rect x="{X0 + 2}" y="{BASE - 17}" width="11" height="21" fill="{AMBER}">{cursor_x}'
        f'<animate attributeName="opacity" values="1;0.15" dur="1s" calcMode="discrete" repeatCount="indefinite"/></rect>'
    )
    return svg(WIDTH, HEIGHT, chrome(body), " · ".join(LINES))


def static():
    line = LINES[0]
    body = text(0, line) + f'<rect x="{X0 + len(line) * CHAR + 2}" y="{BASE - 17}" width="11" height="21" fill="{AMBER}"/>'
    return svg(WIDTH, HEIGHT, chrome(body), " · ".join(LINES))


def main():
    (ROOT / "assets" / "typing.svg").write_text(animated(), encoding="utf-8")
    (ROOT / "assets" / "typing-static.svg").write_text(static(), encoding="utf-8")


if __name__ == "__main__":
    main()

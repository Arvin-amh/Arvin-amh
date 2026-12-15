"""Shared colors and SVG helpers so every generated asset matches the arcade banner."""

from html import escape

BG = "#0c1820"
PANEL = "#101e29"
FRAME = "#2f9e94"
FRAME_DIM = "#28434b"
TRACE = "#1f3a42"
TEAL = "#55dacf"
AMBER = "#f4af6f"
TEXT = "#edf5f8"
MUTED = "#adbecb"
FAINT = "#6f8794"

SANS = "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def esc(value):
    return escape(value, quote=True)


def frame(width, height, cut=12, inset=1.5):
    """A chamfered panel with amber corner pixels, like the banner's border."""
    a, b = inset, cut + inset
    w, h = width - inset, height - inset
    points = f"{b},{a} {w - cut},{a} {w},{b} {w},{h - cut} {w - cut},{h} {b},{h} {a},{h - cut} {a},{b}"
    pixels = "".join(
        f'<rect x="{x}" y="{y}" width="4" height="4" fill="{AMBER}"/>'
        for x, y in ((cut + 8, 8), (width - cut - 12, 8), (cut + 8, height - 12), (width - cut - 12, height - 12))
    )
    return (
        f'<polygon points="{points}" fill="{PANEL}" stroke="{FRAME}" stroke-width="1.5"/>'
        f"{pixels}"
    )


def traces(x, y, count=3, length=110):
    """Faint circuit traces for the top-right corner of a panel."""
    parts = []
    for n in range(count):
        oy, ox = y + 10 * n, x + 12 * n
        parts.append(
            f'<path d="M{ox} {oy} h18 l12 12 h{length - 30 - 12 * n}" fill="none" stroke="{TRACE}" stroke-width="1.5"/>'
            f'<circle cx="{ox}" cy="{oy}" r="2.2" fill="none" stroke="{FRAME_DIM}" stroke-width="1.2"/>'
        )
    return "".join(parts)


def svg(width, height, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>{body}</svg>\n"
    )

"""Small helpers shared by the SVG picture scripts in this folder, so the pictures share one look.

Icons are embedded in the SVG as data URIs, so each picture is a single self-contained file.
"""
import base64
import io
from html import escape
from pathlib import Path

import diagrams
from PIL import Image

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "images"
LOGOS = HERE / "logos"
MATERIAL = LOGOS / "material"   # file and folder icons from the Material Icon Theme (MIT)
ICONS = Path(diagrams.__file__).resolve().parent.parent / "resources"

INK, MUTED, LINE = "#1F2328", "#57606A", "#D0D7DE"
GREEN, BLUE, ORANGE, RED, GREY = "#2E7D32", "#4285F4", "#E8890C", "#C62828", "#6B7280"
TINT = {GREEN: "#E6F4EA", BLUE: "#E8F0FE", ORANGE: "#FFF4E8", RED: "#FDECEA", GREY: "#F3F4F6"}
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def icon_data(spec):
    """Embed an icon as a data URI: SVG icons as they are, PNGs resized so the SVG stays light."""
    path = spec if isinstance(spec, Path) else ICONS / spec
    if path.suffix == ".svg":
        return "data:image/svg+xml;base64," + base64.b64encode(path.read_bytes()).decode()
    img = Image.open(path).convert("RGBA")
    img.thumbnail((96, 96))
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def image(x, y, size, spec, height=None):
    return (f'<image x="{x}" y="{y}" width="{size}" height="{height or size}" '
            f'preserveAspectRatio="xMidYMid meet" href="{icon_data(spec)}"/>')


def text(x, y, s, size=13, weight=400, fill=INK, anchor="start", family=SANS, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def rect(x, y, w, h, fill="#fff", stroke=LINE, width=1.5, rx=10, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{width}"{d}/>')


def badge(cx, cy, label, fill=INK):
    """A small numbered circle."""
    return (f'<circle cx="{cx}" cy="{cy}" r="11" fill="{fill}"/>'
            + text(cx, cy + 4.5, label, size=12, weight=700, fill="#fff", anchor="middle"))


def card(x, y, w, h, title, lines=(), colour=GREY, icon=None, num=None, fill=None):
    """A rounded card: optional icon on the left, a bold title, then smaller lines of text."""
    out = [rect(x, y, w, h, fill=fill or "#fff", stroke=colour, width=1.8)]
    tx = x + 14
    if icon is not None:
        out.append(image(x + 12, y + (h - 30) / 2, 30, icon))
        tx = x + 52
    block = 18 + 16 * len(lines)
    ty = y + (h - block) / 2 + 14
    out.append(text(tx, ty, title, size=14, weight=700))
    for i, line in enumerate(lines):
        out.append(text(tx, ty + 18 + 16 * i, line, size=12.5, fill=MUTED))
    if num is not None:
        out.append(badge(x, y, str(num)))
    return "".join(out)


def markers():
    """Arrowheads, one per colour used for lines."""
    out = ["<defs>"]
    for name, colour in (("grey", "#8C959F"), ("red", RED), ("green", GREEN), ("blue", BLUE), ("orange", ORANGE)):
        out.append(f'<marker id="a-{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                   f'orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="{colour}"/></marker>')
    out.append("</defs>")
    return "".join(out)


def line(d, colour="#8C959F", marker="grey", dash=None, width=1.8):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}"{ds} '
            f'marker-end="url(#a-{marker})"/>')


def document(width, height, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">'
            + markers()
            + rect(0.75, 0.75, width - 1.5, height - 1.5, fill="#fff", stroke=LINE, width=1.5, rx=12)
            + "".join(body) + "</svg>")


def write(name, svg):
    path = IMAGES / name
    path.write_text(svg)
    print(f"wrote {path}")

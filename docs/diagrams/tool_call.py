"""Generates docs/images/tool-call.svg: what happens on one tool call (drawing helpers in svgkit.py).

    pip install diagrams pillow
    python docs/diagrams/tool_call.py
"""
from svgkit import (BLUE, GREEN, GREY, LINE, LOGOS, MATERIAL, MONO, MUTED, ORANGE, RED, TINT, badge, document,
                    image, line, rect, text, write)

WIDTH = 1000
# participants: (centre x, title, subtitle, icons)
PEOPLE = [
    (110, "MCP client", "Claude Code, Codex, ...", [MATERIAL / "robot.svg"]),
    (305, "server.py", "FastMCP, stdio", [LOGOS / "fastmcp.png"]),
    (500, "Worker thread", "off the event loop", [MATERIAL / "console.svg"]),
    (695, "Safety checks", "before any cloud call", [MATERIAL / "verified.svg"]),
    (890, "Cloud API", "GCP or AWS", [LOGOS / "google-cloud-icon.png", LOGOS / "aws.png"]),
]
X = {name: x for x, name, *_ in PEOPLE}
CARD_W, CARD_H, TOP = 172, 96, 22
LIFE_TOP = TOP + CARD_H

# (from, to, label lines, colour, dashed)
STEPS = [
    ("MCP client", "server.py", ["call a tool, e.g.", 'bq_query(sql, env="prod")'], "grey", False),
    ("server.py", "Worker thread", ["hand it to a worker thread"], "grey", False),
    ("Worker thread", "Safety checks", ["resolve env, then SQL guard,", "time window, identifiers"], "grey", False),
    ("Safety checks", "MCP client", ["isError = true, with a clear reason"], "red", True),
    ("Worker thread", "Cloud API", ["dry run, then query or list (paginated)"], "green", False),
    ("Cloud API", "Worker thread", ["rows or items"], "green", True),
    ("Worker thread", "MCP client", ["JSON, plus a note if results were cut off"], "green", True),
]
ROWS = [180, 232, 292, 352, 424, 474, 524]
BANDS = [("rejected", RED, 318, 372), ("allowed", GREEN, 388, 550)]
HEIGHT = 574
COLOURS = {"grey": "#8C959F", "red": RED, "green": GREEN}


def header(cx, title, subtitle, icons):
    x = cx - CARD_W / 2
    out = [rect(x, TOP, CARD_W, CARD_H, fill="#fff", stroke=LINE, width=1.5, rx=12)]
    total = 34 * len(icons) + 8 * (len(icons) - 1)
    ix = cx - total / 2
    for icon in icons:
        out.append(image(ix, TOP + 12, 34, icon))
        ix += 42
    out.append(text(cx, TOP + 66, title, size=14, weight=700, anchor="middle"))
    out.append(text(cx, TOP + 84, subtitle, size=11.5, fill=MUTED, anchor="middle"))
    return "".join(out)


def build():
    body = []
    for name, colour, y1, y2 in BANDS:
        body.append(rect(16, y1, WIDTH - 32, y2 - y1, fill=TINT[colour], stroke="none", width=0, rx=10))
        body.append(text(28, y1 + 18, name.upper(), size=11, weight=700, fill=colour, extra='letter-spacing="1"'))
    for cx, *_ in PEOPLE:
        body.append(f'<line x1="{cx}" y1="{LIFE_TOP}" x2="{cx}" y2="{HEIGHT - 18}" stroke="{LINE}" '
                    f'stroke-width="1.5" stroke-dasharray="5 5"/>')
    for p in PEOPLE:
        body.append(header(*p))
    for i, ((a, b, labels, colour, dashed), y) in enumerate(zip(STEPS, ROWS), 1):
        x1, x2 = X[a], X[b]
        direction = 1 if x2 > x1 else -1
        body.append(line(f"M{x1 + direction * 14} {y} H{x2 - direction * 4}", colour=COLOURS[colour],
                         marker=colour, dash="6 5" if dashed else None, width=2))
        mid = (x1 + x2) / 2
        # a halo in the background colour, so dashed lifelines pass behind the label
        bg = next((TINT[c] for _, c, b1, b2 in BANDS if b1 <= y <= b2), "#fff")
        halo = f'stroke="{bg}" stroke-width="6" stroke-linejoin="round" paint-order="stroke"'
        for j, label in enumerate(labels):
            ly = y - 10 - 16 * (len(labels) - 1 - j)
            family = MONO if "bq_query" in label else None
            body.append(text(mid, ly, label, size=11.5 if family else 13, anchor="middle", extra=halo,
                             **({"family": family} if family else {})))
        body.append(badge(x1, y, str(i), fill={"grey": "#24292F", "red": RED, "green": GREEN}[colour]))
    return document(WIDTH, HEIGHT, body, "What happens on one tool call")


if __name__ == "__main__":
    write("tool-call.svg", build())

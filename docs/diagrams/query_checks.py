"""Generates docs/images/query-checks.svg: how a query is kept read-only and cheap
(drawing helpers in svgkit.py).

    pip install diagrams pillow
    python docs/diagrams/query_checks.py
"""
from svgkit import (BLUE, GREEN, MATERIAL, MUTED, ORANGE, RED, TINT, card, document, image, line, rect, text,
                    write)

WIDTH, HEIGHT = 1000, 414


def fail_tag(x, y):
    """A small red note under a check card: if this check fails, the query is rejected."""
    return text(x, y, "✕ fails → rejected", size=11.5, weight=600, fill=RED)


def build():
    b = []
    # row 1: input, the two text checks, and the rejected card they (and the BigQuery checks) lead to
    b.append(card(20, 32, 150, 72, "SQL", ["from the model"], icon=MATERIAL / "database.svg"))
    b.append(card(210, 32, 190, 72, "One statement", ["only"], num=1))
    b.append(fail_tag(222, 124))
    b.append(card(440, 32, 230, 72, "Read-only keywords", ["no write, DDL or export"], num=2))
    b.append(fail_tag(452, 124))
    b.append(card(724, 28, 256, 80, "Rejected", ["before any cloud call", "isError = true"], colour=RED,
                  fill=TINT[RED]))
    b.append(line("M170 68 H206"))
    b.append(line("M400 68 H436"))

    # the two engines, each in its own band
    b.append(rect(20, 150, 960, 126, fill=TINT[BLUE], stroke="none", width=0, rx=12))
    b.append(rect(20, 288, 960, 108, fill=TINT[ORANGE], stroke="none", width=0, rx=12))
    b.append(image(124, 158, 22, "gcp/analytics/bigquery.png"))
    b.append(text(152, 174, "GOOGLE BIGQUERY", size=11, weight=700, fill=BLUE, extra='letter-spacing="1"'))
    b.append(image(124, 296, 22, "aws/analytics/athena.png"))
    b.append(text(152, 312, "AMAZON ATHENA", size=11, weight=700, fill=ORANGE, extra='letter-spacing="1"'))

    # from check 2 down into both engines (the bus runs left of the lane labels)
    b.append(line("M640 104 V138 H70 V214 H116", marker="grey"))
    b.append(line("M70 214 V350 H116", marker="grey"))

    # BigQuery lane: two more checks, then the run
    b.append(card(120, 186, 210, 56, "Dry run", ["must be a SELECT"], colour=BLUE, num=3))
    b.append(fail_tag(132, 263))
    b.append(card(380, 186, 210, 56, "Bytes to scan", ["within the cap"], colour=BLUE, num=4))
    b.append(fail_tag(392, 263))
    b.append(card(640, 186, 190, 56, "Run with byte cap", ["60 s timeout, then cancel"], colour=GREEN,
                  fill=TINT[GREEN]))
    b.append(line("M330 214 H376"))
    b.append(line("M590 214 H636"))

    # Athena lane: the workgroup carries the cost limit
    b.append(card(120, 322, 710, 56, "Run in your workgroup",
                  ["scan cutoff set on the workgroup · 60 s timeout, then stop"], colour=GREEN, fill=TINT[GREEN]))

    # both lanes end in the result
    b.append(rect(856, 186, 118, 192, fill="#fff", stroke=GREEN, width=1.8, rx=10))
    b.append(image(897, 200, 36, MATERIAL / "json.svg"))
    b.append(text(915, 258, "Rows back", size=14, weight=700, anchor="middle"))
    for i, t in enumerate(["long cells", "clipped, note if", "more rows exist"]):
        b.append(text(915, 282 + 17 * i, t, size=12, fill=MUTED, anchor="middle"))
    b.append(line("M830 214 H852", colour=GREEN, marker="green"))
    b.append(line("M830 350 H852", colour=GREEN, marker="green"))
    return document(WIDTH, HEIGHT, b, "How a query is kept read-only and cheap")


if __name__ == "__main__":
    write("query-checks.svg", build())

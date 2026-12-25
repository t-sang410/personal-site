"""Draw the Internship Radar project art as pixel SVGs (black outline, site colours).

Usage: python3 tools/draw_radar.py src/assets/slots
Writes:
  window1-books.svg         a stack of posting cards: two kept (tick), one filtered out (cross)
  window1-stack-claude.svg  a Claude starburst for the stack icons (the LLM role sorter)
The animated radar itself is src/components/RadarScope.astro.
"""
import os
import sys

K, BLUE, DARK, YEL, WHITE, GREEN, RED = "#000", "#82c3ff", "#2f6fa8", "#ffd985", "#fff", "#3fa34d", "#d9534f"


def svg(w, h, cells, label):
    rects = "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{c}"/>' for (x, y), c in sorted(cells.items()))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" shape-rendering="crispEdges" '
            f'role="img" aria-label="{label}">{rects}</svg>\n')


def cards():
    w, h = 44, 33
    cells = {}

    def box(x0, y0, x1, y1, fill):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                edge = x in (x0, x1) or y in (y0, y1)
                cells[(x, y)] = K if edge else fill

    for i, mark in enumerate(("tick", "tick", "cross")):
        y0 = 1 + i * 11
        box(1, y0, 42, y0 + 9, WHITE)
        box(4, y0 + 2, 9, y0 + 7, YEL if mark == "tick" else WHITE)
        for x in range(13, 37):                      # title line
            cells[(x, y0 + 3)] = K
        for x in range(13, 29):                      # detail line
            cells[(x, y0 + 6)] = DARK
        if mark == "tick":
            for x, y in ((5, 5), (6, 6), (7, 5), (8, 4)):
                cells[(x, y0 + y - 1)] = GREEN
        else:
            for t in range(4):
                cells[(5 + t, y0 + 3 + t)] = RED
                cells[(8 - t, y0 + 3 + t)] = RED
    return svg(w, h, cells, "Posting cards: two kept, one filtered out")


def claude_mark():
    """A Claude-style starburst: 12 tapered rays of uneven length in Claude's orange."""
    import math
    lengths = (10.6, 8.4, 10.0, 8.9, 10.8, 8.2, 10.3, 9.0, 10.7, 8.5, 9.8, 8.8)
    parts = []
    for i, r in enumerate(lengths):
        a = math.radians(i * 30 + (4 if i % 2 else -3))
        ux, uy, px, py = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
        r0, w0, w1 = 1.2, 0.95, 0.55            # start radius, half-width at base and tip
        pts = [(12 + ux * r0 + px * w0, 12 + uy * r0 + py * w0),
               (12 + ux * r + px * w1, 12 + uy * r + py * w1),
               (12 + ux * r - px * w1, 12 + uy * r - py * w1),
               (12 + ux * r0 - px * w0, 12 + uy * r0 - py * w0)]
        parts.append("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z")
    return ('<svg role="img" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><title>Claude API</title>'
            f'<path fill="#D97757" stroke="#D97757" stroke-width="0.5" stroke-linejoin="round" d="{"".join(parts)}"/>'
            '<circle cx="12" cy="12" r="2.1" fill="#D97757"/></svg>\n')


def main(out):
    files = {"window1-books.svg": cards(), "window1-stack-claude.svg": claude_mark()}
    for name, body in files.items():
        with open(os.path.join(out, name), "w") as f:
            f.write(body)
        print("wrote", name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src/assets/slots")

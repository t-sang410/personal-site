"""Draw the Internship Radar project art as pixel SVGs (black outline, site colours).

Usage: python3 tools/draw_radar.py src/assets/slots
Writes:
  window1-image-2.svg   a radar screen with a sweep and blips (the window's spinning badge)
  window1-books.svg     a stack of posting cards: two kept (tick), one filtered out (cross)
  window1-stack-pytest.svg  a "pytest" badge for the stack icons
"""
import math
import os
import sys

K, BLUE, DARK, YEL, WHITE, GREEN, RED = "#000", "#82c3ff", "#2f6fa8", "#ffd985", "#fff", "#3fa34d", "#d9534f"


def svg(w, h, cells, label):
    rects = "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{c}"/>' for (x, y), c in sorted(cells.items()))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" shape-rendering="crispEdges" '
            f'role="img" aria-label="{label}">{rects}</svg>\n')


def radar():
    n, c, r = 33, 16, 15
    cells = {}
    for y in range(n):
        for x in range(n):
            d = math.hypot(x - c, y - c)
            if d > r + 0.5:
                continue
            col = BLUE
            ang = math.degrees(math.atan2(c - y, x - c)) % 360
            if 20 <= ang <= 70 and d <= r - 1:      # the sweep wedge
                col = YEL
            if abs(d - 5) < 0.5 or abs(d - 10) < 0.5:  # range rings
                col = DARK
            if (x == c or y == c) and d <= r - 1:    # crosshair
                col = DARK
            if d > r - 0.5:                          # outer rim
                col = K
            cells[(x, y)] = col
    # sweep edge line
    for t in range(1, r):
        a = math.radians(70)
        cells[(round(c + t * math.cos(a)), round(c - t * math.sin(a)))] = K
    for bx, by in ((22, 9), (9, 20), (20, 23), (12, 8)):  # blips
        for dx in (0, 1):
            for dy in (0, 1):
                cells[(bx + dx, by + dy)] = WHITE
        cells[(bx + 2, by)] = K
    # Drawn in the right-hand part of a wider box: the slot overlaps the text column to its left.
    return svg(n, n, cells, "Radar screen").replace('viewBox="0 0 33 33"', 'viewBox="-14 -4 48 48"')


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


def pytest_badge():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" role="img" aria-label="pytest">'
            '<rect x="1" y="5" width="22" height="14" fill="#fff" stroke="#000" stroke-width="1.2"/>'
            '<rect x="1" y="5" width="22" height="3.2" fill="#0a9edc" stroke="#000" stroke-width="1.2"/>'
            '<text x="12" y="16.4" text-anchor="middle" font-family="Menlo, monospace" font-size="6.4" '
            'font-weight="700" fill="#000">pytest</text></svg>\n')


def main(out):
    files = {"window1-image-2.svg": radar(), "window1-books.svg": cards(), "window1-stack-pytest.svg": pytest_badge()}
    for name, body in files.items():
        with open(os.path.join(out, name), "w") as f:
            f.write(body)
        print("wrote", name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src/assets/slots")

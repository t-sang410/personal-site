"""Pixel-art stage curtains for the tech stack section (slots carpet-carpet-left / carpet-carpet-right).

Red velvet with vertical pleats that widen a little toward the floor, hung from a gold rod by rings,
with a gold hem and fringe. The two halves overlap in the middle when closed, so the inner edge is
straight and the fabric is solid (nothing behind it shows through before the hands pull it open).

Usage: python3 tools/draw_curtains.py src/assets/slots
Writes carpet-carpet-left.svg and carpet-carpet-right.svg (the right half is the left one mirrored).
"""
import math, os, sys

W, H = 40, 61  # about the slot's 1 : 1.51 shape

PAL = {
    'G': '#e6b94a', 'g': '#a8781f', 'y': '#fbe08a',  # gold, gold shadow, gold shine
    'H': '#e8556a', 'M': '#c8243a', 'D': '#99162a', 'K': '#6a0d1c',  # velvet: highlight, mid, dark, deepest
    'O': '#3d0710',  # outline
}
PLEAT = 'HMMDDK'  # one fold, lit from the left


def left_half():
    g = [['.'] * W for _ in range(H)]
    hem = H - 7  # first row of the gold hem
    # velvet: each row maps x onto the pleat pattern; folds start gathered at the rod and fan out toward the floor
    for y in range(2, hem):
        t = (y - 2) / (hem - 2)
        spread = 0.78 + 0.22 * t
        sway = 0.9 * math.sin(t * math.pi * 1.5)
        for x in range(W):
            u = x * spread + sway
            g[y][x] = PLEAT[int(math.floor(u)) % len(PLEAT)]
    # outline down both sides, and a lit inner edge so the overlap in the middle reads as a fold
    for y in range(2, hem):
        g[y][0] = 'O'
        g[y][W - 1] = 'O'
        g[y][W - 2] = 'H'
    # rod with a shine line, and a ring at the top of every fold
    for x in range(W):
        g[0][x] = 'y' if x % 7 == 3 else 'G'
        g[1][x] = 'g'
    for x in range(1, W - 1, len(PLEAT)):
        g[2][x] = 'G'
        g[3][x] = 'g'
    # gold hem band, then a fringe of tassels of uneven length
    for x in range(W):
        g[hem][x] = 'G'
        g[hem + 1][x] = 'g'
        g[hem + 2][x] = 'G' if x % 2 == 0 else 'g'
    for x in range(0, W, 2):
        drop = 3 + (x * 7 % 5 == 0)
        for k in range(drop):
            if hem + 3 + k < H:
                g[hem + 3 + k][x] = 'G' if k < drop - 1 else 'g'
    return [''.join(r) for r in g]


def svg(rows):
    by = {}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                by.setdefault(c, []).append(f'M{x} {y}h1v1h-1z')
    paths = ''.join(f'<path fill="{PAL[k]}" d="{"".join(v)}"/>' for k, v in by.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">'
            f'{paths}</svg>\n')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    left = left_half()
    right = [r[::-1] for r in left]
    open(os.path.join(out, 'carpet-carpet-left.svg'), 'w').write(svg(left))
    open(os.path.join(out, 'carpet-carpet-right.svg'), 'w').write(svg(right))
    print('\n'.join(left))

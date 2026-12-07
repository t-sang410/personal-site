"""Pixel-art laptop for the slot the tech stack logos fall into (icons-macintosh-comp, 3:2).

An open laptop seen from the front: dark bezel, a code editor on the screen, a silver keyboard deck in
slight perspective with a trackpad, and a white sticker outline like the other pixel art on the site.

Usage: python3 tools/draw_laptop.py src/assets/slots
"""
import os, sys

W, H = 60, 40
PAL = {
    'B': '#2b2d33', 'b': '#3d4049', 'c': '#5a5e69',            # bezel, bezel edge, camera
    'E': '#1b1f2a', 'e': '#262b39',                            # screen, editor gutter
    '1': '#82c3ff', '2': '#ffc239', '3': '#ff7b8a', '4': '#8be28f', '5': '#c7cbe0', '6': '#5f6680',  # code colours
    'S': '#d6d9e0', 's': '#b4b8c2', 'd': '#8f94a0', 'k': '#6c717d', 'K': '#4c505a',  # aluminium shades, keys
    'T': '#c4c8d1', 'W': '#ffffff',
}


def laptop():
    g = [['.'] * W for _ in range(H)]

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            g[y][x] = c

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                put(x, y, c)

    # lid: bezel, screen, camera dot
    rect(11, 1, 48, 25, 'B')
    rect(11, 1, 48, 1, 'b'); rect(11, 1, 11, 25, 'b'); rect(48, 1, 48, 25, 'b')
    rect(13, 3, 46, 23, 'E')
    put(30, 2, 'c')
    # editor on the screen: gutter with line numbers, then coloured code lines (indented like real code)
    rect(13, 3, 15, 23, 'e')
    code = [
        (0, [('2', 3), ('5', 6), ('1', 4)]),          # from api import app
        (0, []),
        (0, [('3', 3), ('1', 7), ('5', 2)]),          # def handler():
        (2, [('5', 5), ('2', 2), ('4', 8)]),
        (2, [('3', 2), ('5', 4), ('1', 5), ('5', 1)]),
        (4, [('4', 9), ('5', 3)]),
        (2, [('3', 6), ('5', 6)]),
        (0, []),
        (0, [('6', 12)]),                              # comment
        (0, [('2', 3), ('1', 8), ('5', 3)]),
        (2, [('5', 3), ('4', 6), ('5', 2)]),
        (2, [('3', 6), ('5', 3)]),
        (0, []),
        (0, [('1', 4), ('5', 2), ('4', 5)]),
    ]
    for i, (indent, parts) in enumerate(code):
        y = 4 + i * 2            # a blank row between lines keeps them readable at small sizes
        if y > 22:
            break
        put(14, y, '6')        # line-number tick
        x = 17 + indent
        for colour, length in parts:
            for _ in range(length):
                if x <= 45:
                    put(x, y, colour)
                x += 1
            x += 1             # space between tokens
    # hinge
    rect(10, 26, 49, 26, 'K')
    # keyboard deck in perspective: widens toward the front
    for y in range(27, 36):
        t = (y - 27) / 8
        x0, x1 = round(10 - 8 * t), round(49 + 8 * t)
        rect(x0, y, x1, y, 'S')
        put(x0, y, 's'); put(x1, y, 's')
    # keys: three rows of keys and a space bar, following the perspective
    for r, y in enumerate((28, 30)):
        t = (y - 27) / 8
        x0, x1 = round(10 - 8 * t) + 3, round(49 + 8 * t) - 3
        for x in range(x0, x1 + 1):
            if x % 3 != 2:            # keys line up in columns from row to row
                put(x, y, 'k')
    t = (32 - 27) / 8
    rect(round(10 - 8 * t) + 14, 32, round(49 + 8 * t) - 14, 32, 'k')   # space bar
    rect(24, 34, 35, 35, 'T')                                          # trackpad
    rect(24, 34, 35, 34, 's')
    # front edge and its shadow
    rect(2, 36, 57, 36, 'd')
    rect(3, 37, 56, 37, 'K')
    # white sticker outline
    fig = {(x, y) for y in range(H) for x in range(W) if g[y][x] != '.'}
    for y in range(H):
        for x in range(W):
            if g[y][x] == '.' and any((x + dx, y + dy) in fig for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                g[y][x] = 'W'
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
    rows = laptop()
    open(os.path.join(out, 'icons-macintosh-comp.svg'), 'w').write(svg(rows))
    print('\n'.join(rows))

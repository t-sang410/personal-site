"""Pixel art for the About Me cards, each with a white sticker outline on a transparent background.

  story-face      a generic smiling guy: dark messy hair, black shirt, bag strap
  menubar-logo    a 19px head for the top-left of the menu bar (same character as story-face)
  story-hk-flag   the Hong Kong flag waving on a pole: red field, white swirled bauhinia with a red star per petal

Usage: python3 tools/draw_story_art.py src/assets/slots
Writes <name>.svg (colour) and <name>-hover.svg (greyscale, shown on hover) for each card.
"""
import math, os, sys

N = 32


class Art:
    def __init__(self, pal, size=N):
        self.pal = pal
        self.n = size
        self.g = [['.'] * size for _ in range(size)]

    def put(self, x, y, c):
        if 0 <= x < self.n and 0 <= y < self.n:
            self.g[y][x] = c

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.n and 0 <= y < self.n else '.'

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c, cond=lambda x, y: True):
        for y in range(self.n):
            for x in range(self.n):
                if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1 and cond(x, y):
                    self.put(x, y, c)

    def poly(self, pts, c):
        for y in range(self.n):
            for x in range(self.n):
                px, py, inside, j = x + .5, y + .5, False, len(pts) - 1
                for i in range(len(pts)):
                    (xi, yi), (xj, yj) = pts[i], pts[j]
                    if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                        inside = not inside
                    j = i
                if inside:
                    self.put(x, y, c)

    def outline(self, c='W'):
        """White sticker outline: every empty pixel touching the figure (including diagonally)."""
        fig = {(x, y) for y in range(self.n) for x in range(self.n) if self.g[y][x] != '.'}
        for y in range(self.n):
            for x in range(self.n):
                if self.g[y][x] == '.' and any((x + dx, y + dy) in fig for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                    self.g[y][x] = c

    def svg(self, colour=lambda c: c):
        by = {}
        for y in range(self.n):
            for x in range(self.n):
                if self.g[y][x] != '.':
                    by.setdefault(self.g[y][x], []).append(f'M{x} {y}h1v1h-1z')
        paths = ''.join(f'<path fill="{colour(self.pal[k])}" d="{"".join(v)}"/>' for k, v in by.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.n} {self.n}" shape-rendering="crispEdges">'
                f'{paths}</svg>\n')

    def text(self):
        return '\n'.join(''.join(r) for r in self.g)


def grey(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    v = round(0.299 * r + 0.587 * g + 0.114 * b)
    return '#%02x%02x%02x' % (v, v, v)


def face():
    a = Art({
        'H': '#1c1820', 'h': '#3d3440',                  # hair, hair highlight
        'S': '#f3cda6', 's': '#dca57c',                  # skin, skin shadow
        'E': '#1c1820', 'B': '#ee9f8c', 'M': '#a54b45',  # eyes, blush, mouth
        'K': '#151515', 'k': '#3a3a3a',                  # shirt, collar highlight
        'T': '#4a4a4f',                                  # bag strap
        'W': '#ffffff',                                  # sticker outline
    })
    put = a.put
    # shoulders and shirt
    a.poly([(1, 32), (3, 27), (8, 24.5), (12.5, 23.5), (19.5, 23.5), (24, 24.5), (29, 27), (31, 32)], 'K')
    # neck and open collar
    for y in range(20, 27):
        w = 3 if y < 24 else max(0, 3 - (y - 23))
        for x in range(16 - w, 16 + w):
            put(x, y, 's' if y < 22 else 'S')
    for y, (l, r) in {24: (12, 19), 25: (12, 19), 26: (13, 18)}.items():
        put(l, y, 'k'); put(r, y, 'k')
    put(13, 27, 'k'); put(18, 27, 'k')
    # bag strap across the chest (over his left shoulder)
    for i in range(12):
        x, y = 22 - i * 0.8, 24 + i * 0.75
        put(int(x), int(y), 'T'); put(int(x) + 1, int(y), 'T')
    # ears and face
    for y in (14, 15, 16):
        put(7, y, 's'); put(24, y, 's')
    a.ellipse(16, 14.5, 8, 8.2, 'S')
    # shade the face's right side and jaw
    for y in range(N):
        row = [x for x in range(N) if a.g[y][x] == 'S']
        if row and 8 <= y <= 22:
            put(row[-1], y, 's')
            if y >= 19:
                put(row[0], y, 's')
    # hair: a big cap, then cut a jagged fringe
    a.ellipse(16, 10, 9.4, 7, 'H', cond=lambda x, y: y <= 12)
    fringe = {8: 13, 9: 12, 10: 11, 11: 12, 12: 11, 13: 10, 14: 11, 15: 10, 16: 11, 17: 10, 18: 11, 19: 12, 20: 11, 21: 12, 22: 12, 23: 13}
    for x in range(N):
        for y in range(N):
            if a.g[y][x] == 'H' and 8 <= x <= 23 and y > fringe.get(x, 99):
                a.g[y][x] = 'S'
    for x in range(8, 24):            # fringe tips hang into the forehead
        if a.g[fringe[x]][x] == 'S':
            put(x, fringe[x], 'H')
    for y in range(9, 16):            # side hair over the top of the ears
        put(6, y, 'H'); put(25, y, 'H')
        if y < 14:
            put(7, y, 'H'); put(24, y, 'H')
    for x, y in [(10, 2), (11, 2), (15, 1), (16, 1), (16, 2), (20, 2), (21, 3), (5, 8), (26, 8), (26, 9)]:  # messy tufts
        put(x, y, 'H')
    for x, y in [(11, 5), (12, 4), (13, 4), (19, 4), (20, 5), (21, 6), (9, 7)]:                     # shine
        put(x, y, 'h')
    # happy closed eyes (upside-down U), blush, nose, small smile
    for x, y in [(11, 15), (12, 15), (10, 16), (13, 16), (19, 15), (20, 15), (18, 16), (21, 16)]:
        put(x, y, 'E')
    for x in (9, 10, 21, 22):
        put(x, 18, 'B')
    put(16, 17, 's')
    for x, y in [(14, 19), (17, 19), (15, 20), (16, 20)]:
        put(x, y, 'M')
    a.outline()
    return a


def hk_flag():
    a = Art({
        'R': '#de2910', 'r': '#b51f0b',                  # flag red, red in the folds
        'F': '#ffffff',                                  # bauhinia petals
        'O': '#8d8f96', 'o': '#c9cbd1', 'Y': '#e6b94a',  # pole, pole highlight, gold finial
        'W': '#ffffff',
    })
    # flag drawn flat (26 x 18, about 3:2), then each column shifted to make it wave
    FW, FH, X0, Y0 = 26, 18, 5, 5
    cx, cy, R, swirl = FW / 2, FH / 2, 7.6, math.radians(70)

    def petal(x, y):
        r = math.hypot(x - cx, y - cy)
        if r < 1.1 or r > R:
            return None
        th = math.atan2(y - cy, x - cx) - swirl * (r / R)
        t = r / R
        half = math.radians(26) * (math.sin(math.pi * min(1, t * 1.05)) ** 0.6) + math.radians(3)
        for k in range(5):
            d = (th - math.radians(-90 + k * 72) + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < half:
                return k
        return None

    stars = set()
    for k in range(5):  # one red star pixel on each petal, following the swirl
        ang = math.radians(-90 + k * 72) + swirl * 0.6 - math.radians(10)
        stars.add((int(cx + 0.6 * R * math.cos(ang)), int(cy + 0.6 * R * math.sin(ang))))

    def wave(x):
        return round(1.3 * math.sin(x / FW * 2 * math.pi))

    def in_fold(x):  # the stretch of the wave that faces away from the light
        return math.cos(x / FW * 2 * math.pi + 0.6) < -0.93

    # red field: each column shifted by the wave, darker where the cloth folds away
    for x in range(FW):
        for y in range(FH):
            a.put(X0 + x, Y0 + y + wave(x), 'r' if in_fold(x) else 'R')
    # the bauhinia stays rigid (a torn flower looks wrong), sitting on the wave at the flag's centre
    oy = wave(int(cx))
    for x in range(FW):
        for y in range(FH):
            if petal(x + .5, y + .5) is not None and (x, y) not in stars:
                a.put(X0 + x, Y0 + y + oy, 'F')
    # pole with a gold finial
    for y in range(3, 32):
        a.put(3, y, 'O'); a.put(4, y, 'o')
    for x, y in [(3, 1), (4, 1), (2, 2), (3, 2), (4, 2), (5, 2)]:
        a.put(x, y, 'Y')
    a.outline()
    return a


def menubar_head():
    """19 x 19, so each art pixel is one screen pixel in the 19px menu bar slot on desktop. No outline (white bar)."""
    a = Art({'H': '#1c1820', 'h': '#3d3440', 'S': '#f3cda6', 's': '#dca57c',
             'E': '#1c1820', 'B': '#ee9f8c', 'M': '#a54b45', 'K': '#151515'}, size=19)
    put = a.put
    a.rect(4, 17, 14, 18, 'K')                     # shirt
    a.rect(8, 15, 10, 17, 's')                     # neck
    for y in (9, 10, 11):                          # ears
        put(3, y, 's'); put(15, y, 's')
    a.ellipse(9.5, 10, 5.7, 6.2, 'S')              # face
    for y in range(4, 16):                         # shade its right edge
        row = [x for x in range(19) if a.g[y][x] == 'S']
        if row:
            put(row[-1], y, 's')
    a.ellipse(9.5, 6.2, 7, 5.4, 'H', cond=lambda x, y: y <= 6)   # hair cap
    for x, y in [(4, 7), (5, 7), (6, 8), (7, 7), (8, 7), (9, 8), (10, 7), (11, 7), (12, 8), (13, 7), (14, 7)]:  # fringe
        put(x, y, 'H')
    for y in range(5, 10):                         # side hair
        put(3, y, 'H'); put(15, y, 'H')
    for x, y in [(6, 0), (9, 0), (10, 0), (13, 1)]:  # messy tufts
        put(x, y, 'H')
    for x, y in [(6, 2), (7, 2), (12, 3)]:          # shine
        put(x, y, 'h')
    for x, y in [(6, 10), (7, 10), (5, 11), (8, 11), (11, 10), (12, 10), (10, 11), (13, 11)]:  # happy closed eyes
        put(x, y, 'E')
    put(5, 12, 'B'); put(13, 12, 'B')               # blush
    for x, y in [(8, 13), (11, 13), (9, 14), (10, 14)]:  # smile
        put(x, y, 'M')
    return a


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    for name, draw in (('story-face', face), ('story-hk-flag', hk_flag)):
        art = draw()
        open(os.path.join(out, name + '.svg'), 'w').write(art.svg())
        open(os.path.join(out, name + '-hover.svg'), 'w').write(art.svg(grey))
        print(name + '\n' + art.text() + '\n')
    head = menubar_head()
    open(os.path.join(out, 'menubar-logo.svg'), 'w').write(head.svg())
    print('menubar-logo\n' + head.text())

"""Draw the home page hobby icons as 32x32 1-bit pixel art (black outline, white fill).

Usage: python3 tools/draw_icons.py src/assets/slots preview.png
Writes one SVG per icon into the first folder and a preview sheet (all icons, 6x, on the site's blue) to the PNG path.
"""
import math, sys, zlib, struct, os

N = 32
T, K, Wt = 0, 1, 2  # transparent, black, white


class Pic:
    def __init__(self):
        self.p = [[T] * N for _ in range(N)]

    def set(self, x, y, c):
        if 0 <= x < N and 0 <= y < N:
            self.p[y][x] = c

    def get(self, x, y):
        return self.p[y][x] if 0 <= x < N and 0 <= y < N else T

    # A shape is a set of (x, y). stamp() paints it white with a black outline.
    def stamp(self, m, outline=K, fill=Wt):
        for (x, y) in m:
            edge = any((x + dx, y + dy) not in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            self.set(x, y, outline if edge else fill)

    def paint(self, m, c=K):
        for (x, y) in m:
            self.set(x, y, c)


def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def disc(cx, cy, r):
    return {(x, y) for x in range(N) for y in range(N) if (x - cx) ** 2 + (y - cy) ** 2 <= r * r}


def ring(cx, cy, r):
    d = disc(cx, cy, r)
    return {(x, y) for (x, y) in d if any((x + a, y + b) not in d for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def ellipse(cx, cy, rx, ry):
    return {(x, y) for x in range(N) for y in range(N) if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}


def poly(pts):
    out = set()
    for y in range(N):
        for x in range(N):
            px, py = x + 0.5, y + 0.5
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                out.add((x, y))
    return out


def line(x0, y0, x1, y1):
    out = set()
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        out.add((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy; x0 += sx
        if e2 <= dx:
            err += dx; y0 += sy
    return out


def art(rows, ox=0, oy=0):
    """Pixels from ASCII: '#' black, '.' white, anything else skipped."""
    k, w = set(), set()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '#': k.add((x + ox, y + oy))
            elif ch == '.': w.add((x + ox, y + oy))
    return k, w


# ---------------------------------------------------------------- icons
def chess():
    p = Pic()
    body = poly([(12.5, 15), (19.5, 15), (23, 25), (9, 25)])
    shape = disc(15.5, 7.5, 5) | rect(13, 12, 18, 13) | rect(10, 14, 21, 15) | body | rect(7, 25, 24, 29) | rect(8, 24, 23, 24)
    p.stamp(shape)
    p.paint(line(10, 15, 21, 15))       # collar
    p.paint(line(7, 25, 24, 25))        # base rim
    p.paint({(13, 5), (13, 6), (12, 7)}, Wt)  # shine (stays white)
    p.paint({(17, 17), (18, 19), (18, 20), (19, 22)})  # shading on the right of the body
    return p


def books():
    p = Pic()
    # three stacked books, each with a thin spine line and page edges on the right
    for (x0, y0, x1, y1) in ((3, 22, 28, 28), (6, 15, 26, 21), (2, 8, 24, 14)):
        p.stamp(rect(x0, y0, x1, y1))
        p.paint(line(x0 + 2, y0 + 1, x0 + 2, y1 - 1))           # spine line
        p.paint(line(x0 + 4, y0 + 3, x0 + 9, y0 + 3))           # title on the spine
        for yy in range(y0 + 2, y1 - 1, 2):                      # pages
            p.paint(line(x1 - 4, yy, x1 - 1, yy))
        p.paint(line(x1 - 5, y0 + 1, x1 - 5, y1 - 1))            # cover edge
    return p

def christmas():
    p = Pic()
    tiers = poly([(16, 4), (22.5, 12), (9.5, 12)]) | poly([(16, 8), (25, 19), (7, 19)]) | poly([(16, 13), (28, 26), (4, 26)])
    trunk = rect(13, 26, 18, 29)
    p.stamp(tiers | trunk)
    p.paint(line(4, 26, 28, 26))
    # garland dots and ornaments
    for (x, y) in ((14, 9), (18, 11), (11, 16), (16, 15), (21, 17), (9, 22), (14, 21), (19, 23), (24, 23), (16, 19)):
        p.paint({(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)} if (x, y) in ((11, 16), (21, 17), (9, 22), (24, 23), (16, 19)) else {(x, y)})
    # star on top
    star_k, star_w = art([
        "  #  ",
        " ### ",
        "#####",
        " ### ",
        " # # ",
    ], 14, 0)
    p.paint({(x, y) for (x, y) in star_k})
    return p


def soccer():
    p = Pic()
    c = 15.5
    p.stamp(disc(c, c, 13))
    inside = disc(c, c, 12.2)

    def pent(cx, cy, rad, rot):
        return poly([(cx + rad * math.cos(rot + k * 2 * math.pi / 5), cy + rad * math.sin(rot + k * 2 * math.pi / 5)) for k in range(5)])
    up = -math.pi / 2
    p.paint(pent(c, c + 0.5, 5.2, up))                  # centre patch
    for k in range(5):
        a = up + math.pi / 5 + k * 2 * math.pi / 5 + math.pi  # opposite the centre's corners
        ox, oy = c + 13.5 * math.cos(a), c + 13.5 * math.sin(a)
        p.paint(pent(ox, oy, 6, a) & inside)             # edge patches, clipped by the ball
    return p

def rubiks():
    p = Pic()
    top, right, mid, left, bl, bm, br = (16, 2), (29, 9), (16, 16), (3, 9), (3, 23), (16, 30), (29, 23)
    p.stamp(poly([(16, 1.5), (29.5, 8.5), (29.5, 23.5), (16, 30.5), (2.5, 23.5), (2.5, 8.5)]))

    def lerp(a, b, t):
        return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

    def seg(a, b):
        p.paint(line(round(a[0]), round(a[1]), round(b[0]), round(b[1])))
    # right face lightly dotted for depth (only where lines are not)
    rf = poly([(16.5, 16.5), (28.5, 10), (28.5, 22.5), (16.5, 29)])
    p.paint({(x, y) for (x, y) in rf if x % 2 == 0 and y % 3 == 0})
    seg(mid, left); seg(mid, right); seg(mid, bm)
    for t in (1 / 3, 2 / 3):
        seg(lerp(left, mid, t), lerp(top, right, t))
        seg(lerp(top, left, t), lerp(right, mid, t))
        seg(lerp(left, bl, t), lerp(mid, bm, t))
        seg(lerp(left, mid, t), lerp(bl, bm, t))
        seg(lerp(mid, bm, t), lerp(right, br, t))
        seg(lerp(mid, right, t), lerp(bm, br, t))
    return p

def hongkong():
    p = Pic()
    ground = 23
    # back row, then the two famous towers in front
    for (x0, y0, x1) in ((1, 14, 6), (20, 11, 25), (25, 16, 30)):
        p.stamp(rect(x0, y0, x1, ground))
        for xx in range(x0 + 2, x1 - 1, 2):              # window columns
            p.paint(line(xx, y0 + 2, xx, ground - 2))
    p.stamp(rect(14, 5, 19, ground) | rect(15, 2, 18, 4) | {(16, 1), (17, 1), (16, 0), (17, 0)})   # tall stepped tower
    for xx in (16, 17):
        p.paint(line(xx, 7, xx, ground - 2))
    boc = poly([(6.5, ground + 0.5), (6.5, 10), (12.5, 4), (12.5, ground + 0.5)])
    p.stamp(boc)
    for (a, b) in (((7, 21), (12, 16)), ((7, 16), (12, 21)), ((7, 15), (12, 10)), ((7, 10), (12, 15))):
        p.paint(line(*a, *b))                             # triangle bracing
    p.paint(line(0, ground + 1, 31, ground + 1))         # waterfront
    for (yy, off) in ((27, 1), (30, 3)):                  # harbour waves
        for xx in range(off, 31, 6):
            p.paint({(xx, yy), (xx + 1, yy - 1), (xx + 2, yy - 1), (xx + 3, yy)})
    return p

def netflix():
    p = Pic()
    # antenna
    p.paint(line(10, 2, 15, 7) | line(22, 2, 17, 7))
    p.stamp(rect(4, 8, 27, 27) - {(4, 8), (27, 8), (4, 27), (27, 27)})   # TV body
    p.paint(rect(6, 10, 22, 24))                                         # screen
    p.paint({(6, 10), (22, 10), (6, 24), (22, 24)}, Wt)                  # rounded screen corners
    nk, nw = art([
        "##   ##",
        "###  ##",
        "#### ##",
        "## ####",
        "##  ###",
        "##   ##",
        "##   ##",
    ], 11, 14)
    p.paint(nk, Wt)                                                      # white N on the dark screen
    p.paint({(25, 12), (25, 15)} | rect(24, 18, 26, 23) - rect(25, 19, 25, 22))  # knobs and speaker
    p.paint(rect(7, 28, 9, 29) | rect(22, 28, 24, 29))                   # feet
    return p


def vitasoy():
    p = Pic()
    front = rect(3, 7, 17, 30)
    side = poly([(17.5, 7.5), (22.5, 5), (22.5, 28), (17.5, 30.5)])
    topf = poly([(3, 7.5), (8, 5), (22.5, 5), (17.5, 7.5)])
    p.stamp(front | side | topf)
    p.paint(line(17, 7, 17, 30))
    p.paint(line(3, 7, 17, 7))
    p.paint({(x, y) for (x, y) in side if (x + y) % 2 == 0 and x > 17 and 7 < y < 29})   # shaded side
    p.stamp(rect(12, 0, 14, 6) | rect(14, 0, 19, 2))      # bent straw poking out of the top
    p.paint(rect(5, 10, 15, 11))                          # label text
    p.paint(line(5, 13, 12, 13))
    p.paint(line(5, 16, 15, 16))
    # a whole lemon sitting in front of the carton
    lemon = ellipse(23, 24.5, 6.6, 4.6) | {(15, 23), (15, 24), (16, 22), (31, 25), (31, 26), (30, 27)}
    p.stamp(lemon)
    p.paint({(19, 23), (21, 22), (24, 27), (26, 25), (22, 26), (27, 22)})   # peel dots
    p.stamp(poly([(22, 20.5), (25.5, 16.5), (28.5, 17), (25, 20.5)]))     # leaf
    p.paint(line(23, 20, 26, 17))                                          # leaf vein
    return p

def cat():
    p = Pic()
    head = disc(15.5, 11, 7.5) | poly([(8, 9), (8.5, 1.5), (14, 5)]) | poly([(23, 9), (22.5, 1.5), (17, 5)])
    body = ellipse(15.5, 23, 9.5, 7.5) | rect(7, 24, 24, 29)
    tail = set()
    for i in range(30):                                   # tail curling up the right side
        t = i / 29
        x = (1 - t) ** 2 * 23 + 2 * (1 - t) * t * 31 + t * t * 28
        y = (1 - t) ** 2 * 28 + 2 * (1 - t) * t * 27 + t * t * 17
        tail |= disc(x, y, 1.3)
    p.stamp(head | body | tail)
    p.paint(line(9, 18, 22, 18) & (body - head))
    p.paint({(10, 5), (10, 6), (11, 6), (21, 5), (21, 6), (20, 6)})
    p.paint(rect(11, 10, 12, 12) | rect(19, 10, 20, 12))
    p.paint({(15, 13), (16, 13), (15, 14), (16, 14)})
    p.paint({(14, 15), (17, 15)})
    p.paint(line(4, 12, 9, 13) | line(4, 15, 9, 14) | line(22, 13, 27, 12) | line(22, 14, 27, 15))
    p.paint(line(12, 26, 12, 29) | line(19, 26, 19, 29))
    return p

def camera():
    p = Pic()
    body = rect(2, 10, 29, 27) - {(2, 10), (29, 10), (2, 27), (29, 27)}
    hump = rect(10, 6, 21, 10)
    p.stamp(body | hump | rect(4, 8, 7, 10))           # body, viewfinder hump, shutter button
    p.paint(line(10, 10, 21, 10) - {(10, 10), (21, 10)})
    p.paint(line(2, 13, 29, 13))                        # grip band
    p.paint(rect(12, 7, 19, 8) - rect(13, 7, 18, 7))    # viewfinder window
    p.stamp(disc(15.5, 19.5, 7.5))                      # lens
    p.paint(ring(15.5, 19.5, 5))
    p.paint(disc(15.5, 19.5, 3))
    p.paint({(14, 18), (14, 17), (13, 18)}, Wt)          # glint
    p.paint(rect(25, 15, 27, 16))                        # flash
    return p


ICONS = [
    ('hero-chess', chess), ('hero-books', books), ('hero-christmas', christmas), ('hero-soccer', soccer),
    ('hero-rubiks-cube', rubiks), ('hero-hong-kong', hongkong), ('hero-netflix', netflix),
    ('hero-vitasoy', vitasoy), ('hero-cat', cat), ('hero-camera', camera),
]


def svg(p, pad_x=6, pad_y=1):
    rects = []
    for y in range(N):
        x = 0
        while x < N:
            c = p.p[y][x]
            if c == T:
                x += 1; continue
            x0 = x
            while x < N and p.p[y][x] == c:
                x += 1
            rects.append((c, x0, y, x - x0))
    parts = {K: [], Wt: []}
    for c, x0, y, w in rects:
        parts[c].append(f'M{x0} {y}h{w}v1h-{w}z')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad_x} {-pad_y} {N + 2 * pad_x} {N + 2 * pad_y}" '
            f'shape-rendering="crispEdges">'
            f'<path fill="#fff" d="{"".join(parts[Wt])}"/><path fill="#000" d="{"".join(parts[K])}"/></svg>\n')


def png(path, w, h, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


if __name__ == '__main__':
    out_dir, preview = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    pics = []
    for name, fn in ICONS:
        p = fn()
        pics.append(p)
        open(os.path.join(out_dir, name + '.svg'), 'w').write(svg(p))
    S, cols, gap = 6, 5, 4
    cw = (N + gap) * S
    W, H = cw * cols, cw * 2
    blue_a, blue_b = (0xdd, 0xef, 0xff), (0x82, 0xc3, 0xff)
    rows = []
    for Y in range(H):
        row = []
        for X in range(W):
            ci, cj = X // cw, Y // cw
            px, py = (X % cw) // S - gap // 2, (Y % cw) // S - gap // 2
            idx = cj * cols + ci
            col = blue_a if ((X // 3 + Y // 3) % 2) else blue_b
            if idx < len(pics) and 0 <= px < N and 0 <= py < N:
                c = pics[idx].p[py][px]
                if c == K: col = (0, 0, 0)
                elif c == Wt: col = (255, 255, 255)
            row.extend(col)
        rows.append(row)
    png(preview, W, H, rows)
    print('wrote', len(pics), 'icons')

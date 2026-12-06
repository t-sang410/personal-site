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

def trash():
    """The classic desktop trash can: lid with a handle, ribbed can."""
    p = Pic()
    p.stamp(rect(12, 2, 19, 5) - rect(14, 4, 17, 5))                    # handle
    p.stamp(rect(4, 5, 27, 9))                                           # lid
    p.paint(line(5, 7, 26, 7))
    body = poly([(6, 9.5), (26, 9.5), (24, 30.5), (8, 30.5)])
    p.stamp(body)
    for x0, x1 in ((10, 11), (13, 13), (16, 16), (19, 19), (22, 21)):   # ribs, slightly fanned
        p.paint(line(x0, 12, x1, 27))
    p.paint(line(8, 28, 24, 28) & body)                                  # bottom rim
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
    """Scrambled cube: three faces of 3x3 stickers in mixed shades, black gaps between them."""
    p = Pic()
    top, right, mid, left, bl, bm, br = (16, 0.5), (30.5, 8), (16, 15.5), (1.5, 8), (1.5, 24), (16, 31.5), (30.5, 24)
    faces = [  # origin, u-axis end, v-axis end, sticker shades row by row (w white, d half-shaded)
        (left, top, mid, "www" "wdw" "www"),
        (left, mid, bl, "wwd" "www" "dww"),
        (mid, right, bm, "ddw" "ddd" "wdd"),
    ]
    g = 0.17  # gap between stickers, in sticker widths
    for y in range(N):
        for x in range(N):
            px, py = x + 0.5, y + 0.5
            for (o, ua, va, shades) in faces:
                ax, ay = ua[0] - o[0], ua[1] - o[1]
                bx, by = va[0] - o[0], va[1] - o[1]
                det = ax * by - ay * bx
                u = ((px - o[0]) * by - (py - o[1]) * bx) / det
                v = (ax * (py - o[1]) - ay * (px - o[0])) / det
                if not (0 <= u <= 1 and 0 <= v <= 1):
                    continue
                i, j = min(2, int(u * 3)), min(2, int(v * 3))
                fu, fv = u * 3 - i, v * 3 - j
                if fu < g or fu > 1 - g or fv < g or fv > 1 - g:
                    p.set(x, y, K)
                    break
                sh = shades[j * 3 + i]
                if sh == 'w' or (sh == 'd' and (x + y) % 2 == 0) or (sh == 'k' and x % 2 == 0 and y % 2 == 0):
                    p.set(x, y, Wt)
                else:
                    p.set(x, y, K)
                break
    return p

def hongkong():
    """The bauhinia from the Hong Kong flag: five petals swirled around the centre, each with a star and a line."""
    p = Pic()
    cx, cy, R = 15.5, 15.5, 15
    swirl = math.radians(70)

    def petal_of(x, y):
        r = math.hypot(x - cx, y - cy)
        if r < 1.6 or r > R:
            return None
        th = math.atan2(y - cy, x - cx) - swirl * (r / R)        # undo the swirl
        t = r / R
        half = math.radians(34) * (math.sin(math.pi * min(1, t * 1.05)) ** 0.6) + math.radians(4)
        for k in range(5):
            phi = math.radians(-90 + k * 72)
            d = (th - phi + math.pi) % (2 * math.pi) - math.pi
            if abs(d) < half:
                return k
        return None
    masks = [set() for _ in range(5)]
    for y in range(N):
        for x in range(N):
            k = petal_of(x + 0.5, y + 0.5)
            if k is not None:
                masks[k].add((x, y))
    for m in masks:
        p.stamp(m)
    for k in range(5):  # star and stamen line on each petal, following the swirl
        phi = math.radians(-90 + k * 72)
        def pt(t, off):
            a = phi + swirl * t + math.radians(off)
            return round(cx + t * R * math.cos(a) - 0.5), round(cy + t * R * math.sin(a) - 0.5)
        sx, sy = pt(0.62, -12)
        p.paint({(sx, sy), (sx + 1, sy), (sx - 1, sy), (sx, sy + 1), (sx, sy - 1)})
        (x0, y0), (x1, y1) = pt(0.47, -12), pt(0.2, -6)
        p.paint(line(x0, y0, x1, y1))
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
    """Lemon tea carton seen from the front-left, like the real box."""
    p = Pic()
    front = rect(2, 6, 22, 31)
    side = poly([(22.5, 6.5), (29.5, 3), (29.5, 28), (22.5, 31.5)])
    topf = poly([(2, 6.5), (9, 3), (29.5, 3), (22.5, 6.5)])
    p.stamp(front | side | topf)
    p.paint(line(22, 6, 22, 31))
    p.paint(line(2, 6, 22, 6))
    p.paint(line(6, 5, 24, 5) & topf)                                    # top fold seam
    p.paint({(x, y) for (x, y) in side if (x + y) % 2 == 0 and 22 < x < 29 and 6 < y < 30})   # shaded side
    p.stamp(disc(6.5, 10.5, 3.2))                                        # round logo spot
    p.paint({(5, 10), (6, 9), (7, 10), (8, 11)})
    p.paint(line(11, 9, 19, 9) | line(11, 11, 16, 11))                   # small print
    vk, _ = art([                                                        # big blocky VLT
        "##  ## ##   ######",
        "##  ## ##   ######",
        "##  ## ##     ##  ",
        " #### ##     ##  ",
        "  ##   ####   ##  ",
    ], 3, 15)
    p.paint(vk)
    p.paint(line(4, 21, 10, 21))                                         # LEMON TEA DRINK
    p.paint({(x, y) for x in range(3, 22) for y in range(27, 31) if (x + y) % 2 == 0})   # dark band
    # lemon slice: black outline, white rind, shaded segments split by white spokes
    scx, scy, sr = 16.5, 25.5, 5.8
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - scx, y + 0.5 - scy
            r = math.hypot(dx, dy)
            if r > sr:
                continue
            if r > sr - 1.1:
                c = K
            elif r > sr - 2.1 or r < 0.8:
                c = Wt
            else:
                a = (math.degrees(math.atan2(dy, dx)) + 360) % 60
                near_spoke = min(a, 60 - a) * math.pi / 180 * r < 0.6
                c = Wt if near_spoke or (x + y) % 2 == 0 else K
            p.set(x, y, c)
    return p

def cat():
    """A cat's face: ears, big eyes, nose, mouth and whiskers."""
    p = Pic()
    face = ellipse(15.5, 18, 12, 10.5) | poly([(4.5, 14), (5, 2.5), (13, 8.5)]) | poly([(26.5, 14), (26, 2.5), (18, 8.5)])
    p.stamp(face)
    p.paint(poly([(7, 11), (7.3, 6), (10.5, 9)]))           # inner ears
    p.paint(poly([(24, 11), (23.7, 6), (20.5, 9)]))
    for ex in (10.5, 20.5):                                 # big eyes with a glint
        p.paint(ellipse(ex, 16.5, 2.3, 3))
        p.set(int(ex - 1), 15, Wt)
    p.paint({(14, 20), (15, 20), (16, 20), (17, 20), (15, 21), (16, 21)})   # nose
    p.paint({(15, 22), (16, 22), (14, 23), (13, 23), (17, 23), (18, 23)})   # mouth
    p.paint(line(0, 18, 7, 19) | line(0, 22, 7, 21) | line(24, 19, 31, 18) | line(24, 21, 31, 22))  # whiskers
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


def music():
    """Two beamed eighth notes."""
    p = Pic()

    def head(cx, cy):  # a tilted oval note head
        a = math.radians(-22)
        out = set()
        for y in range(N):
            for x in range(N):
                dx, dy = x + 0.5 - cx, y + 0.5 - cy
                u = dx * math.cos(a) + dy * math.sin(a)
                v = -dx * math.sin(a) + dy * math.cos(a)
                if (u / 4.6) ** 2 + (v / 3.3) ** 2 <= 1:
                    out.add((x, y))
        return out
    p.paint(head(8.5, 25.5) | head(23.5, 22.5))
    p.paint(rect(11, 6, 12, 25) | rect(26, 3, 27, 22))                  # stems
    p.paint(poly([(11, 5.5), (28, 1.5), (28, 6.5), (11, 10.5)]))        # beam
    p.paint(poly([(11, 11.5), (28, 7.5), (28, 10), (11, 14)]))          # second beam
    p.paint({(6, 24), (7, 23), (21, 21), (22, 20)}, Wt)                 # shine on the heads
    return p

ICONS = [
    ('hero-chess', chess), ('hero-books', books), ('hero-trash', trash), ('hero-soccer', soccer),
    ('hero-rubiks-cube', rubiks), ('hero-hong-kong', hongkong), ('hero-netflix', netflix),
    ('hero-vitasoy', vitasoy), ('hero-cat', cat), ('hero-camera', camera), ('hero-music', music),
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
    W, H = cw * cols, cw * -(-len(pics) // cols)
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

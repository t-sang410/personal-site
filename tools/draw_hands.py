"""Pixel-art hands that pull the tech stack curtains open (slots carpet-hand-left / carpet-hand-right).

Same character as the About Me face: skin tones from story-face, black shirt sleeve. The left hand's arm
comes in from the left edge and its fist sits in the right third of the square, which is where it lands
on the curtain's outer edge in the scroll animation. The right hand is the left one mirrored.

Usage: python3 tools/draw_hands.py src/assets/slots
"""
import os, sys

N = 32
PAL = {
    'K': '#151515', 'k': '#3a3a3a', 'q': '#000000',   # sleeve, sleeve highlight, sleeve shadow
    'S': '#f3cda6', 's': '#dca57c', 'L': '#b9805a',   # skin, skin shadow, crease
    'N': '#f8e2cc',                                   # knuckle / nail shine
    'W': '#ffffff',                                   # sticker outline
}


def left_hand():
    g = [['.'] * N for _ in range(N)]

    def put(x, y, c):
        if 0 <= x < N and 0 <= y < N:
            g[y][x] = c

    def rect(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                put(x, y, c)

    # sleeve from the left edge, slightly tapering toward the wrist, with a cuff
    for x in range(0, 17):
        top, bot = 11 + (x > 12), 21 - (x > 12)
        rect(x, top, x, bot, 'K')
        put(x, top, 'k'); put(x, top + 1, 'k')
        put(x, bot, 'q')
    rect(15, 12, 16, 20, 'k')                       # cuff edge
    # wrist
    rect(17, 13, 19, 19, 's')
    rect(18, 13, 19, 18, 'S')
    # back of the hand (a rounded block)
    rect(20, 10, 25, 21, 'S')
    rect(21, 9, 24, 9, 'S')
    rect(21, 22, 24, 22, 's')
    rect(20, 19, 25, 21, 's')                       # shadow under the hand
    # four curled fingers wrapping the curtain edge, one above the other
    for i, y0 in enumerate((9, 12, 15, 18)):
        rect(26, y0, 29, y0 + 2, 'S')
        put(29, y0, '.'); put(29, y0 + 2, 's')      # rounded fingertip
        put(30, y0 + 1, 's')
        rect(26, y0 + 2, 28, y0 + 2, 'L')           # crease under each finger
        put(27, y0, 'N')                            # nail shine
    rect(26, 21, 28, 21, 's')
    # thumb lying across the top of the fist
    rect(21, 7, 27, 8, 'S')
    put(28, 8, 'S'); put(21, 7, '.')
    rect(22, 8, 27, 8, 's')
    put(27, 7, 'N')
    # white sticker outline, as on the other pixel cards
    fig = {(x, y) for y in range(N) for x in range(N) if g[y][x] != '.'}
    for y in range(N):
        for x in range(N):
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
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {N} {N}" shape-rendering="crispEdges">'
            f'{paths}</svg>\n')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    left = left_hand()
    open(os.path.join(out, 'carpet-hand-left.svg'), 'w').write(svg(left))
    open(os.path.join(out, 'carpet-hand-right.svg'), 'w').write(svg([r[::-1] for r in left]))
    print('\n'.join(left))

"""Pixel-art camera for the PictureThis section (slot lucky-camera).

Traced pixel for pixel from a classic Mac-style camera icon (29 x 24 art pixels), then mirrored so the lens faces left.

Usage: python3 tools/draw_lucky_camera.py src/assets/slots
"""
import os, sys

PAL = {'#': '#000000', 'm': '#808080', 'l': '#c0c0c0', 'W': '#ffffff', 'b': '#0000d8', 'c': '#24ecfc'}

# As traced (lens on the right). '.' is white in the source: outside the camera it becomes transparent,
# and the white highlights enclosed by the camera stay white (see fill_white).
TRACE = """
............####.............
...........#m...#............
...m####..#m#llll#...m##.....
.###m...####llllll####m.##...
#llm#####lm########llm###l#..
#ml........................#.
#mmllllllllllllllllllllllll.#
#mmllllllllll#####lllllllll.#
##mllllllll##.llll##lllllll.#
#l#########lll.....m#########
#l#lmmmmm#mml..lllllm#mmmmml#
#l#lmmmm#m#mmll#####ll#mmmml#
#l#lmmmm##m#lm#######ml#mmml#
#l#lmmmm###ml###bcb###lm#mml#
#l#lmmmm###l######cb###l#mml#
#l#lmmmm###l######bc###l#mml#
#l#lmmmm###l#######cb##l#mml#
#l#lmmmm###l#######b###l#mml#
#l#lmmmmm##l#######b###l#mml#
#l#lmmmmmm#ml#####b###lm#mml#
.##lmmmmmmm#lm#######ml#mmml#
..#lmmmmmmmm#ll#####ll#mmm##.
...###########mlllllm######..
..............m#####m........
""".split()


def fill_white(rows):
    """Turn '.' cells reachable from the border (the background) transparent and every enclosed '.' white."""
    h, w = len(rows), len(rows[0])
    outside, todo = set(), [(x, y) for y in range(h) for x in range(w) if (x in (0, w - 1) or y in (0, h - 1)) and rows[y][x] == '.']
    while todo:
        x, y = todo.pop()
        if (x, y) in outside or not (0 <= x < w and 0 <= y < h) or rows[y][x] != '.':
            continue
        outside.add((x, y))
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return [''.join('W' if c == '.' and (x, y) not in outside else c for x, c in enumerate(r)) for y, r in enumerate(rows)]


def svg(rows):
    by = {}
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != '.':
                by.setdefault(c, []).append(f'M{x} {y}h1v1h-1z')
    paths = ''.join(f'<path fill="{PAL[k]}" d="{"".join(v)}"/>' for k, v in by.items())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {len(rows[0])} {len(rows)}" '
            f'shape-rendering="crispEdges">{paths}</svg>\n')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    facing_left = [row[::-1] for row in fill_white(TRACE)]
    open(os.path.join(out, 'lucky-camera.svg'), 'w').write(svg(facing_left))
    print('\n'.join(facing_left))

"""Lay out the gallery photos (section #s-legend) and write their markup and CSS.

Desktop (1200px and up): the photos drop in one by one while you scroll and pile up around the yellow note,
which is held in place on screen. Each photo is given where it sits ON SCREEN (x, y in artboard px) and when
it appears (scroll distance into the section). Everything lets go together at RELEASE, like the note.

Smaller screens (no scroll animation there, as on the reference site): a masonry grid under the note.
The bottom "Longread Designer" window is pushed down to make room, and the section grows by the same amount.

Usage: python3 tools/gallery_layout.py   (rewrites the gallery-photos blocks in index.astro and layout.css)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / 'src/pages/index.astro'
CSS = ROOT / 'src/styles/layout.css'

L, P = 676 / 900, 900 / 676  # height / width of the landscape and portrait photos
# slot number, place on the note, alt text, height/width
PHOTOS = [
    (1, 'canada', 'Friends after a night soccer game at UBC', L),
    (2, 'canada', 'Friends at the top of a hike in British Columbia', L),
    (3, 'korea', 'Family selfie on a busy shopping street in Korea', L),
    (4, 'korea', 'Reading with an iced matcha latte by the beach in Korea', P),
    (5, 'england', 'Fish and chips at a pub in London', P),
    (6, 'switzerland', 'Zurich old town at dusk', L),
    (7, 'portugal', 'Family dinner on a restaurant patio in Portugal', L),
    (8, 'portugal', 'By the marina in Portugal', L),
    (9, 'portugal', 'Grilled fish for lunch with family in Portugal', L),
    (10, 'portugal', 'In Praça do Comércio, Lisbon', P),
    (11, 'japan', 'A giant king crab at a restaurant in Japan', P),
    (12, 'hong-kong', 'Hong Kong at night from a hilltop', L),
    (13, 'canada', 'A night out with friends in Canada', 680 / 900),
]

# Desktop: photo -> (x, y on screen, width). The note sits at x 428-775, y 220-390 on screen.
DESKTOP = {
    12: (22, 48, 240), 2: (292, 38, 215), 6: (540, 34, 215), 1: (812, 46, 270),
    11: (30, 262, 135), 10: (218, 240, 140), 4: (808, 272, 130), 13: (978, 275, 205),
    7: (34, 474, 215), 5: (282, 455, 130), 9: (450, 420, 215), 8: (692, 470, 215), 3: (945, 462, 225),
}
ORDER = [7, 3, 11, 9, 8, 4, 5, 13, 10, 12, 1, 2, 6]  # order they appear in (later ones on top)
FIRST, STEP = 150, 28  # scroll (artboard px into the section) when the first appears, and between each
RELEASE = 724          # when the note lets go (its top 344 - trigger offset 220 + 600 held)
FADE = 20
DESKTOP_PUSH = 150     # extra room before the bottom window on desktop

# Smaller layouts: artboard width, left offset in the CSS calc, columns, margin, gap, title bar height,
# grid top (note bottom + space), section height, top of the bottom window, height of the blue background,
# and whether the window's body is anchored to the section bottom
GRIDS = {
    '960': dict(w=960, half=480, cols=4, margin=40, gap=20, bar=16, top=554, sec=1322, win=892, blue=1322, body_bottom=False),
    '640': dict(w=640, half=320, cols=3, margin=24, gap=16, bar=14, top=528, sec=1130, win=762, blue=1131, body_bottom=False),
    '414': dict(w=414, half=207, cols=2, margin=16, gap=14, bar=14, top=612, sec=1403, win=968, blue=968, body_bottom=True),
    '320': dict(w=320, half=160, cols=2, margin=12, gap=10, bar=12, top=638, sec=1430, win=992, blue=993, body_bottom=True),
}
MEDIA = {'960': '(min-width:960px) and (max-width:1199px)', '640': '(min-width:640px) and (max-width:959px)',
         '414': '(min-width:414px) and (max-width:639px)', '320': '(max-width:413px)'}
WINDOW = ['1714226215668', '1714226215671', '1714226215685', 'contact-card', '1714226215691', '1714226215694',
          '1714226215696', '1714226215699', '1714226215704', '1714982780189']
# On phones the Contact window is taller than the reference's (the contact card sits under the text), and its body
# is anchored to the section bottom, so the section grows by this much more. Its height is set in layout.css.
CONTACT_EXTRA = {'414': 134, '320': 124}
BODY = '1714226215668'


def height(w, r, bar):
    return round((w - 2) * r + bar + 2)


def opts(appear_at_held):
    q = lambda d: '{' + ','.join(f"&#x27;{k}&#x27;:{v}" for k, v in d.items()) + '}'
    base = dict(mx=0, my=0, sx=1, sy=1, op=1, ro=0)
    steps = [dict(base, di="&#x27;0&#x27;", dd="&#x27;0&#x27;", fi="&#x27;0&#x27;"),
             dict(base, op=0, di=0, dd="&#x27;0&#x27;", fi="&#x27;fixed&#x27;"),
             dict(base, di=FADE, dd=0, fi="&#x27;fixed&#x27;"),
             dict(base, di=appear_at_held, dd="&#x27;0&#x27;", fi="&#x27;fixed&#x27;")]
    return '[' + ','.join(q(s) for s in steps) + ']'


def build():
    appear = {n: FIRST + STEP * i for i, n in enumerate(ORDER)}
    markup, css = [], []
    for n, place, alt, r in PHOTOS:
        x, y, w = DESKTOP[n]
        held = RELEASE - appear[n] - FADE
        markup.append(
            f'<div class="el el-image gal-photo" data-e="gal-{n}" data-place="{place}" tabindex="0" '
            f'data-animate-sbs-event="scroll" data-animate-sbs-trg="0" data-animate-sbs-trgofst="{y}" '
            f'data-animate-sbs-opts="{opts(held)}"><div class="at"><Slot name="legend-photo-{n:02d}" alt="{alt}" /></div></div>')
        # before it starts it is invisible, so its resting top only decides when it starts: y + appear
        css.append(f'#s-legend .el[data-e="gal-{n}"] {{ left: calc(50% - 600px + {x}px); top: {y + appear[n]}px; '
                   f'width: {w}px; z-index: {41 + ORDER.index(n)}; }}')
    css.append(f'#s-legend .ab, #s-legend .ab-fill {{ height: {1802 + DESKTOP_PUSH}px; }}')
    css.append(', '.join(f'#s-legend .el[data-e="{e}"]' for e in WINDOW) + f' {{ translate: 0 {DESKTOP_PUSH}px; }}')
    desk_css = '@media (min-width:1200px) {\n  ' + '\n  '.join(css) + '\n}'

    out = [desk_css]
    for key, g in GRIDS.items():
        colw = (g['w'] - 2 * g['margin'] - (g['cols'] - 1) * g['gap']) / g['cols']
        cols = [g['top']] * g['cols']
        rules = []
        for n, place, alt, r in PHOTOS:
            c = cols.index(min(cols))
            x = g['margin'] + c * (colw + g['gap'])
            rules.append(f'#s-legend .el[data-e="gal-{n}"] {{ left: calc(50% - {g["half"]}px + {x:.0f}px); '
                         f'top: {cols[c]:.0f}px; width: {colw:.0f}px; z-index: 41; }}')
            cols[c] += height(colw, r, g['bar']) + g['gap']
        push = round(max(cols) - g['gap'] + 50 - g['win'])
        rules.append(f'#s-legend .gal-photo {{ --bar: {g["bar"]}px; }}')
        rules.append(f'#s-legend .ab, #s-legend .ab-fill {{ height: {g["sec"] + push + CONTACT_EXTRA.get(key, 0)}px; }}')
        rules.append(f'#s-legend .el[data-e="1713452933035"] {{ height: {g["blue"] + push}px; }}')
        moved = [e for e in WINDOW if not (g['body_bottom'] and e == BODY)]
        rules.append(', '.join(f'#s-legend .el[data-e="{e}"]' for e in moved) + f' {{ translate: 0 {push}px; }}')
        out.append(f'@media {MEDIA[key]} {{\n  ' + '\n  '.join(rules) + '\n}')
        print(f'{key}: grid ends at {max(cols) - g["gap"]:.0f}, bottom window pushed {push}px')
    for n in ORDER:
        x, y, w = DESKTOP[n]
        print(f'desktop photo {n:2d}: x {x}-{x + w}, y {y}-{y + height(w, dict((p[0], p[3]) for p in PHOTOS)[n], 16)}, appears at {appear[n]}')
    return '\n'.join(markup), '\n'.join(out)


def replace_between(text, start, end, body):
    i, j = text.index(start) + len(start), text.index(end)
    return text[:i] + '\n' + body + '\n' + text[j:]


if __name__ == '__main__':
    markup, css = build()
    PAGE.write_text(replace_between(PAGE.read_text(), '<!-- gallery-photos:start -->', '<!-- gallery-photos:end -->', markup))
    text = CSS.read_text()
    if '/* gallery-photos:start */' not in text:
        text += '\n/* gallery-photos:start */\n/* gallery-photos:end */\n'
    CSS.write_text(replace_between(text, '/* gallery-photos:start */', '/* gallery-photos:end */',
                                   '/* Generated by tools/gallery_layout.py, edit the layout there. */\n' + css))

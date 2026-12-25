# adamtsang.dev

My portfolio site: **[adamtsang.dev](https://adamtsang.dev)**

[![Preview of adamtsang.dev](public/og-image.png)](https://adamtsang.dev)

A single scrolling page built like an old desktop: pixel icons you can drag around, a terminal that types itself out, project windows that pin and animate as you scroll, and a tech stack that falls into a pixel laptop. It works from 320px phones up to wide desktop screens.

## What's on the page

| Section | What it shows |
|---|---|
| Hero | Name, role and school, a typing terminal, and draggable hobby icons |
| About Me | From Hong Kong to Vancouver, with pixel-art cards |
| Projects | [Internship Radar](https://github.com/t-sang410/internship-radar) with a skills chart, PictureThis and WrappedTs with demo videos |
| Tech Stack | Every technology as a key; hover or tap one to see where I've used it |
| Gallery | Photos from places I've been; hovering one lights up the place on the sticky note |
| Contact | Email with a copy button, LinkedIn, GitHub and my resume |

## How it's built

- **[Astro](https://astro.build)**, output as a fully static site. There's no UI framework: the page is HTML and CSS, plus a little TypeScript.
- **Fixed-size layouts.** Each section is laid out on artboards 1200, 960, 640, 414 and 320px wide, with every element placed by hand. A small script picks the right artboard for the window and scales it to fit.
- **A home-made scroll engine** (`src/scripts/motion.ts`). Elements carry their animation steps as `data-` attributes: move, scale, fade, rotate, or pin in place for a stretch of scrolling. It also handles fade-ins, the draggable icons and the pop-up menu. It respects `prefers-reduced-motion`.
- **Pixel art drawn in code.** The icons, About Me cards, curtains, hands, laptop and camera are made by small Python scripts in `tools/` that write SVGs.
- **Accessible by default.** Real links and buttons, keyboard focus styles, alt text, and screen-reader announcements for the copy button and tech stack readout.
- Hosted on **Vercel**, so every push to `main` deploys.

## Project structure

```
src/
  pages/index.astro       the whole page
  layouts/Base.astro      <head>, link preview tags, artboard scaling
  components/             Terminal, StackTable, ContactCard, Slot (image slots)
  scripts/motion.ts       scroll and hover animations, dragging, pop-ups
  styles/                 base.css (shared) and layout.css (positions per artboard)
  assets/slots/           images, picked up by name; README.md lists each one
public/                   fonts, demo videos, resume PDF, preview image
tools/                    Python scripts for the pixel art and the gallery layout
```

## Running it locally

Needs Node.js 22.23.4 or newer (24 recommended).

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # static site in dist/
```

The Python tools only use the standard library:

```bash
python3 tools/gallery_layout.py              # re-lays out the gallery photos
python3 tools/draw_icons.py src/assets/slots preview.png
```

To swap an image, drop a file with the slot's name into `src/assets/slots/`. Any `.png`, `.jpg`, `.svg`, `.gif` or `.webp` works.

## Credits

- Layout and motion are inspired by [Pixels of Susan Kare](https://susankare.tilda.ws), a longread by Anastasia Prokhorova. The yellow note and the "Return" pointer icon come from that page.
- Fonts: [Geist Mono and Geist Pixel](https://vercel.com/font) by Vercel and basement.studio, under the SIL Open Font License (`public/fonts/GEIST-LICENSE.txt`).
- Technology logos: [Simple Icons](https://simpleicons.org) (CC0); the Playwright logo © Microsoft ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)); the AWS logo from [Devicon](https://devicon.dev) (MIT).

The code and content are © Adam Tsang. Third-party assets keep their own licences.

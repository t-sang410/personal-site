# Asset slots

Drop an image here named after a slot (any of .png .jpg .gif .svg .webp), for example `hero-bomb.png`, and it replaces that placeholder. Same name in several places = same image.

| Slot name | Shown at (px wide, desktop) |
|---|---|
| `hero-chess` | done (pixel icon, label "Chess") |
| `hero-cat` | done (pixel icon, label "Cat") |
| `hero-hong-kong` | done (pixel icon, label "Hong Kong") |
| `hero-books` | done (pixel icon, label "Books") |
| `hero-netflix` | done (pixel icon, label "Netflix") |
| `hero-camera` | done (pixel icon, label "Camera") |
| `hero-rubiks-cube` | done (pixel icon, label "Rubik’s Cube") |
| `hero-vitasoy` | done (pixel icon, label "Lemon Tea") |
| `hero-trash` | done (pixel icon, label "Trash") |
| `hero-soccer` | done (pixel icon, label "Soccer") |
| `hero-music` | done (pixel icon, label "Music") |
| `loader-mac`, `loader-hello-mac`, `loader-mac-face` | removed (the loading screen was taken out) |
| `menubar-logo` | done (19px pixel-art head, tools/draw_story_art.py) |
| `menubar-menu-icon` | removed (the phone menu button is an inline SVG hamburger in index.astro) |
| `story-face` | done (pixel art, tools/draw_story_art.py; `story-face-hover` is the greyscale hover copy) |
| `story-vlt` | done (VLT pixel art; `story-vlt-hover` is the greyscale hover copy) |
| `story-hk-flag` | done (pixel art, tools/draw_story_art.py; `story-hk-flag-hover` is the greyscale hover copy) |
| `story-bucket` | done (photo) |
| `window1-image-1` | removed (the spot holds the skills bar chart, HTML in index.astro) |
| `window1-image-2` | removed (the animated radar is src/components/RadarScope.astro; the falling Claude logo now uses `window1-stack-claude`) |
| `window1-stack-python`, `-sqlite` | done (Simple Icons, CC0, tinted in brand colours) |
| `window1-stack-claude` | done (Claude starburst, tools/draw_radar.py) |
| `window1-stack-playwright` | done (official Playwright logo, © Microsoft, CC BY 4.0, from github.com/microsoft/playwright.dev; credit kept in the file) |
| `window1-books` | done (pixel posting cards, tools/draw_radar.py) |
| `window1-one-book` | removed (replaced by the "View on GitHub" button) |
| `window1-hog` | removed |
| `lucky-camera` | done (pixel-art camera facing left, tools/draw_lucky_camera.py; replaced the top-right 2x2 cluster lucky-image-5..8 and its two marks) |
| `lucky-stack-react`, `-typescript`, `-expo` | done (Simple Icons, CC0, tinted in brand colours; replaced the left cluster lucky-image-1..4 and its two marks) |
| `lucky-stack-aws` | done (AWS logo from Devicon 2.17.0, MIT; credit kept in the file) |
| `lucky-photo-cover` | done (replaced by the demo video, public/media/picturethis-demo.mp4) |
| `lucky-photo-c` | removed (it sat on top of the cover spot, which is now the video) |
| `carpet-pytorch` | done (Simple Icons, CC0, PyTorch orange). The tech stack's 8 falling slots now reuse logo files: Python, React, Claude, PyTorch, TypeScript, Next.js, FastAPI, AWS (replacing carpet-bomb, -icon, -icon-5, -icon-eraser, -spray, -icon-4, -watch, -icon-sandwatch) |
| `carpet-carpet-left`, `carpet-carpet-right` | done (pixel-art red stage curtains, tools/draw_curtains.py; the right half is the left mirrored) |
| `carpet-hand-left`, `carpet-hand-right` | done (pixel-art fists in a black sleeve, same skin tones as story-face, tools/draw_hands.py; right is the left mirrored) |
| `icons-dogcow-blue`, `-happy-mac-yellow`, `-bomb-red`, `-safe-green`, `-trash-orange` | removed (replaced by the tech stack table, src/components/StackTable.astro) |
| `icons-macintosh-comp` | done (pixel-art laptop with code on screen, tools/draw_laptop.py; the tech stack logos fall into it) |
| `icons-hello-png-1` | removed (it was the old Mac's screen; the laptop draws its own) |
| `window2-image-1` | done (replaced by the demo video, public/media/wrappedts-demo.mp4) |
| `window2-stack-nextjs`, `-fastapi`, `-d3`, `-animejs` | done (Simple Icons, CC0, tinted in brand colours; replaced window2-image-2 and -3) |
| `window2-book`, `window2-command-for-book`, `window2-piece-1`..`20` | removed (left side of the WrappedTs window cleared for the video) |
| `legend-photo-01`..`13` | done (gallery photos, resized to 900px with all metadata stripped; laid out by tools/gallery_layout.py, which also sets each photo's place on the note. They replaced legend-general-magic, -solitaire, -facebook, -macpaint, -windows, -wired, -fossil, -pinterest, -calculator, -screen-gif, -next-computer-3, -aiga-4, -aiga-gif) |
| `legend-image-1` | done (the yellow note SVG from the reference site, static.tildacdn.com …/_.svg; holds the places list) |
| `legend-return-icon` | done (the pixel mouse-pointer "Return" icon SVG from the reference site, static.tildacdn.com …/return_icon.svg; scrolls back to the top) |
| `legend-social01`, `-02`, `-03` | removed (the Contact window links are in src/components/ContactCard.astro) |
| `legend-image-2` | removed (replaced by the contact card) |
| `sources-image-1` | removed (the Sources pop-up was taken out) |
| `mobmenu-logo`, `mobmenu-social01`..`03` | removed (the phone menu keeps just its links) |

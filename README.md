# The Lantern Scriptorium

A cozy, candlelit pixel-art study game. Read classic books by candlelight at an oak desk, earn ink, keep notes and quests, run a candle focus timer, and let your familiar quiz you.

It is a web app: open the website on a phone and add it to the home screen to use it like an app. It keeps working offline after the first visit.

## Files

- `index.html`: the whole game (art, styles and code in one page)
- `books/`: the ten classic books (public domain, from Project Gutenberg)
- `manifest.webmanifest`, `sw.js`, `icons/`: what makes it installable and offline-ready
- `art/`: the pixel art (welcome scene, library wall, desk still life, wood texture)
- `tools/pixelart/paint.py`: draws all the pixel art and icons. Run `python3 tools/pixelart/paint.py art` to redraw it.
- `tools/parse.py`: turned the Gutenberg texts into `books/*.json`

When you change the game, bump `VERSION` in `sw.js` so phones pick up the new version.

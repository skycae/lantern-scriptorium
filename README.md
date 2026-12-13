# The Lantern Scriptorium

A cozy study game. Read classic books by candlelight at an oak desk, earn ink, keep notes and quests, run a candle focus timer, and let your familiar quiz you.

It is a web app: open the website on a phone and add it to the home screen to use it like an app. It keeps working offline after the first visit.

## Files

- `index.html`: the whole game (art, styles and code in one page)
- `books/`: the ten classic books (public domain, from Project Gutenberg)
- `manifest.webmanifest`, `sw.js`, `icons/`: what makes it installable and offline-ready
- `tools/`: the scripts and drawings used to build the page

When you change the game, bump `VERSION` in `sw.js` so phones pick up the new version.

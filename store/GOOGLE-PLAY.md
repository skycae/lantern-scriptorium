# Getting The Lantern Scriptorium onto Google Play

The game is already an installable web app (a "PWA"). Google Play accepts web apps wrapped as a
**Trusted Web Activity (TWA)**: a small Android app that opens the live site full-screen, with no browser bar.
Updates to the website show up in the app automatically. Only Cae can do the account, payment and upload steps.

## What's ready in this folder
- `screenshots/`: four phone screenshots at 1082×1922 (9:16), the size Play wants.
- `feature-graphic.png`: the 1024×500 banner Play shows at the top of the listing.
- `listing.md`: the app name, short description and full description, ready to paste.
- `twa-manifest.json`: settings for Google's Bubblewrap tool, if you ever build the app yourself.
- The game's `manifest.webmanifest` now has an `id`, `categories` and screenshots, which the packaging tools read.

## Cae's steps (plain version)
1. **Make a Google Play developer account** at https://play.google.com/console ($25 one-time). A personal account
   has to run a *closed test with at least 12 testers for 14 days* before the app can go public, so line up
   friends early. They need Android phones and a Google account.
2. **Build the app package with PWABuilder** (free, no installing anything):
   go to https://www.pwabuilder.com, paste `https://skycae.github.io/lantern-scriptorium/`, then
   *Package for stores → Android → Generate*. Use the package ID `io.github.skycae.scriptorium`.
   It downloads a zip containing an `.aab` file (the app) and a **signing key**.
   **Keep the signing key and its passwords somewhere safe forever.** Without them you can never update the app.
3. **Prove you own the website** so Android hides the browser bar: the zip includes an `assetlinks.json` file.
   Google only looks for it at `https://skycae.github.io/.well-known/assetlinks.json`, the root of your GitHub Pages,
   not inside the game's folder. Make a new public GitHub repo named exactly `skycae.github.io`,
   put the file at `.well-known/assetlinks.json` with an empty `.nojekyll` file at the top, and turn on Pages.
   (Ask the team: we can set that repo up for you once you make it.)
4. **In Play Console:** create the app, fill in the listing from `listing.md`, upload the screenshots and feature graphic,
   answer the content-rating and data-safety forms (the game collects no personal data; see `privacy.html`),
   set the privacy policy URL to `https://skycae.github.io/lantern-scriptorium/privacy.html`, upload the `.aab` to
   **Closed testing**, and invite your 12 testers.
5. After 14 days of testing, apply for production access, then publish.

## Things to decide
- **Price:** free with an optional tip, or $0.99 (Cae's earlier idea). A paid app can't later be made free and paid again.
- **Ads:** none (the current plan).

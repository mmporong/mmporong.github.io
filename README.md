# Hardboiled Express

The company page at https://mmporong.github.io/ and the `app-ads.txt` that our apps' ads are checked against.

Each app is a paperback on a shelf. The question it started from is the title and its icon is the cover.

## Add an app

1. Add an entry to `apps.json`: `id` (also the path of its own page, such as `/yesternow/`), `package`, `apple` (App Store link, empty until it is out), `top` (the colour along the top edge of the icon), `spine` (a darker shade), `name`, and a question and one line in `en`, `ko` and `ja`. Keep the question short enough for three lines on the cover.
2. `python build.py icon <id> <icon.png>`
3. `python build.py fonts <folder>` with `BlackHanSans-Regular.ttf`, `DelaGothicOne-Regular.ttf` and their `OFL.txt` files from Google Fonts. The covers use only the characters they need.
4. Open the page at a desktop and a phone width, then push. GitHub Pages serves the `main` branch.

Needs Python 3.12 or later with Pillow, fonttools and brotli. Fonts are under the SIL Open Font License, see `font/OFL.txt`.

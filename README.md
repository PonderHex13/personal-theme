# personal-theme

Two dark themes:

- **FORGE**: an industrial web kit. Burnt orange and steel blue on graphite, one monospace font, one stylesheet.
- **Ember**: an orange retro-terminal theme, generated from one palette for KDE Plasma, Konsole, VS Code, Vim and the web.

Live docs: **https://ponderhex13.github.io/personal-theme/** (FORGE)

## Layout

```
web/
  forge/            FORGE kit: forge.css, forge.js, fonts/
                    docs page: index.html + docs.css; examples/: one .html + .css each
    blueprint/      wireframe drawings for the docs page's blueprint band
  ember/            Ember web kit (generated, do not edit)
build/              Ember for KDE, Konsole, VS Code and Vim (generated, do not edit)
templates/          Ember sources, with $name colour placeholders
palette.toml        Ember colours
build.py            renders templates/ with palette.toml into build/ and web/ember/
install.sh          copies Ember into KDE, Konsole, VS Code and Vim
tools/
  blueprint.py      draws web/forge/blueprint/*.svg
  check.py          checks the FORGE pages: lint, links, overflow, screenshot diff
package.json        dev-only linters (html-validate, stylelint, eslint) and their configs
  pc.py, circuit.py draw Ember's pc.svg and circuit.svg into templates/web/
forge-design-system.md   FORGE's colours, type, usage rules and tokens
index.html, .nojekyll    GitHub Pages: the site root redirects to web/forge/
```

## FORGE

Use it in any page:

```html
<link rel="stylesheet" href="forge.css">
<script src="forge.js" defer></script>   <!-- optional -->
```

Copy `fonts/` next to the stylesheet. `forge.css` needs no JavaScript. `forge.js` adds the menu-bar shortcuts and dropdowns, the command palette (Ctrl+K or /), editor tabs, the status bar and the small-screen drawer.

Open `web/forge/index.html` for the docs, or the live site. The design rules are in `forge-design-system.md`.

To change the blueprint drawings, edit `tools/blueprint.py` and run it:

```sh
tools/blueprint.py
```

To check the pages after a change (needs headless Chrome; the diff needs ImageMagick):

```sh
npm install                 # once: html-validate, stylelint, eslint (dev only, nothing ships)
tools/check.py --baseline   # before: save screenshots
tools/check.py              # after: lint (source and as rendered), links, overflow at 320-1440px, what changed
```

Every page carries a Content Security Policy (`<meta http-equiv="Content-Security-Policy">`): scripts, styles, images and fonts load only from the site itself, and inline `<script>` and `<style>` are blocked (only `style="…"` attributes are allowed, for per-item values such as a bar's `--h`). Keep page code in files; `tools/check.py` fails if anything breaks the policy.

`npm run lint` runs only the linters. `forge.css` sits in a cascade layer (`@layer forge`), so a page's own CSS always overrides it.

## Ember

Edit the colours in `palette.toml`, then build and install:

```sh
./build.py      # writes build/ and web/ember/
./install.sh    # KDE Plasma, Konsole, VS Code, Vim
```

After installing, select the theme in each app:

- **Konsole**: Settings > Edit Current Profile > Appearance.
- **VS Code**: Ctrl+K Ctrl+T.
- **Vim**: add `colorscheme ember` to `~/.vimrc`.

## Publishing

The repo lives on GitLab and is push-mirrored to GitHub. GitHub Pages deploys `master` from the root, so a push to GitLab updates the live site once the mirror syncs. Push to GitLab only.

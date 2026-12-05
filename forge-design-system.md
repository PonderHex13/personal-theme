# FORGE — Industrial Design System

A dark, industrial interface theme combining modern industrial design with technical instrumentation.

## Design direction

- Almost-black graphite foundation.
- Burnt orange as the primary identity colour.
- Steel blue as the secondary technical colour.
- Clear green for success.
- Restrained, functional, information-rich and professional.
- Avoid glassmorphism, neon glow, excessive rounded cards, decorative clutter and unnecessary gradients.

## Colour system

### Neutral foundation

| Token | Name | Hex | Use |
|---|---|---|---|
| `--forge-bg` | Obsidian | `#0C0E10` | Application/page background |
| `--forge-surface` | Graphite | `#191D21` | Panels, cards and input backgrounds |
| `--forge-border` | Steel | `#363E44` | Separators (decorative, 1.6–1.8:1) |
| `--forge-hover` | Hover | `#22282D` | Hover and active rows; every text colour stays at 4.5:1 or more on it, except secondary grey, which brightens to text colour there |
| `--forge-border-control` | Steel light | `#5F6B73` | Borders of inputs and other controls (3.1:1 on Graphite, 3.5:1 on Obsidian, meets WCAG 1.4.11) |

Keep the neutral foundation to these shades. Do not add extra grey steps without a demonstrated component need.

### Brand colours

| Token | Name | Hex | Use |
|---|---|---|---|
| `--forge-orange` | Burnt orange | `#D97835` | Primary identity, primary actions, active and focus states |
| `--forge-orange-hover` | Orange hover | `#E58A48` | Hover state for orange actions |
| `--forge-on-orange` | On orange | `#0C0E10` | Text and icons on orange fills (6.2:1; white fails at 3.1:1) |
| `--forge-blue` | Steel blue | `#5596B5` | Links, information and secondary actions |
| `--forge-blue-hover` | Blue hover | `#70B7CE` | Hover state for blue actions |
| `--forge-selection` | Selection | `#1F3A48` | Background of selected rows, items and text |

### Status colours

| Token | Name | Hex | Use |
|---|---|---|---|
| `--forge-success` | Green | `#5CB06A` | Successful operations and positive status |
| `--forge-warning` | Amber | `#BCA434` | Warnings and attention required |
| `--forge-error` | Red | `#F27978` | Errors and failed states |
| `--forge-info` | Steel blue | `#5596B5` | Informational status |
| `--forge-progress` | Steel blue | `#5596B5` | In progress: running, syncing, queued |

Do not use colour as the only way to communicate status; pair it with text, icons or another clear indicator.

### Text colours

| Token | Hex | Use |
|---|---|---|
| `--forge-text` | `#AEB6BB` | Primary text |
| `--forge-text-secondary` | `#808B93` | Everything secondary: supporting text, labels, metadata, placeholders, table headers |

Two text levels only: primary and secondary. Secondary is 4.9:1 on Graphite, at the readability floor for small text, so there is no third, dimmer grey.

Disabled controls should use a semantic disabled treatment (for example, reduced opacity) rather than adding another permanent neutral palette colour.

## Typography

FORGE uses one typeface for everything: **Noto Sans Mono**. Headings, body text, controls, labels, data and code all share it; hierarchy comes from size, weight and colour, not from switching fonts.

| Role | Size | Weight | Use |
|---|---|---|---|
| Heading | 22px | 600 | Page and section headings |
| Body | 14px | 400 | Paragraphs, controls, navigation |
| Data / code | 13px | 400 | Tables, metrics, code blocks |
| Label | 11–12px | 600 | Form labels, table headers (uppercase with 0.06em tracking for headers) |

- Font reference: [Noto Sans Mono](https://fonts.google.com/noto/specimen/Noto+Sans+Mono)
- Self-host the font files (SIL Open Font License) so it looks the same on every device. Include the Latin Extended-A range so Slovenian and Croatian letters (č š ž ć đ) do not fall back to another font.
- Turn ligatures off in UI text (`font-variant-ligatures: none`).
- Why this font: it is the default monospace on Fedora/KDE, part of the Noto family Android is built on, freely available everywhere, neutral and very readable at small sizes.

## Geometry and interaction

| Property | Specification |
|---|---|
| Border radius | 3px default; generally stay within 2–4px |
| Border width | 1px; controls use `--forge-border-control`, separators `--forge-border` |
| Spacing scale | 4, 8, 12, 16, 24 and 32px |
| Motion | 150ms ease |
| Focus | Clearly visible orange focus outline |
| Density | Medium to information-rich |
| Shadows | Minimal; prefer tonal contrast and borders |

Use flat surfaces and subtle tonal separation. Avoid large soft shadows and highly rounded, pill-shaped UI elements except where the component's function calls for them.

## Semantic usage rules

The split: **orange is you and action, blue is the system and information.**

- **Orange:** identity, primary action, where you are now (current page, open tab, current row in a keyboard-driven list) and keyboard focus. Text on orange fills is always `--forge-on-orange` (dark), never white.
- **Blue:** things you can follow or read, and things the system tells you:
  - **Links and secondary actions:** text links, breadcrumbs, linked cards, outline and ghost buttons.
  - **Selection:** selected rows and items, checked checkboxes and radios, highlighted text. Use the `--forge-selection` tint with a 2px blue edge, so selection is not shown by colour alone. "Selected" (blue) is different from "current" (orange).
  - **In progress:** running, syncing, queued, processing. Pair with a label or animated dot.
  - **Data:** charts, bars, meters and progress bars are blue by default; orange marks only the single value to look at (today, the maximum, the selected point).
  - **Information:** info alerts, tooltips, count and "new" badges, syntax colours in code.
- **Green:** success.
- **Amber:** warning.
- **Red:** error or destructive state.
- **Neutrals:** structure, hierarchy and separation. Navigation chrome (menus, sidebar, tabs) and headings stay neutral.

Keep blue to text, lines, icons and small fills. Do not use it for large areas (backgrounds, panels, big buttons): saturated orange and blue side by side in large blocks clash. Primary buttons stay orange.

Keep these meanings consistent across applications. Do not use orange and blue interchangeably for arbitrary decoration.

## CSS custom properties

```css
:root {
  color-scheme: dark;

  /* FORGE — neutral foundation */
  --forge-bg: #0C0E10;
  --forge-surface: #191D21;
  --forge-border: #363E44;
  --forge-hover: #22282D;
  --forge-border-control: #5F6B73;

  /* Text */
  --forge-text: #AEB6BB;
  --forge-text-secondary: #808B93;

  /* Brand */
  --forge-orange: #D97835;
  --forge-orange-hover: #E58A48;
  --forge-on-orange: #0C0E10;
  --forge-blue: #5596B5;
  --forge-blue-hover: #70B7CE;

  /* Status */
  --forge-success: #5CB06A;
  --forge-warning: #BCA434;
  --forge-error: #F27978;
  --forge-info: var(--forge-blue);
  --forge-progress: var(--forge-blue);

  /* Semantic roles */
  --forge-action-primary: var(--forge-orange);
  --forge-action-secondary: var(--forge-blue);
  --forge-link: var(--forge-blue);
  --forge-selection: #1F3A48;          /* selected rows/items; text on it: --forge-text 5.8:1 */
  --forge-selection-edge: var(--forge-blue);
  --forge-data: var(--forge-blue);
  --forge-data-highlight: var(--forge-orange);
  --forge-focus: var(--forge-orange);

  /* Geometry */
  --forge-radius: 3px;
  --forge-border-width: 1px;

  /* Typography */
  --forge-font: "Noto Sans Mono", ui-monospace, "Cascadia Mono", Consolas,
                "Droid Sans Mono", "DejaVu Sans Mono", "Liberation Mono", monospace;

  /* Motion */
  --forge-transition: 150ms ease;
}
```

## Blueprint band

The page background stays plain Obsidian. One area per page, normally the top, can carry a blueprint band (`.bp-bg`):

- A steel-blue grid (16px minor, 80px major) that fades out toward the bottom of the band.
- Isometric wireframe drawings in steel blue with grey labels and dimensions, placed to the right of the text (`.bp-stage`).
- With `.bp-carousel`, three drawings cross-fade every 7 seconds. Hover pauses it; reduced motion shows only the first.

Keep the band blue: orange stays reserved for action and location. The drawings are generated by `tools/blueprint.py` into `web/forge/blueprint/` and loaded as ordinary images.

## Where styles live

`forge.css` is wrapped in `@layer forge`, so page CSS always wins over it without `!important` or specificity tricks. It holds every component, including the ones first built for the example pages: switch and setting rows, stat tiles, bar chart, activity list, side navigation, avatar and byline, long-form `.prose`, field errors and status badges. A page's own layout (its grid, widths and spacing) goes in a separate stylesheet linked after `forge.css`, as in `examples/blog.css` and `docs.css`, written with kit variables. No `<style>` blocks in pages. Avoid `style="…"` attributes except for per-item data such as a bar's `--h`. Pages carry a Content Security Policy that blocks inline `<script>` and `<style>`, so page code must live in files.

## Small screens

FORGE pages work from 320px phones up. Below 800px:

- Side navigation moves into a drawer: `<aside class="drawer" id="…">` plus `<button class="drawer-toggle" aria-controls="…">Menu</button>` in the top bar (needs `forge.js`).
- `.sidenav` becomes a row of links; rows of links (`.nav`, `.sidenav`, tab rows) scroll sideways instead of wrapping or overflowing; search fields and shortcut-key hints drop out on phones.
- Wide tables go in `<div class="table-wrap">` so they scroll on their own.
- The blueprint band stacks: text first, drawing below it.

## Implementation notes

1. Treat these values as design tokens, not as a requirement to use every token in every component.
2. Build component states from semantic roles: default, hover, active, focus, disabled, success, warning and error.
3. Maintain readable text contrast against Obsidian and Graphite surfaces.
4. Use the same token meanings across web applications and desktop/application themes.
5. Add a token only when a real component or accessibility requirement cannot be handled by the existing system.

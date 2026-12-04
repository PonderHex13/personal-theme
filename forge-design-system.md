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
| `--forge-border` | Steel | `#30383E` | Separators and subtle hover surfaces (decorative, 1.4–1.6:1) |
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

### Status colours

| Token | Name | Hex | Use |
|---|---|---|---|
| `--forge-success` | Green | `#55B86A` | Successful operations and positive status |
| `--forge-warning` | Amber | `#E6C75A` | Warnings and attention required |
| `--forge-error` | Red | `#DA6258` | Errors and failed states |
| `--forge-info` | Steel blue | `#5596B5` | Informational status |

Do not use colour as the only way to communicate status; pair it with text, icons or another clear indicator.

### Text colours

| Token | Hex | Use |
|---|---|---|
| `--forge-text` | `#E7EAEC` | Primary text |
| `--forge-text-secondary` | `#A0A9AF` | Supporting text and labels |
| `--forge-text-muted` | `#87949D` | Low-emphasis metadata |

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

- **Orange:** primary action, identity, active selection and keyboard focus. Text on orange fills is always `--forge-on-orange` (dark), never white.
- **Blue:** links, information and secondary actions.
- **Green:** success.
- **Amber:** warning.
- **Red:** error or destructive state.
- **Neutrals:** structure, hierarchy and separation.

Keep these meanings consistent across applications. Do not use orange and blue interchangeably for arbitrary decoration.

## CSS custom properties

```css
:root {
  color-scheme: dark;

  /* FORGE — neutral foundation */
  --forge-bg: #0C0E10;
  --forge-surface: #191D21;
  --forge-border: #30383E;
  --forge-border-control: #5F6B73;

  /* Text */
  --forge-text: #E7EAEC;
  --forge-text-secondary: #A0A9AF;
  --forge-text-muted: #87949D;

  /* Brand */
  --forge-orange: #D97835;
  --forge-orange-hover: #E58A48;
  --forge-on-orange: #0C0E10;
  --forge-blue: #5596B5;
  --forge-blue-hover: #70B7CE;

  /* Status */
  --forge-success: #55B86A;
  --forge-warning: #E6C75A;
  --forge-error: #DA6258;
  --forge-info: var(--forge-blue);

  /* Semantic roles */
  --forge-action-primary: var(--forge-orange);
  --forge-action-secondary: var(--forge-blue);
  --forge-link: var(--forge-blue);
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

## Implementation notes

1. Treat these values as design tokens, not as a requirement to use every token in every component.
2. Build component states from semantic roles: default, hover, active, focus, disabled, success, warning and error.
3. Maintain readable text contrast against Obsidian and Graphite surfaces.
4. Use the same token meanings across web applications and desktop/application themes.
5. Add a token only when a real component or accessibility requirement cannot be handled by the existing system.

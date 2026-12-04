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
| `--forge-border` | Steel | `#30383E` | Borders, separators and subtle hover surfaces |

Keep the neutral foundation to these three shades. Do not add extra grey steps without a demonstrated component need.

### Brand colours

| Token | Name | Hex | Use |
|---|---|---|---|
| `--forge-orange` | Burnt orange | `#D97835` | Primary identity, primary actions, active and focus states |
| `--forge-orange-hover` | Orange hover | `#E58A48` | Hover state for orange actions |
| `--forge-blue` | Steel blue | `#5596B5` | Links, information and secondary actions |
| `--forge-blue-hover` | Blue hover | `#70B7CE` | Hover state for blue actions |

### Status colours

| Token | Name | Hex | Use |
|---|---|---|---|
| `--forge-success` | Green | `#55B86A` | Successful operations and positive status |
| `--forge-warning` | Amber | `#E0B45C` | Warnings and attention required |
| `--forge-error` | Red | `#D45B51` | Errors and failed states |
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

| Role | Typeface | Use |
|---|---|---|
| UI | Inter | General interface text, controls and navigation |
| Monospace | IBM Plex Mono | Code, metrics, identifiers, technical labels and tabular data |
| Display (optional) | Barlow Condensed | Selected headings and display elements |

Font references:
- [Inter](https://fonts.google.com/specimen/Inter)
- [IBM Plex Mono](https://fonts.google.com/specimen/IBM+Plex+Mono)
- [Barlow Condensed](https://fonts.google.com/specimen/Barlow+Condensed)

Use Barlow Condensed selectively. Inter remains the default interface typeface.

## Geometry and interaction

| Property | Specification |
|---|---|
| Border radius | 3px default; generally stay within 2–4px |
| Border width | 1px |
| Spacing scale | 4, 8, 12, 16, 24 and 32px |
| Motion | 150ms ease |
| Focus | Clearly visible orange focus outline |
| Density | Medium to information-rich |
| Shadows | Minimal; prefer tonal contrast and borders |

Use flat surfaces and subtle tonal separation. Avoid large soft shadows and highly rounded, pill-shaped UI elements except where the component's function calls for them.

## Semantic usage rules

- **Orange:** primary action, identity, active selection and keyboard focus.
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

  /* Text */
  --forge-text: #E7EAEC;
  --forge-text-secondary: #A0A9AF;
  --forge-text-muted: #87949D;

  /* Brand */
  --forge-orange: #D97835;
  --forge-orange-hover: #E58A48;
  --forge-blue: #5596B5;
  --forge-blue-hover: #70B7CE;

  /* Status */
  --forge-success: #55B86A;
  --forge-warning: #E0B45C;
  --forge-error: #D45B51;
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
  --forge-font-ui: "Inter", sans-serif;
  --forge-font-mono: "IBM Plex Mono", monospace;
  --forge-font-display: "Barlow Condensed", sans-serif;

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

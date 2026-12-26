# Linear mode

Use this mode only when the user requests `linear` mode. Inspect [linear-workflow-dark.png](../assets/linear-workflow-dark.png) before producing a diagram. This guide records the visual grammar.

## Composition

- Use a sparse horizontal flow with large, uninterrupted areas of empty canvas.
- Favor the sequence `group or source stack → central service → group or destination stack` when it matches the system meaning.
- Place related peers in dashed rounded boundaries. Keep the group label inside the top-left corner with generous space below it.
- Keep repeated cards equal in width and height. A group can end with an ellipsis when the input explicitly indicates more peers.
- Do not add a process breadcrumb, dotted grid, divider, icon tile, or decorative panel.

## Typography

- Use a neutral monospaced stack such as `ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace`.
- Use uppercase labels and card text when the source wording permits it. Preserve the user's exact casing when it is meaningful.
- Use medium weight, open line spacing, and visible letter spacing. Avoid bold display type.
- Make group labels quieter than card titles. Make descriptions quieter than titles.

## Theme tokens

The light values are a deliberate companion palette with identical geometry.

| Token | Dark | Light |
|---|---|---|
| Canvas | `#101113` | `#F7F7F8` |
| Card | `#1D1E21` | `#FFFFFF` |
| Border | `#292A2D` | `#E2E3E5` |
| Boundary | `#3B3D41` | `#C9CBCF` |
| Primary text | `#C5CCD6` | `#303238` |
| Secondary text | `#888D94` | `#767A80` |
| Tertiary text | `#5B5E64` | `#A0A3A8` |
| Connector | `#484B50` | `#9FA3A8` |
| Positive accent | `#26913F` | `#1D8F3B` |

Use accent color only when the input assigns semantic meaning, as in event-type icons. Keep vendor or agent marks monochrome unless authentic approved assets require color.

## Cards and boundaries

- Use flat cards with a 1 px border, a 14–16 px radius, and no visible shadow.
- Use 18–24 px horizontal padding and vertically center single-line nodes.
- For a two-line event card, place the icon at the title baseline and indent the description to the title start.
- Use a 1 px dashed boundary with long, quiet dashes and a 20–24 px radius.
- Keep boundary labels unboxed.

## Connectors

- Use 1.25–1.5 px solid strokes with small filled triangular arrowheads.
- Use shallow cubic Bézier curves for fan-in and fan-out paths. Use a straight rail for the middle peer when that improves alignment.
- Mark the exposed start of a connector with a small filled dot when it begins outside a boundary.
- Route all paths behind cards and boundaries. Keep curves smooth and avoid right-angle elbows unless the input requires them.
- Use low contrast. Connectors should explain the flow without becoming the main visual element.

## Brand boundary

`linear` is the visual mode name. It does not mean that Linear is part of the depicted system. Do not add the Linear wordmark, logo, colors, product names, or implied endorsement unless the user explicitly includes Linear as a system node.

## Template

Start from `assets/linear-workflow.html` when the requested graph resembles grouped fan-in or fan-out. Its rendered references are `assets/linear-workflow-dark.png` and `assets/linear-workflow-light.png`. Adapt its semantic HTML and connector coordinates; do not reuse its placeholder text as system claims.

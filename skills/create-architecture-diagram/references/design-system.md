# Shared architecture diagram rules

Apply these rules to both `railway` and `linear` modes. The selected mode reference owns its typography, palette, card treatment, connector shape, and background treatment.

## Canvas and themes

- Default to 1600×900 at 16:9.
- Keep generous uninterrupted space around the graph.
- Keep dark and light themes in one DOM and switch only CSS variables.
- Define deliberate light tokens. Do not derive light mode by simple color inversion.
- For another canvas size, update the HTML canvas, SVG view box, and coordinates together.

## Components

- Give repeated peers one fixed component size. Wrap or tighten content inside it.
- Keep card titles, descriptions, group labels, and edge labels semantically separate.
- Use one spacing grid and align peer cards to it.

## Connectors and boundaries

- Place one SVG layer behind all cards.
- Use two parallel lanes for opposite directions when one component both sends and receives, with labels outside the strokes.
- Use arrows at both ends for shared read-and-write state.
- Fan branches from one junction instead of drawing independent diagonals.
- Never cross text or run a connector through a card.
- Use a transparent dashed rounded boundary for a runtime, environment, cluster, network, trust zone, or policy group.
- Put the boundary label at the top-left unless the supplied reference requires another position.
- Keep more space around a group than inside its cards.

## Logos and icons

- The templates contain generic inline SVG icons and no proprietary logo files.
- Use a supplied logo when available.
- If retrieval is requested, use an official brand source when possible and inspect the file before use.
- Use a vendor mark only when that vendor is part of the described system.
- Use generic line icons for concepts such as queues, databases, people, policies, and notifications.
- Record any external asset source in the project handoff when its license or provenance matters.

The mode name is not a brand instruction. In `linear` mode, do not insert Linear's name or mark unless Linear is an explicit node in the user's system.

## Quality gates

- Exact text and edge-direction inventories pass.
- Equal-dimension peers are measurable in CSS.
- Dark and light screenshots come from the same DOM.
- Theme changes do not move elements.
- Typography, connector treatment, background treatment, and card styling all match the selected mode.
- Logos, if used, remain recognizable at final size.
- Full-resolution inspection finds no overlap, truncation, ambiguous edge, or unrequested brand element.

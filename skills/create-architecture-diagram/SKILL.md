---
name: create-architecture-diagram
description: Create precise architecture diagrams and system-flow images in railway or linear visual modes. Use when turning a sketch, screenshot, rough flowchart, infrastructure topology, workflow, or written node-and-edge specification into editable HTML and matching dark and light PNGs with exact text, grouping, and connector semantics.
license: MIT
---

# Create Architecture Diagram

Create precise, reusable architecture graphics from rough diagrams or written flows. Default to the **railway** visual mode and return paired dark and light PNGs plus an editable HTML source.

## Select the visual mode

Visual mode and graph layout are separate choices. For example, a linear pipeline can use either visual mode.

- **railway (default):** Use the existing dotted-grid canvas, proportional sans-serif type, bordered cards, compact icon boxes, and dashed orthogonal connectors. Read [references/railway.md](references/railway.md).
- **linear:** Use the sparse near-black canvas, monospaced uppercase labels, low-contrast dashed group boundaries, flat cards, and thin solid curved connectors shown in `assets/linear-workflow-dark.png`. Use this only when the user requests `linear` mode. Read [references/linear.md](references/linear.md).

Read [references/design-system.md](references/design-system.md) for rules shared by both modes. Read only the selected mode reference unless comparing modes is part of the request. A mode controls visual grammar; it does not authorize adding a company name, logo, or product that is absent from the input.

## Establish the visual identity

1. Inspect the user input and each relevant visual reference with the environment's image-inspection tool.
2. Select the visual mode. Use `railway` when the user does not name one.
3. Select one identity mode:
   - **Provided brand system:** use the supplied logos, colors, fonts, and examples exactly.
   - **Named company without supplied assets:** use the neutral system unless the user asks you to retrieve official brand assets.
   - **No company specified:** use the neutral system.
4. Use the nearest generic template for the selected visual mode:
   - **railway:** `assets/linear-pipeline.html` or `assets/grouped-runtime-flow.html`
   - **linear:** `assets/linear-workflow.html`
5. Inspect the matching dark or light reference PNG when a visual example will help. The linear template renders to `assets/linear-workflow-dark.png` and `assets/linear-workflow-light.png`.

Do not infer a company's visual identity from memory. Do not describe the neutral system as another company's style.

## Preserve the system meaning

Before drawing, inventory:

- exact text strings;
- nodes and their hierarchy;
- directed, bidirectional, and branching edges;
- environment, trust, ownership, or policy boundaries;
- products that require authentic marks;
- repeated node types that require equal dimensions.

Preserve the user's wording. Do not add technical claims, products, prices, people, or permissions that are not in the input.

## Choose the layout

- **Linear pipeline:** sequential stages on one rail.
- **Grouped runtime:** nodes inside an environment, cluster, network, or trust boundary.
- **Branching outcomes:** one junction fans into equal outcome cards.
- **Request and response loop:** parallel labeled lanes for opposite directions.
- **Shared state:** a bidirectional edge when a component both reads and writes.

Use one grid. Repeated peers must have identical outer width, height, radius, border, and gap. Reflow content inside the fixed component instead of widening one peer.

## Use logos and icons correctly

The bundled templates use only generic inline line icons. The `linear` mode name does not make Linear a node or permit use of its logo. When the input names a company or product:

- prefer user-supplied or official logo files;
- use the mark only on the node that represents that company or product;
- verify that the mark is current and recognizable at the final size;
- keep generic concepts as restrained line icons;
- preserve trademark ownership and do not imply endorsement.

Do not invent a substitute logo for a named product. Do not add a vendor logo merely as decoration.

## Produce the final diagram

Use image generation only for an optional concept pass. For text-heavy or alignment-sensitive work, create the final as deterministic HTML and CSS:

- use a 1600×900 canvas unless the user specifies another size;
- keep both themes in one HTML file with CSS variables;
- put SVG connectors behind cards;
- use semantic HTML for text;
- use inline generic SVG icons or local approved logo assets;
- define repeated node dimensions once in CSS.

Render both themes with:

```bash
node scripts/render_diagram.cjs <html-file> <output-directory> <output-prefix> [width] [height]
```

Deterministic PNG rendering requires Node.js and Playwright. An image-inspection tool is recommended for final validation. The renderer first checks the active Node environment for Playwright. It also supports a configured `NODE_PATH` and a bundled runtime fallback when available. If Playwright is unavailable, use the environment's dependency setup. Do not install packages without the user's permission.

```bash
NODE_PATH="<node_modules path>" node scripts/render_diagram.cjs <html-file> <output-directory> <output-prefix> [width] [height]
```

When using a non-default canvas, update the HTML canvas dimensions, connector view box, and layout geometry before rendering.

## Validate before handoff

Inspect both full-resolution outputs with the available image tool, then verify:

- every requested phrase appears in the intended place;
- no requested node, action, boundary, or restriction is missing;
- edge directions and labels match the input;
- connectors stay behind cards and do not cross text;
- repeated peers have equal measured dimensions;
- dark and light outputs use identical geometry and content;
- all marks map to the correct products;
- no unrequested company, product, person, price, or brand color appears;
- the output follows the selected visual mode without mixing railway and linear tokens;
- PNG dimensions match the requested canvas.

Fix failures before presenting the files.

## Output

Return links to both PNGs and the editable HTML source. State the canvas size, identity mode, and any deterministic layout guarantees.

## Avoid

- company-specific defaults when the user did not provide a company;
- imitation of a named company's style without supplied or approved references;
- hand-drawn flowchart styling;
- bright filled cards or excessive gradients;
- special borders that imply hierarchy without user input;
- inconsistent peer-card sizes;
- duplicated labels, connector forests, or dangling lines;
- generated raster text when exact wording matters.

#!/usr/bin/env node

const fs = require("fs");
const os = require("os");
const path = require("path");
const { pathToFileURL } = require("url");

function loadPlaywright() {
  try {
    return require("playwright");
  } catch (initialError) {
    const roots = (process.env.NODE_PATH || "").split(path.delimiter).filter(Boolean);
    roots.push(
      path.join(
        os.homedir(),
        ".cache",
        "codex-runtimes",
        "codex-primary-runtime",
        "dependencies",
        "node",
        "node_modules",
      ),
    );

    for (const root of roots) {
      const candidate = path.join(root, "playwright");
      if (!fs.existsSync(candidate)) continue;
      try {
        return require(candidate);
      } catch {
        // Continue checking configured dependency roots.
      }
    }

    const error = new Error(
      "Unable to resolve Playwright. Install it in the active Node environment or set NODE_PATH.",
    );
    error.cause = initialError;
    throw error;
  }
}

const templateCases = [
  {
    file: path.resolve(__dirname, "../assets/linear-pipeline.html"),
    peerSelectors: [".cards .card"],
  },
  {
    file: path.resolve(__dirname, "../assets/grouped-runtime-flow.html"),
    peerSelectors: [".runtime-card", ".outcome-card"],
  },
  {
    file: path.resolve(__dirname, "../assets/linear-workflow.html"),
    peerSelectors: [".event-card", ".agent-card"],
  },
];

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function sameSize(rects) {
  return rects.every(
    (rect) => rect.width === rects[0].width && rect.height === rects[0].height,
  );
}

async function snapshot(page, peerSelectors) {
  return page.evaluate((selectors) => {
    const rect = (element) => {
      const box = element.getBoundingClientRect();
      return {
        x: box.x,
        y: box.y,
        width: box.width,
        height: box.height,
      };
    };

    return {
      canvas: rect(document.querySelector(".canvas")),
      documentSize: {
        width: document.documentElement.scrollWidth,
        height: document.documentElement.scrollHeight,
      },
      text: document.body.innerText,
      geometry: Array.from(
        document.querySelectorAll(".card, .boundary, .policy, .edge-label"),
      ).map(rect),
      peers: selectors.map((selector) =>
        Array.from(document.querySelectorAll(selector)).map(rect),
      ),
      invalidImages: Array.from(document.images)
        .filter((image) => !image.complete || image.naturalWidth === 0)
        .map((image) => image.getAttribute("src")),
    };
  }, peerSelectors);
}

async function validate() {
  const { chromium } = loadPlaywright();
  const chromeCandidates = [
    process.env.CHROME_BIN,
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
  ].filter(Boolean);
  const executablePath = chromeCandidates.find((candidate) => fs.existsSync(candidate));
  const browser = await chromium.launch({
    headless: true,
    ...(executablePath ? { executablePath } : {}),
  });

  try {
    const page = await browser.newPage({
      viewport: { width: 1600, height: 900 },
      deviceScaleFactor: 1,
    });

    for (const template of templateCases) {
      assert(fs.existsSync(template.file), `Missing template: ${template.file}`);
      const url = pathToFileURL(template.file).href;
      const snapshots = {};

      for (const theme of ["dark", "light"]) {
        await page.goto(`${url}?theme=${theme}`, { waitUntil: "load" });
        await page.evaluate(() => document.fonts.ready);
        snapshots[theme] = await snapshot(page, template.peerSelectors);
      }

      const { dark, light } = snapshots;
      assert(dark.canvas.width === 1600 && dark.canvas.height === 900, "Invalid canvas size");
      assert(
        dark.documentSize.width === 1600 && dark.documentSize.height === 900,
        "Template overflows the canvas",
      );
      assert(dark.text === light.text, "Theme variants contain different text");
      assert(
        JSON.stringify(dark.geometry) === JSON.stringify(light.geometry),
        "Theme variants use different geometry",
      );
      assert(dark.invalidImages.length === 0, "Dark theme has an invalid image asset");
      assert(light.invalidImages.length === 0, "Light theme has an invalid image asset");

      for (const peerGroup of dark.peers) {
        assert(peerGroup.length > 1, "Peer selector did not match a repeated component");
        assert(sameSize(peerGroup), "Repeated peers do not have equal dimensions");
      }
    }
  } finally {
    await browser.close();
  }

  console.log(`Validated ${templateCases.length} templates in dark and light themes.`);
}

validate().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});

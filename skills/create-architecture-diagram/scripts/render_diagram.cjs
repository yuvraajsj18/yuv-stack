#!/usr/bin/env node

const fs = require("fs");
const os = require("os");
const path = require("path");
const { pathToFileURL } = require("url");

function loadPlaywright() {
  try {
    return require("playwright");
  } catch (initialError) {
    const nodePathEntries = (process.env.NODE_PATH || "")
      .split(path.delimiter)
      .filter(Boolean);
    const codexRuntimeModules = path.join(
      os.homedir(),
      ".cache",
      "codex-runtimes",
      "codex-primary-runtime",
      "dependencies",
      "node",
      "node_modules",
    );

    for (const moduleRoot of [...nodePathEntries, codexRuntimeModules]) {
      const playwrightPath = path.join(moduleRoot, "playwright");
      if (!fs.existsSync(playwrightPath)) continue;
      try {
        return require(playwrightPath);
      } catch {
        // Continue so one invalid dependency root does not hide a working one.
      }
    }

    const error = new Error(
      [
        "Unable to resolve Playwright.",
        "Provide Playwright in the active Node environment or set NODE_PATH to its node_modules directory.",
      ].join("\n"),
    );
    error.cause = initialError;
    throw error;
  }
}

const { chromium } = loadPlaywright();
const [htmlArg, outputDirArg, prefixArg, widthArg = "1600", heightArg = "900"] =
  process.argv.slice(2);

if (!htmlArg || !outputDirArg || !prefixArg) {
  console.error(
    "Usage: node render_diagram.cjs <html-file> <output-directory> <output-prefix> [width] [height]",
  );
  process.exit(2);
}

const htmlPath = path.resolve(htmlArg);
const outputDir = path.resolve(outputDirArg);
const width = Number.parseInt(widthArg, 10);
const height = Number.parseInt(heightArg, 10);

if (!fs.existsSync(htmlPath)) {
  console.error(`HTML file does not exist: ${htmlPath}`);
  process.exit(2);
}

if (!Number.isInteger(width) || !Number.isInteger(height) || width < 1 || height < 1) {
  console.error("Width and height must be positive integers.");
  process.exit(2);
}

fs.mkdirSync(outputDir, { recursive: true });

const chromeCandidates = [
  process.env.CHROME_BIN,
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/Applications/Chromium.app/Contents/MacOS/Chromium",
].filter(Boolean);
const executablePath = chromeCandidates.find((candidate) => fs.existsSync(candidate));

async function render() {
  const browser = await chromium.launch({
    headless: true,
    ...(executablePath ? { executablePath } : {}),
  });

  try {
    const page = await browser.newPage({
      viewport: { width, height },
      deviceScaleFactor: 1,
    });
    const baseUrl = pathToFileURL(htmlPath).href;

    for (const theme of ["dark", "light"]) {
      await page.goto(`${baseUrl}?theme=${theme}`, { waitUntil: "load" });
      await page.evaluate(() => document.fonts.ready);
      await page.waitForFunction(() =>
        Array.from(document.images).every((image) => image.complete),
      );

      const invalidImages = await page.evaluate(() =>
        Array.from(document.images)
          .filter((image) => image.naturalWidth === 0)
          .map((image) => image.getAttribute("src")),
      );
      if (invalidImages.length) {
        throw new Error(`Unresolved image assets: ${invalidImages.join(", ")}`);
      }

      await page.screenshot({
        path: path.join(outputDir, `${prefixArg}-${theme}.png`),
        type: "png",
      });
    }
  } finally {
    await browser.close();
  }
}

render().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});

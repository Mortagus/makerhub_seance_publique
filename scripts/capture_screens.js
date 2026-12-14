// Takes the screenshots of the web interface used by the project report
// (src/seance_publique/api/static/dossier/, scale 1) and by the jury deck
// (docs/presentation/captures/, scale 2), in one browser session on the real
// application: real model calls, about 0.05 $ per run.
//
// Workstation tools, not project dependencies: the puppeteer bundled with
// mermaid-cli and the system Chrome.
//
//   make serve                     # in another terminal (HF_HUB_OFFLINE=1)
//   make captures                  # or, by hand:
//   NODE_PATH=<mermaid-cli>/node_modules node scripts/capture_screens.js [base url]
//
// Every selector the script relies on is in SELECTORS: after a restyle of the
// interface, update them there. Each state is captured once at scale 2 (deck),
// then at scale 1 (report) without reloading, so the layout is identical.

"use strict";

const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer");

const ROOT = path.resolve(__dirname, "..");
// CAPTURES_DIR=<folder>: a preview run, written there instead of in the repository.
const PREVIEW_DIR = process.env.CAPTURES_DIR;
const REPORT_DIR = PREVIEW_DIR ? path.join(PREVIEW_DIR, "dossier")
  : path.join(ROOT, "src", "seance_publique", "api", "static", "dossier");
const DECK_DIR = PREVIEW_DIR ? path.join(PREVIEW_DIR, "deck") : path.join(ROOT, "docs", "presentation", "captures");
const BASE_URL = process.argv[2] || "http://seance.localhost:8000";
const CHROME = process.env.CHROME || "/usr/bin/google-chrome";
const VIEWPORT = { width: 1500, height: 950 };
const ANSWER_TIMEOUT_MS = 180_000;

const QUESTIONS = {
  // Test scenario: the question does not name the municipality.
  timeline: "Qu'a décidé le conseil récemment sur les écoles communales ?",
  timelineMunicipality: "Hannut",
  // Out of scope: the Region is competent (the question of the report and the deck).
  refusal: "Pourquoi le bus scolaire de mon enfant ne passe plus à Hannut ?",
};

const SELECTORS = {
  question: "#question",
  send: "#envoyer",
  coverageRow: "#communes-couvertes li .nombre",
  lastBotMessage: ".message.chatbot:last-of-type",
  waitingMessage: ".message.chatbot.attente",
  progressStep: ".message.chatbot.attente .progression li",
  municipalityButton: "button.commune",
  detailsToggle: ".bascule[data-details]",
  verifyButton: "#section-sources button.verifier",
  verifyEntry: "#section-sources .entree-source",
  verifyLoaded: "#section-sources .panneau-verifier .paragraphe",
  backstageLink: "button.lien-coulisses",
  backstagePanel: "#section-coulisses",
  backstageFold: "#replier-coulisses",
  backstageTotals: "#section-coulisses .totaux",
  detailsOpen: 'body[data-details="ouvert"]',
};

// name -> where it goes. "report" files are referenced by both versions of the
// report, "deck" files by scripts/build_presentation.js.
const TARGETS = {
  accueil: ["report"],
  choix_commune: ["report", "deck"],
  progression: ["report"],
  chronologie: ["report", "deck"],
  verifier: ["report", "deck"],
  coulisses: ["report"],
  refus: ["report", "deck"],
};

// selector: the element to capture, or null for the whole window. until: an
// element inside it where the capture stops (the rest is cut).
async function capture(page, name, selector, until) {
  for (const target of TARGETS[name]) {
    const scale = target === "deck" ? 2 : 1;
    await page.setViewport({ ...VIEWPORT, deviceScaleFactor: scale });
    await settle(page);
    const file = path.join(target === "deck" ? DECK_DIR : REPORT_DIR, `${name}.png`);
    if (selector) {
      const handle = await page.$(selector);
      if (!handle) throw new Error(`${name}: nothing matches ${selector}`);
      if (until) {
        const box = await handle.boundingBox();
        const end = await (await page.$(until)).boundingBox();
        const height = end.y + end.height + 8 - box.y;
        await page.screenshot({ path: file, clip: { x: box.x, y: box.y, width: box.width, height } });
      } else {
        await handle.screenshot({ path: file });
      }
    } else {
      await page.screenshot({ path: file });
    }
    console.log(`  ${file} (scale ${scale})`);
  }
}

// Lets transitions and smooth scrolling end before a screenshot.
async function settle(page) {
  await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => setTimeout(resolve, 600))));
}

async function ask(page, question) {
  await page.click(SELECTORS.question, { clickCount: 3 });
  await page.type(SELECTORS.question, question);
  await page.click(SELECTORS.send);
}

async function waitForAnswer(page) {
  await page.waitForSelector(SELECTORS.waitingMessage, { hidden: true, timeout: ANSWER_TIMEOUT_MS });
}

async function openDetails(page) {
  if (!(await page.$(SELECTORS.detailsOpen))) await page.click(SELECTORS.detailsToggle);
}

async function main() {
  for (const directory of [REPORT_DIR, DECK_DIR]) fs.mkdirSync(directory, { recursive: true });
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: true });
  try {
    const page = await browser.newPage();
    await page.setViewport({ ...VIEWPORT, deviceScaleFactor: 1 });
    await page.goto(BASE_URL, { waitUntil: "networkidle0" });
    await page.waitForSelector(SELECTORS.coverageRow);

    console.log("Home");
    await capture(page, "accueil", null);

    console.log("Timeline (paid)");
    await ask(page, QUESTIONS.timeline);
    await page.waitForSelector(SELECTORS.municipalityButton);
    await capture(page, "choix_commune", SELECTORS.lastBotMessage);
    const [button] = await page.$$(`xpath/.//button[contains(@class, "commune")][normalize-space() = "${QUESTIONS.timelineMunicipality}"]`);
    if (!button) throw new Error(`No button for ${QUESTIONS.timelineMunicipality}`);
    await button.click();
    // Two steps shown is a representative moment of the live progress.
    await page.waitForFunction((selector) => document.querySelectorAll(selector).length >= 2, { timeout: ANSWER_TIMEOUT_MS }, SELECTORS.progressStep);
    await capture(page, "progression", SELECTORS.waitingMessage);
    await waitForAnswer(page);
    await openDetails(page);
    await capture(page, "chronologie", null);

    console.log("Verify");
    // Folded coulisses give the sources the whole height of the drawer.
    await page.click(SELECTORS.backstageFold);
    await page.click(SELECTORS.verifyButton);
    await page.waitForSelector(SELECTORS.verifyLoaded);
    // The source entry that holds the opened passage, with its date and point.
    await page.$eval(SELECTORS.verifyEntry, (node) => node.scrollIntoView({ block: "start" }));
    await capture(page, "verifier", SELECTORS.verifyEntry);

    console.log("Backstage");
    const links = await page.$$(SELECTORS.backstageLink);
    await links[links.length - 1].click();
    await page.waitForSelector(SELECTORS.backstageTotals, { visible: true });
    await capture(page, "coulisses", SELECTORS.backstagePanel, SELECTORS.backstageTotals);

    console.log("Refusal (paid)");
    await page.keyboard.press("Escape");
    await ask(page, QUESTIONS.refusal);
    await waitForAnswer(page);
    await page.$eval(SELECTORS.lastBotMessage, (node) => node.scrollIntoView({ block: "start" }));
    await capture(page, "refus", SELECTORS.lastBotMessage);
  } finally {
    await browser.close();
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});

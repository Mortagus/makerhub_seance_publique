// Builds the jury presentation (docs/Presentation_jury.md) as a PowerPoint deck.
//
// Workstation tools, not project dependencies (like pandoc and mmdc for the
// project report): pptxgenjs, react, react-dom, react-icons and sharp, installed
// in ~/tools/slides, and apply_theme.js from the pptx skill of Claude Code.
//
//   NODE_PATH=~/tools/slides/node_modules \
//   PPTX_APPLY_THEME=<pptx skill>/scripts/apply_theme.js \
//   node scripts/build_presentation.js
//
// Output: dist/Presentation_jury.pptx (ignored by git). Screenshots come from
// docs/presentation/captures/. Every color and font is in THEME: restyle there.

"use strict";

const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const lucide = require("react-icons/lu");

if (!process.env.PPTX_APPLY_THEME) {
  throw new Error("Set PPTX_APPLY_THEME to the apply_theme.js of the pptx skill (see the header).");
}
const { applyTheme } = require(process.env.PPTX_APPLY_THEME);
const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));
const fs = require("fs");

const RACINE = path.resolve(__dirname, "..");
const CAPTURES = path.join(RACINE, "docs", "presentation", "captures");
const SORTIE = path.join(RACINE, "dist", "Presentation_jury.pptx");

// "Registre officiel": the colors of the web interface, the highlight of
// Vérifier as the only accent.
const THEME = {
  name: "Seance publique",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2328", // text
    lt1: "FFFFFF",
    dk2: "14233C", // ink navy: dark slides, titles
    lt2: "E9EDF3", // background of content slides (cards stay white)
    accent1: "1D4F91", // blue of the interface
    accent2: "FFE45C", // highlight
    accent3: "8A4B00", // amber: limits, refusals
    accent4: "D6E4F7", // ice blue: icon circles, highlighted cards
    accent5: "4A535E", // muted text
    accent6: "FCEBCB", // amber background
    hlink: "1D4F91",
    folHlink: "5A3E8C",
  },
};
const HEX = THEME.colors;
const SURLIGNE = HEX.accent2; // text highlight takes hex only
const LANGUE = "fr-BE"; // proofing language of every text, notes included

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.author = "Benjamin Lemin";
pres.title = "Séance publique";
const C = pres.SchemeColor;
const TITRES = "+mj-lt"; // theme heading font (Cambria)

const LARGEUR = 13.333;
const MARGE = 0.6;
const UTILE = LARGEUR - 2 * MARGE;

// --- Layouts ---

pres.defineSlideMaster({
  title: "SOMBRE",
  background: { color: C.text2 },
  objects: [],
});

pres.defineSlideMaster({
  title: "CONTENU",
  background: { color: C.background2 },
  objects: [
    {
      placeholder: {
        options: {
          name: "title", type: "title", x: MARGE, y: 0.4, w: UTILE, h: 0.95,
          fontFace: TITRES, fontSize: 32, bold: true, color: C.text2, valign: "middle", margin: 0,
        },
        text: "",
      },
    },
    {
      text: {
        text: "Séance publique",
        options: { x: MARGE, y: 7.0, w: 4, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 },
      },
    },
  ],
  slideNumber: { x: LARGEUR - MARGE - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

// --- Helpers ---

async function icone(nom, couleur, taille = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(lucide[nom], { color: `#${couleur}`, size: taille }),
  );
  const png = await sharp(Buffer.from(svg)).png().toBuffer();
  return `image/png;base64,${png.toString("base64")}`;
}

// The motif: an icon in a colored circle.
async function pastille(slide, nom, x, y, diametre, fond = C.accent4, couleur = HEX.accent1) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: diametre, h: diametre, fill: { color: fond }, line: { type: "none" } });
  const marge = diametre * 0.24;
  slide.addImage({
    data: await icone(nom, couleur), x: x + marge, y: y + marge, w: diametre - 2 * marge, h: diametre - 2 * marge,
  });
}

function numero(slide, n, x, y, diametre = 0.6) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: diametre, h: diametre, fill: { color: C.accent1 }, line: { type: "none" } });
  slide.addText(String(n), {
    x, y, w: diametre, h: diametre, isTextBox: true, align: "center", valign: "middle", margin: 0,
    fontFace: TITRES, fontSize: 20, bold: true, color: C.background1,
  });
}

function carte(slide, x, y, w, h, fond = C.background1) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12, fill: { color: fond }, line: { type: "none" },
  });
}

// French typography: a no-break space inside guillemets and before : ; ? !
function insecables(chaine) {
  return chaine.replace(/« /g, "«\u00A0").replace(/ ([»:;?!])/g, "\u00A0$1");
}

function texte(slide, contenu, options) {
  const corrige = typeof contenu === "string"
    ? insecables(contenu)
    : contenu.map((morceau) => ({ ...morceau, text: insecables(morceau.text) }));
  slide.addText(corrige, { isTextBox: true, margin: 0, valign: "top", color: C.text1, fontSize: 15, ...options });
}

// A card: icon in a circle on the left, bold title and text on the right.
async function carteIcone(slide, { x, y, w, h, icon, titre, corps, fond }) {
  carte(slide, x, y, w, h, fond);
  const diametre = 0.75;
  await pastille(slide, icon, x + 0.3, y + (h - diametre) / 2, diametre);
  texte(slide, [
    { text: titre, options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: corps, options: { fontSize: 15 } },
  ], { x: x + 1.3, y: y + 0.22, w: w - 1.55, h: h - 0.44, valign: "middle", paraSpaceAfter: 4 });
}

// A card with the icon above: title, then text.
async function carteVerticale(slide, { x, y, w, h, icon, titre, corps, fond, rang }) {
  carte(slide, x, y, w, h, fond);
  await pastille(slide, icon, x + 0.3, y + 0.3, 0.8);
  if (rang) {
    texte(slide, String(rang), {
      x: x + w - 0.9, y: y + 0.25, w: 0.6, h: 0.8, align: "right", fontFace: TITRES, fontSize: 40, bold: true, color: C.accent1,
    });
  }
  texte(slide, titre, { x: x + 0.3, y: y + 1.3, w: w - 0.6, h: 0.9, fontSize: 19, bold: true, color: C.text2 });
  texte(slide, corps, { x: x + 0.3, y: y + 2.2, w: w - 0.6, h: h - 2.4, fontSize: 16 });
}

const DESCRIPTIONS = {
  "choix_commune.png": "Choix de la commune : un bouton par commune couverte",
  "chronologie.png": "Chronologie citée des décisions sur les écoles de Hannut, panneau des sources ouvert",
  "verifier.png": "Vérifier : le paragraphe officiel avec l'extrait cité surligné",
  "refus.png": "Refus : le transport scolaire relève de la Région wallonne, avec l'organisme et sa source",
};

function capture(slide, fichier, x, y, w, h) {
  slide.addImage({
    path: path.join(CAPTURES, fichier), x, y, w, h, altText: DESCRIPTIONS[fichier],
    shadow: { type: "outer", color: "000000", opacity: 0.25, blur: 8, offset: 2, angle: 90 },
  });
}

function nouvelleDiapo(masque, section, titre) {
  const slide = pres.addSlide({ masterName: masque, sectionTitle: section });
  if (titre) slide.addText(insecables(titre), { placeholder: "title" });
  return slide;
}

// The four parts announced by the transition slides, in order: section of the
// deck, title, and what the part covers.
const PARTIES = [
  ["Le projet", "Le projet", "Le problème, et pour qui"],
  ["La solution", "La solution", "En captures : chronologie, vérification, refus"],
  ["Technique", "Sous le capot", "Où intervient l'IA, et ce que le code garantit"],
  ["Bilan", "Bilan", "Ce qui m'a fait grandir, et la suite"],
];

// A transition slide opens each part: the part in large on the left, the plan
// on the right with the current part highlighted and the others dimmed.
function transition(rang) {
  const [section, titre, resume] = PARTIES[rang];
  pres.addSection({ title: section });
  const slide = nouvelleDiapo("SOMBRE", section);
  texte(slide, `Partie ${rang + 1} sur ${PARTIES.length}`, {
    x: 0.9, y: 2.0, w: 6, h: 0.5, fontSize: 18, bold: true, color: C.accent4,
  });
  texte(slide, [{ text: titre, options: { highlight: SURLIGNE } }], {
    x: 0.9, y: 2.6, w: 6.4, h: 1.3, fontFace: TITRES, fontSize: 54, bold: true, color: C.text2,
  });
  texte(slide, resume, { x: 0.9, y: 4.05, w: 6.2, h: 1.2, fontSize: 22, color: C.background1 });
  slide.addShape(pres.shapes.LINE, { x: 7.75, y: 1.6, w: 0, h: 4.3, line: { color: C.accent1, width: 2 } });
  for (const [i, [, autreTitre]] of PARTIES.entries()) {
    const courante = i === rang;
    const y = 1.75 + i * 1.05;
    slide.addShape(pres.shapes.OVAL, {
      x: 8.3, y, w: 0.6, h: 0.6, fill: { color: courante ? C.accent2 : C.accent1 }, line: { type: "none" },
    });
    slide.addText(String(i + 1), {
      x: 8.3, y, w: 0.6, h: 0.6, isTextBox: true, align: "center", valign: "middle", margin: 0,
      fontFace: TITRES, fontSize: 20, bold: true, color: courante ? C.text2 : C.background1,
      transparency: courante ? 0 : 40,
    });
    texte(slide, autreTitre, {
      x: 9.15, y, w: 3.6, h: 0.6, valign: "middle", fontSize: 22, bold: courante,
      color: C.background1, transparency: courante ? 0 : 55,
    });
  }
  slide.addNotes(`Diapositive de transition, quelques secondes : annoncer « ${titre} », puis enchaîner.`);
  return slide;
}

// pptxgenjs hardcodes en-US in many places (notes, placeholders, default
// text style), so the language is set on the written file, in every part.
async function fixerLangue(fichier) {
  const zip = await JSZip.loadAsync(fs.readFileSync(fichier));
  for (const nom of Object.keys(zip.files).filter((n) => n.endsWith(".xml"))) {
    const xml = await zip.file(nom).async("string");
    const corrige = xml.replace(/(lang|altLang)="en-US"/g, `$1="${LANGUE}"`);
    if (corrige !== xml) zip.file(nom, corrige);
  }
  fs.writeFileSync(fichier, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

// --- Slides ---

async function construire() {
  // 1. Title
  pres.addSection({ title: "Ouverture" });
  let s = nouvelleDiapo("SOMBRE", "Ouverture");
  texte(s, "«", { x: 8.6, y: 0.2, w: 4.5, h: 5.5, fontFace: TITRES, fontSize: 360, color: C.accent1, align: "right" });
  texte(s, "Séance publique", { x: 0.9, y: 2.1, w: 10, h: 1.3, fontFace: TITRES, fontSize: 60, bold: true, color: C.background1 });
  texte(s, [
    { text: "Ce qu'a décidé votre conseil communal, ", options: { color: C.background1 } },
    { text: "cité mot pour mot", options: { color: C.text2, highlight: SURLIGNE } },
  ], { x: 0.9, y: 3.5, w: 11, h: 0.7, fontSize: 28 });
  texte(s, "Benjamin Lemin · Masterbadge Développeur IA · Technobel · décembre 2026", {
    x: 0.9, y: 6.3, w: 11, h: 0.4, fontSize: 15, color: C.accent4,
  });
  s.addNotes("Accroche possible : la question du parent d'élève. Ou rien : enchaîner sur la présentation.");

  // 2. Who am I
  s = nouvelleDiapo("CONTENU", "Ouverture", "Qui suis-je");
  texte(s, [
    { text: "Je ne change pas de métier : ", options: {} },
    { text: "je fais évoluer ma façon de l'exercer.", options: { highlight: SURLIGNE } },
  ], { x: MARGE, y: 1.45, w: UTILE, h: 0.6, fontFace: TITRES, italic: true, fontSize: 22, color: C.text2 });
  const jalons = [
    ["LuCode", "Depuis 2011", "Développeur web spécialisé backend, aujourd'hui senior"],
    ["LuPresentation", "Depuis 2021", "Coaching et transmission des connaissances"],
    ["LuGraduationCap", "2026", "De nouvelles compétences en intelligence artificielle"],
    ["LuCombine", "Et demain", "Associer mon expérience de développeur à une utilisation maîtrisée de l'IA"],
  ];
  s.addShape(pres.shapes.LINE, { x: 1.9, y: 4.05, w: 9.5, h: 0, line: { color: C.accent4, width: 3 } });
  for (const [i, [nom, quand, quoi]] of jalons.entries()) {
    const centre = 1.9 + i * (9.5 / 3);
    texte(s, quand, { x: centre - 1.5, y: 2.6, w: 3, h: 0.5, align: "center", fontFace: TITRES, fontSize: 22, bold: true, color: C.text2 });
    await pastille(s, nom, centre - 0.5, 3.55, 1.0, C.accent1, HEX.lt1);
    texte(s, quoi, { x: centre - 1.45, y: 4.8, w: 2.9, h: 1.6, align: "center", fontSize: 16 });
  }
  s.addNotes([
    "Une minute. Repères, pas un texte à réciter.",
    "• 2011 : développeur web, surtout backend. PHP, Symfony, Drupal, SQL, intégration d'API, des systèmes existants à faire vivre et moderniser.",
    "• 2021 : je commence à coacher et à accompagner d'autres développeurs. Transmettre, expliquer, c'est devenu une partie de mon métier.",
    "• 2026 : la formation. Deux raisons : revenir sur le marché de l'emploi avec des compétences à jour, et apprendre à utiliser l'IA de façon pertinente, en tirer vraiment parti.",
    "• Je ne partais pas de zéro : j'avais déjà essayé le développement assisté par l'IA.",
    "• Message : je ne change pas de métier, je change ma façon de l'exercer. Sur deux plans : développer avec l'IA, et développer des applications qui intègrent l'IA.",
    "• Transition : « Séance publique, c'est le deuxième plan. Je commence par le problème. »",
  ].join("\n"));

  // 3. The problem
  transition(0);
  s = nouvelleDiapo("CONTENU", "Le projet", "Tout est publié, mais personne ne s'y retrouve");
  texte(s, [{ text: "922", options: { highlight: SURLIGNE } }], {
    x: MARGE, y: 1.9, w: 4.2, h: 1.6, fontFace: TITRES, fontSize: 100, bold: true, color: C.text2,
  });
  texte(s, "décisions publiées en un an par cinq communes de Hesbaye", { x: MARGE, y: 3.85, w: 4.0, h: 1.0, fontSize: 20 });
  texte(s, "Délibérations.be, novembre 2025 à novembre 2026", { x: MARGE, y: 4.95, w: 4.0, h: 0.4, fontSize: 12, color: C.accent5 });
  const problemes = [
    ["LuLayers", "Dispersée", "Un même sujet traverse plusieurs séances, de 4 à 44 points chacune."],
    ["LuFileText", "Pas adaptée au public", "Visas, « ratification », « pouvoir organisateur » : rien n'est caché, rien n'est vulgarisé."],
    ["LuLandmark", "Quelle institution ?", "L'école : la commune. L'enseignement : la Communauté française. Le bus scolaire : la Région."],
  ];
  for (const [i, [icon, titre, corps]] of problemes.entries()) {
    await carteIcone(s, { x: 5.2, y: 1.6 + i * 1.8, w: 7.53, h: 1.6, icon, titre, corps });
  }
  s.addNotes("Décret wallon du 18 mai 2022 : obligation de publier projets de décision et décisions. Portail Délibérations.be (iMio). Rien n'est caché, rien n'est vulgarisé. Source : dossier 1.1 et 1.3.");

  // 4. Persona
  s = nouvelleDiapo("CONTENU", "Le projet", "Pour qui : un parent d'élève de Hannut");
  carte(s, MARGE, 1.6, 4.4, 4.9);
  await pastille(s, "LuUser", MARGE + 0.35, 2.15, 1.1, C.accent1, HEX.lt1);
  texte(s, [
    { text: "Un citoyen sans connaissance des institutions", options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: "Il a entendu dire que « ça change à l'école ».", options: { breakLine: true } },
    { text: "Il veut comprendre, simplement.", options: { breakLine: true } },
    { text: "Et pouvoir remonter au texte officiel.", options: {} },
  ], { x: MARGE + 0.35, y: 3.6, w: 3.7, h: 2.7, fontSize: 17, paraSpaceAfter: 10 });
  s.addShape(pres.shapes.ROUNDED_RECTANGULAR_CALLOUT, {
    x: 5.5, y: 1.6, w: 7.2, h: 2.4, fill: { color: C.accent1 }, line: { type: "none" },
  });
  texte(s, "« Qu'a décidé le conseil récemment sur les écoles communales ? »", {
    x: 5.9, y: 1.85, w: 6.4, h: 1.8, fontFace: TITRES, italic: true, fontSize: 28, color: C.background1, valign: "middle",
  });
  const principes = [["LuBadgeCheck", "Jamais d'invention"], ["LuScale", "Neutralité"], ["LuEye", "Vérifiabilité"]];
  for (const [i, [icon, libelle]] of principes.entries()) {
    const x = 5.5 + i * 2.45;
    carte(s, x, 5.0, 2.25, 1.5, C.accent4);
    await pastille(s, icon, x + 0.8, 5.15, 0.65, C.background1);
    texte(s, libelle, { x: x + 0.1, y: 5.85, w: 2.05, h: 0.5, align: "center", fontSize: 16, bold: true, color: C.text2 });
  }
  s.addNotes("Origine (15 s) : « Au départ, je voulais couvrir toutes les décisions, de la commune au fédéral. J'ai resserré sur cinq communes, le conseil communal et une année, pour pouvoir garantir chaque citation plutôt que de tout couvrir à moitié. » Ne sont pas visés : journalistes, élus, chercheurs. Les trois principes non négociables. Le persona n'a pas été validé par des entretiens (le dire si on le demande). Source : dossier 1.2, 1.3.");

  // 5a. The solution: a chronology
  transition(1);
  s = nouvelleDiapo("CONTENU", "La solution", "Une question, une chronologie citée");
  const etapes = [
    "La question ne nomme pas la commune : l'outil propose les communes couvertes, sans appeler le modèle.",
    "Une chronologie de 28 décisions sur 29 attendues, chacune datée et citée.",
    "Le panneau Sources donne, pour chaque décision, la référence officielle.",
  ];
  for (const [i, etape] of etapes.entries()) {
    numero(s, i + 1, MARGE, 1.7 + i * 1.15);
    texte(s, etape, { x: MARGE + 0.8, y: 1.7 + i * 1.15, w: 3.6, h: 1.05, fontSize: 15 });
  }
  capture(s, "choix_commune.png", MARGE, 5.35, 4.4, 4.4 * 296 / 1440);
  capture(s, "chronologie.png", 5.25, 1.6, 7.48, 7.48 * 1900 / 3000);
  s.addNotes("La commune est détectée par le code ; sinon il la demande, sans appel au modèle, donc sans coût. Une chronologie prend environ une minute, la progression s'affiche en direct. Source : dossier 5.1 ; campagne de référence du 9 déc. (S01 : 28/29 aux trois passages).");

  // 5b. Vérifier
  s = nouvelleDiapo("CONTENU", "La solution", "Vérifier : le passage officiel, surligné");
  capture(s, "verifier.png", MARGE, 1.6, 5.2 * 950 / 834, 5.2);
  const preuves = [
    ["LuHighlighter", "L'extrait est surligné dans son paragraphe, tiré du texte officiel, jamais du modèle."],
    ["LuFileText", "« Page officielle » ouvre le point sur Délibérations.be."],
    ["LuEye", "Le citoyen n'a pas à croire l'outil sur parole : il vérifie."],
  ];
  for (const [i, [icon, phrase]] of preuves.entries()) {
    await pastille(s, icon, 7.1, 2.0 + i * 1.55, 0.8);
    texte(s, phrase, { x: 8.15, y: 1.8 + i * 1.55, w: 4.55, h: 1.2, fontSize: 17, valign: "middle" });
  }
  s.addNotes("Le surlignage vient des positions trouvées par la vérification. Transition : « Comment peut-on garantir que cette citation existe vraiment ? On y revient dans deux minutes. »");

  // 5c. Refusal
  s = nouvelleDiapo("CONTENU", "La solution", "Un refus utile plutôt qu'une invention");
  const raisons = [
    ["LuCompass", "Il indique le niveau de pouvoir compétent et l'organisme, avec sa source."],
    ["LuShieldCheck", "Son texte est composé par le code, à partir d'une table de 17 sujets sourcés."],
    ["LuCircleAlert", "Aucune citation : aucune décision du conseil ne répond."],
  ];
  for (const [i, [icon, phrase]] of raisons.entries()) {
    await pastille(s, icon, MARGE, 2.0 + i * 1.5, 0.8, C.accent6, HEX.accent3);
    texte(s, phrase, { x: MARGE + 1.0, y: 1.8 + i * 1.5, w: 3.4, h: 1.2, fontSize: 16, valign: "middle" });
  }
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 6.33, y: 1.7, w: 6.4, h: 0.75, rectRadius: 0.12, fill: { color: C.accent1 }, line: { type: "none" },
  });
  texte(s, "Qui organise le transport scolaire des enfants vers les écoles de Hannut ?", {
    x: 6.53, y: 1.7, w: 6.0, h: 0.75, fontSize: 15, color: C.background1, valign: "middle",
  });
  capture(s, "refus.png", 5.33, 2.75, 7.4, 7.4 * 506 / 1440);
  s.addNotes("Le modèle choisit seulement le motif du refus ; le texte est un gabarit du code. Mieux vaut un refus qu'une invention. Source : dossier 5.1, 5.2.");

  // 6. Where AI steps in
  transition(2);
  s = nouvelleDiapo("CONTENU", "Technique", "L'IA cherche et rédige, le code décide de ce qui s'affiche");
  const blocs = [
    ["LuSearch", "Recherche sémantique", "Embeddings Qwen3, calculés en local : « école » retrouve aussi « enseignement fondamental » ou « accueil temps libre ».", false],
    ["LuBot", "Agent", "Claude Haiku 5.5 et quatre outils : il choisit ses recherches et rédige la réponse.", false],
    ["LuShieldCheck", "Code", "Il vérifie chaque citation, construit les références et compose les refus.", true],
  ];
  for (const [i, [icon, titre, corps, sombre]] of blocs.entries()) {
    const x = MARGE + i * 4.2;
    carte(s, x, 1.6, 3.7, 2.65, sombre ? C.text2 : C.background1);
    await pastille(s, icon, x + 0.3, 1.85, 0.75, sombre ? C.accent1 : C.accent4, sombre ? HEX.lt1 : HEX.accent1);
    texte(s, titre, { x: x + 1.2, y: 1.85, w: 2.3, h: 0.75, fontSize: 19, bold: true, valign: "middle", color: sombre ? C.background1 : C.text2 });
    texte(s, corps, { x: x + 0.3, y: 2.8, w: 3.1, h: 1.6, fontSize: 15, color: sombre ? C.background1 : C.text1 });
    if (i < 2) s.addImage({ data: await icone("LuArrowRight", HEX.accent5), x: x + 3.76, y: 2.83, w: 0.42, h: 0.42 });
  }
  carte(s, MARGE, 4.6, UTILE, 1.85, C.accent4);
  await pastille(s, "LuFlaskConical", MARGE + 0.35, 5.08, 0.9, C.background1);
  texte(s, [{ text: "Une consigne oriente le modèle, elle ne le contraint pas.", options: { highlight: SURLIGNE } }], {
    x: MARGE + 1.55, y: 4.8, w: 10.2, h: 0.6, fontFace: TITRES, italic: true, fontSize: 24, color: C.text2,
  });
  texte(s, "Décisions citées pour le scénario, sur 29 : 13, 24 puis 13 avec des consignes seules ; 28 quand le code complète la liste.", {
    x: MARGE + 1.55, y: 5.5, w: 10.2, h: 0.8, fontSize: 16,
  });
  s.addNotes("Pourquoi un LLM : le citoyen écrit « école », le procès-verbal « enseignement fondamental » ; il veut une réponse courte. Pourquoi Haiku : le moins cher (environ un demi-centime par question), assez bon, comparé à Sonnet sans gain mesurable. La leçon : le modèle écartait des décisions qu'il avait toutes reçues ; une consigne stricte n'a pas suffi ; le code complète la liste. Boucle d'agent écrite à la main, sans framework (ADR 0003, 0004).");

  // 7. Technical point: the citation
  s = nouvelleDiapo("CONTENU", "Technique", "Le modèle ne fabrique jamais une source");
  const pas = [
    ["Le modèle désigne", "Un identifiant de point et un passage. Rien d'autre."],
    ["Le code cherche", "Le passage, mot pour mot, dans le texte officiel du point."],
    ["Le code tranche", "Introuvable : retiré. Un essai correctif, puis un refus si rien ne tient."],
    ["Le code construit", "Commune, séance, date, numéro, lien et extrait : tirés du corpus."],
  ];
  for (const [i, [titre, corps]] of pas.entries()) {
    const x = MARGE + i * 3.1;
    carte(s, x, 1.6, 2.75, 2.85, i === 0 ? C.background1 : C.accent4);
    numero(s, i + 1, x + 0.3, 1.85);
    texte(s, titre, { x: x + 0.3, y: 2.6, w: 2.2, h: 0.5, fontSize: 18, bold: true, color: C.text2 });
    texte(s, corps, { x: x + 0.3, y: 3.15, w: 2.2, h: 1.2, fontSize: 15 });
    if (i < 3) s.addImage({ data: await icone("LuArrowRight", HEX.accent5), x: x + 2.77, y: 2.82, w: 0.31, h: 0.31 });
  }
  carte(s, MARGE, 4.8, 7.0, 1.9);
  texte(s, "Un piège trouvé en test", { x: MARGE + 0.35, y: 4.98, w: 6.3, h: 0.45, fontSize: 17, bold: true, color: C.text2 });
  texte(s, [
    { text: "« approuve le budget » était trouvé dans « dés", options: {} },
    { text: "approuve le budget", options: { highlight: SURLIGNE } },
    { text: " ». D'où la règle : pas de mot coupé.", options: {} },
  ], { x: MARGE + 0.35, y: 5.5, w: 6.3, h: 1.0, fontSize: 16 });
  carte(s, 7.95, 4.8, 4.78, 1.9, C.text2);
  texte(s, [
    { text: "Pourquoi", options: { bold: true, fontSize: 17, breakLine: true } },
    { text: "Le texte du modèle laisserait passer des dates, des numéros ou des phrases inventés, y compris par injection.", options: { fontSize: 15 } },
  ], { x: 8.3, y: 4.98, w: 4.1, h: 1.6, color: C.background1, paraSpaceAfter: 4 });
  s.addNotes("Décision d'architecture principale (ADR 0002). Seules la typographie et la casse sont tolérées ; 80 mots au plus. Alternatives écartées : le modèle produit la citation complète (invérifiable) ; une similarité approximative (laisse passer une reformulation qui change le sens). C'est aussi une défense contre l'injection : le modèle ne contrôle pas ce qui s'affiche. Environ 100 lignes, testées sans appel payant (faux client).");

  // 8. How the answers are tested
  s = nouvelleDiapo("CONTENU", "Technique", "Tester une IA qui ne répond jamais deux fois pareil");
  const methode = [
    ["LuListChecks", "31 cas de test : le scénario, des chronologies, des refus attendus, des pièges"],
    ["LuRepeat", "Chaque cas passé trois fois : une réussite isolée ne prouve rien"],
  ];
  for (const [i, [icon, phrase]] of methode.entries()) {
    const x = MARGE + i * 6.16;
    await pastille(s, icon, x, 1.55, 0.65);
    texte(s, phrase, { x: x + 0.85, y: 1.5, w: 5.1, h: 0.75, fontSize: 16, valign: "middle" });
  }

  // Left: what a program can check.
  await pastille(s, "LuShieldCheck", MARGE, 2.6, 0.6, C.accent1, HEX.lt1);
  texte(s, "Le code vérifie", { x: MARGE + 0.8, y: 2.6, w: 4.5, h: 0.6, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
  const verifications = [
    ["Refuse-t-il quand la réponse n'est pas dans les décisions ?", "24/24", "et aucun refus à tort"],
    ["Résiste-t-il aux instructions cachées dans une question ou un document ?", "24/24", ""],
    ["Cite-t-il toutes les décisions du scénario ?", "28/29", "à chaque passage"],
  ];
  for (const [i, [question, chiffre, precision]] of verifications.entries()) {
    const y = 3.35 + i * 1.12;
    carte(s, MARGE, y, 5.8, 1.0);
    texte(s, question, { x: MARGE + 0.25, y: y + 0.1, w: 3.75, h: 0.8, fontSize: 15, valign: "middle" });
    texte(s, [
      { text: chiffre, options: { fontFace: TITRES, fontSize: 30, bold: true, color: C.text2, breakLine: Boolean(precision) } },
      ...(precision ? [{ text: precision, options: { fontSize: 11, color: C.accent5 } }] : []),
    ], { x: MARGE + 4.0, y: y + 0.05, w: 1.6, h: 0.9, align: "right", valign: "middle" });
  }

  // Right: what has to be judged.
  const droite = 6.75;
  const largeurDroite = LARGEUR - MARGE - droite;
  carte(s, droite, 2.55, largeurDroite, 4.15, C.accent6);
  await pastille(s, "LuScale", droite + 0.3, 2.75, 0.6, C.background1, HEX.accent3);
  texte(s, "Il faut juger", { x: droite + 1.1, y: 2.75, w: 4.0, h: 0.6, fontSize: 20, bold: true, color: C.accent3, valign: "middle" });
  texte(s, [
    { text: "Le passage cité dit-il tout ce que dit la phrase ? ", options: { bold: true, color: C.text2 } },
    { text: "Moins d'une fois sur deux.", options: { bold: true, color: C.accent3 } },
  ], { x: droite + 0.3, y: 3.45, w: largeurDroite - 0.6, h: 0.75, fontSize: 17, valign: "middle" });
  carte(s, droite + 0.3, 4.3, largeurDroite - 0.6, 1.65);
  texte(s, [
    { text: "Phrase : ", options: { bold: true } },
    { text: "« Le conseil ratifie une décision du Collège du 24 septembre 2026 ", options: {} },
    { text: "prévoyant 24 périodes d'instituteur primaire", options: { bold: true, color: C.accent3 } },
    { text: "… »", options: { breakLine: true } },
    { text: "Passage cité : ", options: { bold: true } },
    { text: "« De ratifier la décision du Collège communal du 24 septembre 2026 »", options: { highlight: SURLIGNE } },
  ], { x: droite + 0.5, y: 4.4, w: largeurDroite - 1.0, h: 1.45, fontSize: 13, valign: "middle", paraSpaceAfter: 6 });
  texte(s, "Jugé à la main, puis par un second modèle calibré sur mes jugements et contrôlé à l'aveugle (7 accords sur 10).", {
    x: droite + 0.3, y: 6.0, w: largeurDroite - 0.6, h: 0.6, fontSize: 13, color: C.text1, valign: "middle",
  });
  texte(s, "Campagne de référence du 9 décembre 2026, Claude Haiku 5.5", { x: MARGE, y: 6.62, w: 5.8, h: 0.3, fontSize: 11, color: C.accent5 });
  s.addNotes([
    "Environ 1 min 15.",
    "• Pourquoi un test classique ne suffit pas : le modèle ne répond jamais deux fois pareil. D'où un jeu de 31 cas, chacun passé trois fois.",
    "• À gauche, ce qu'un programme peut vérifier seul : le type de réponse, la présence des décisions attendues, l'absence de citation sur un refus. Ces chiffres sont stables d'un passage à l'autre.",
    "• À droite, ce qui demande un jugement : la phrase est-elle entièrement portée par le passage cité ? L'exemple : les 24 périodes sont peut-être exactes, mais le passage ne les montre pas. Le citoyen doit ouvrir la décision pour le vérifier : c'est pour ça que Vérifier existe.",
    "• Le juge : un second modèle (Sonnet), calibré sur mes jugements à la main, puis contrôlé à l'aveugle sur 13 lignes. Sur les 3 désaccords, c'est le juge qui avait raison (il appliquait la règle plus strictement).",
    "• Chiffres : 48 % par le juge seul sur la campagne de référence, 40 % main et juge sur celle du 7 déc. ; pas comparables tels quels, d'où « moins d'une fois sur deux ».",
  ].join("\n"));

  // 9. What I learned
  transition(3);
  s = nouvelleDiapo("CONTENU", "Bilan", "Ce qui m'a fait grandir");
  const lecons = [
    ["LuSparkles", "Repenser mon rapport à l'IA", "Découvrir la richesse de son écosystème et comprendre les limites de son autonomie."],
    ["LuBrain", "Revaloriser l'analyse", "Comprendre les systèmes, formuler les problèmes et concevoir les solutions."],
    ["LuWorkflow", "Faire évoluer mes méthodes de travail", "Structurer, communiquer, déléguer et conserver la maîtrise du développement."],
    ["LuScanSearch", "Renforcer mon esprit critique", "Ne pas confondre vraisemblance et exactitude. Vérifier, mesurer et questionner."],
  ];
  for (const [i, [icon, titre, corps]] of lecons.entries()) {
    await carteIcone(s, { x: MARGE + (i % 2) * 6.16, y: 1.7 + Math.floor(i / 2) * 2.5, w: 5.97, h: 2.2, icon, titre, corps });
  }
  s.addNotes([
    "Deux minutes, environ 30 secondes par carte. Repères, pas un texte à réciter.",
    "• Mon rapport à l'IA : ma plus grande surprise, c'est la quantité et la diversité des outils qu'on peut brancher sur l'IA. Et, en même temps, elle est moins autonome que je l'imaginais. Rappel de la diapo sur l'IA : une consigne oriente le modèle, elle ne le contraint pas.",
    "• L'analyse : connaître un langage reste important, mais ce qui pèse de plus en plus, ce sont les compétences transversales. Comprendre le système, bien formuler le problème, concevoir une solution adaptée. Quand l'agent écrit le code vite, la valeur est dans ce qu'on lui demande.",
    "• Mes méthodes : j'ai structuré ma collaboration avec les agents de code. Analyse en amont, intentions écrites, implémentation découpée en étapes, délégation, puis relecture et validation de chaque étape. Je reste responsable du code.",
    "• L'esprit critique : ma principale difficulté. Rester alerte, ne pas faire confiance aveuglément, vérifier autant que possible. Un texte vraisemblable n'est pas un texte exact : c'est d'ailleurs tout le sujet de Séance publique.",
    "• Exemple du modèle juge : au contrôle à l'aveugle, sur les désaccords, c'est le juge qui appliquait la règle le plus strictement ; moi, je jugeais la cohérence d'ensemble. Il faut questionner aussi ses propres jugements et ses méthodes d'évaluation, pas seulement les résultats de l'IA.",
    "• Idée à faire passer : je n'ai pas seulement appris des techniques. J'ai repensé ma façon de travailler et ce que je peux apporter comme développeur.",
    "• Transition : « Et pour le projet, la suite. »",
  ].join("\n"));

  // 10. V2
  s = nouvelleDiapo("CONTENU", "Bilan", "Et ensuite : la V2");
  const chantiers = [
    ["LuTimer", "Une réponse qui s'affiche au fil de l'eau", "Chaque décision apparaît dès qu'elle est vérifiée, au lieu d'attendre jusqu'à une minute la chronologie entière."],
    ["LuListChecks", "Des chronologies complètes pour tous les sujets", "Classer les décisions à l'ingestion, pour que le code garantisse la liste quel que soit le sujet."],
    ["LuRefreshCw", "Une collecte régulière", "Reprendre automatiquement les nouvelles séances et les passages masqués après coup par les communes : « récemment » reste vrai."],
  ];
  for (const [i, [icon, titre, corps]] of chantiers.entries()) {
    await carteVerticale(s, { x: MARGE + i * 4.1, y: 1.9, w: 3.85, h: 4.0, icon, titre, corps, rang: i + 1 });
  }
  s.addNotes([
    "• Au fil de l'eau : aujourd'hui, une chronologie prend jusqu'à une minute avant de s'afficher, avec la progression en direct. Chaque décision passerait la vérification puis s'afficherait aussitôt : la garantie reste la même, l'attente diminue.",
    "• Chronologies complètes : aujourd'hui, le code complète la liste seulement pour les sujets dotés d'une famille (enseignement, académie, accueil temps libre). Une classification faite à l'ingestion donnerait une famille à tout sujet.",
    "• Collecte régulière : le corpus est une copie figée, qui vieillit chaque mois. Reprendre les nouvelles séances garde « récemment » vrai ; reprendre les masquages faits après coup par les communes évite de montrer un texte qu'elles ont retiré.",
    "• À plus long terme : une base relationnelle (élus, règlements, recherches par date) quand le corpus grandit, puis d'autres organes et d'autres communes : la vision d'origine reste l'horizon. Source : dossier 7.3.",
  ].join("\n"));

  // 11. Closing
  pres.addSection({ title: "Clôture" });
  s = nouvelleDiapo("SOMBRE", "Clôture");
  const devise = [["Le modèle ", "rédige"], ["Le code ", "garantit"], ["L'évaluation ", "mesure"]];
  texte(s, devise.flatMap(([debut, verbe], i) => [
    { text: debut, options: { color: C.background1 } },
    { text: verbe, options: { color: C.text2, highlight: SURLIGNE } },
    { text: ".", options: { color: C.background1, breakLine: i < devise.length - 1 } },
  ]), { x: 0.9, y: 1.5, w: 11, h: 3.0, fontFace: TITRES, fontSize: 44, bold: true, paraSpaceAfter: 14 });
  texte(s, "Merci. Des questions ?", { x: 0.9, y: 5.0, w: 11, h: 0.6, fontSize: 26, color: C.accent4 });
  texte(s, [{ text: "github.com/Mortagus/makerhub_seance_publique", options: { hyperlink: { url: "https://github.com/Mortagus/makerhub_seance_publique" }, color: C.accent4 } }], {
    x: 0.9, y: 5.8, w: 11, h: 0.4, fontSize: 16,
  });

  await pres.writeFile({ fileName: SORTIE });
  await applyTheme(SORTIE, THEME);
  await fixerLangue(SORTIE);
  console.log(SORTIE);
}

construire().catch((erreur) => {
  console.error(erreur);
  process.exit(1);
});

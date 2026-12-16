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
const PRESENTATION = path.join(RACINE, "docs", "presentation");
const SORTIE = path.join(RACINE, "dist", "Presentation_jury.pptx");

// "Civic Stone" (since 14 Dec. 2026): the colours of the web interface, petrol
// teal and walnut, outside the palette of Belgian political parties; the
// copper highlight of Vérifier is the only accent.
const THEME = {
  name: "Seance publique",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "181D1B", // text
    lt1: "FFFFFF",
    dk2: "003B43", // petrol teal: dark slides, titles
    lt2: "F0F5F2", // mist background of content slides (cards stay white)
    accent1: "1A535C", // teal of the interface
    accent2: "FDC39A", // copper highlight
    accent3: "805533", // walnut: limits, refusals
    accent4: "E3EEF0", // pale teal: icon circles, highlighted cards
    accent5: "40484A", // muted text
    accent6: "FBF1E9", // pale copper background
    hlink: "003B43",
    folHlink: "6A431F",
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

// Cards get a thin border and the same shadow as the screenshots, so they
// stand out from the pale background of content slides.
const BORDURE_CARTE = "C5D3D6";

function carte(slide, x, y, w, h, fond = C.background1) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.12, fill: { color: fond }, line: { color: BORDURE_CARTE, width: 0.75 },
    // A new object on each call: pptxgenjs converts option objects in place.
    shadow: { type: "outer", color: "000000", opacity: 0.25, blur: 8, offset: 2, angle: 90 },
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
async function carteIcone(slide, { x, y, w, h, icon, titre, corps, fond, taille = 15 }) {
  carte(slide, x, y, w, h, fond);
  const diametre = 0.75;
  await pastille(slide, icon, x + 0.3, y + (h - diametre) / 2, diametre);
  texte(slide, [
    { text: titre, options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } },
    { text: corps, options: { fontSize: taille } },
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

// taille: { w } or { h } in inches; the other side follows the ratio of the
// PNG itself (read from its header), so a retaken screenshot is never stretched.
// taille.zone: a width in inches from x, the image is centred in it.
function capture(slide, fichier, x, y, taille) {
  const fichierComplet = path.join(CAPTURES, fichier);
  const entete = fs.readFileSync(fichierComplet).subarray(16, 24);
  const ratio = entete.readUInt32BE(4) / entete.readUInt32BE(0); // height / width
  const w = taille.w ?? taille.h / ratio;
  const h = taille.h ?? taille.w * ratio;
  if (taille.zone) x += (taille.zone - w) / 2;
  slide.addImage({
    path: fichierComplet, x, y, w, h, altText: DESCRIPTIONS[fichier],
    shadow: { type: "outer", color: "000000", opacity: 0.25, blur: 8, offset: 2, angle: 90 },
  });
}

// The demo video and its cover: the chronology screenshot on the petrol
// background, with a play button, shown until the video starts.
const VIDEO_DEMO = path.join(PRESENTATION, "Démo Séance Publique.mp4");

async function couvertureVideo() {
  const largeur = 1920;
  const hauteur = 1080;
  const page = await sharp(path.join(CAPTURES, "chronologie.png"))
    .resize(largeur - 160, hauteur - 160, { fit: "inside" }).toBuffer();
  const bouton = Buffer.from(
    `<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240"><circle cx="120" cy="120" r="120" fill="#${HEX.accent2}"/>`
    + `<path d="M95 70 L175 120 L95 170 Z" fill="#${HEX.dk2}"/></svg>`,
  );
  const png = await sharp({ create: { width: largeur, height: hauteur, channels: 3, background: `#${HEX.dk2}` } })
    .composite([{ input: page, gravity: "center" }, { input: bouton, gravity: "center" }])
    .png().toBuffer();
  return `data:image/png;base64,${png.toString("base64")}`;
}

// Every slide states that the work was done with AI: the decisions are the
// author's, a large part of the production is Claude Code's. The pictogram is
// UQAC's level 3, "Assistance partagée" (free to use, unmodified; source on the
// closing slide). Black on transparent: on dark slides it sits on a white pill.
const MENTION_IA = "Réalisé avec l'IA (Claude Code) · décisions et relecture : Benjamin Lemin";
const PICTO_IA = { fichier: "picto_iag_assistance_partagee.png", largeurPx: 272, hauteurPx: 152 };
const SOURCE_PICTO_IA = "https://www.uqac.ca/ressourcespedago/iag/";

function mentionIA(slide, sombre) {
  const hauteur = 0.32;
  const largeurPicto = hauteur * PICTO_IA.largeurPx / PICTO_IA.hauteurPx;
  const largeur = 6.6;
  const x = (LARGEUR - largeur) / 2;
  const y = 6.99;
  if (sombre) {
    slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: x - 0.04, y: y - 0.02, w: largeurPicto + 0.08, h: hauteur + 0.04, rectRadius: 0.18, fill: { color: C.background1 }, line: { type: "none" },
    });
  }
  slide.addImage({
    path: path.join(PRESENTATION, PICTO_IA.fichier), x, y, w: largeurPicto, h: hauteur,
    altText: "Pictogramme UQAC : assistance partagée avec l'IA générative", hyperlink: { url: SOURCE_PICTO_IA },
  });
  texte(slide, MENTION_IA, {
    x: x + largeurPicto + 0.15, y, w: largeur - largeurPicto - 0.15, h: hauteur, fontSize: 10, color: sombre ? C.accent4 : C.accent5, valign: "middle",
  });
}

function nouvelleDiapo(masque, section, titre) {
  const slide = pres.addSlide({ masterName: masque, sectionTitle: section });
  if (titre) slide.addText(insecables(titre), { placeholder: "title" });
  mentionIA(slide, masque === "SOMBRE");
  return slide;
}

// The four parts announced by the transition slides, in order: section of the
// deck, title, and what the part covers.
const PARTIES = [
  ["Problématique", "Problématique", "Des décisions publiques, à rendre lisibles"],
  ["La solution", "La solution", "En démo : chronologie, vérification, orientation"],
  ["Technique", "Sous le capot", "Où intervient l'IA, et ce que le code garantit"],
  ["Bilan", "Bilan", "La suite, et ce qui m'a fait grandir"],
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
    x: 0.9, y: 2.6, w: 6.7, h: 1.3, fontFace: TITRES, fontSize: titre.length > 16 ? 36 : 54, bold: true, color: C.text2, valign: "middle",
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
  slide.addNotes(`Annoncer « ${titre} » → enchaîner.`);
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
  s.addNotes([
    "Titre → enchaîner sur qui suis-je",
  ].join("\n"));

  // 2. Who am I
  s = nouvelleDiapo("CONTENU", "Ouverture", "Qui suis-je");
  texte(s, [
    { text: "Je ne change pas de métier : ", options: {} },
    { text: "je fais évoluer ma façon de l'exercer.", options: { highlight: SURLIGNE } },
  ], { x: MARGE, y: 1.45, w: UTILE, h: 0.6, fontFace: TITRES, italic: true, fontSize: 22, color: C.text2 });
  const jalons = [
    ["LuCode", "Depuis 2011", "Développeur web backend, 15 ans d'expérience"],
    ["LuPresentation", "Depuis 2021", "Coach en programmation"],
    ["LuGraduationCap", "2026", "L'IA, en formation"],
    ["LuCombine", "Et demain", "Mon expérience et l'IA, ensemble"],
  ];
  s.addShape(pres.shapes.LINE, { x: 1.9, y: 4.05, w: 9.5, h: 0, line: { color: C.accent4, width: 3 } });
  for (const [i, [nom, quand, quoi]] of jalons.entries()) {
    const centre = 1.9 + i * (9.5 / 3);
    texte(s, quand, { x: centre - 1.5, y: 2.6, w: 3, h: 0.5, align: "center", fontFace: TITRES, fontSize: 22, bold: true, color: C.text2 });
    await pastille(s, nom, centre - 0.5, 3.55, 1.0, C.accent1, HEX.lt1);
    texte(s, quoi, { x: centre - 1.45, y: 4.8, w: 2.9, h: 1.2, align: "center", fontSize: 17 });
  }
  s.addNotes([
    "Benjamin Lemin, 37 ans, Développeur Spécialisé Backend",
    "2011 → 15 années d'expérience dans le développement web",
    "2021 → coach en programmation : transmettre",
    "2026 → formation : compétences à jour, tirer parti de l'IA",
    "Développer avec l'IA · développer des applis qui l'intègrent → ici, le second",
    "→ annoncer la problématique",
  ].join("\n"));

  // 3. The problem: the scene, then the figures
  transition(0);
  // 4. The scene: a parent in Hannut, as a three-panel comic strip
  s = nouvelleDiapo("CONTENU", "Problématique", "Un parent d'élève, à Hannut");
  // The strip (2172 x 724 px) spans the usable width; bubble texts are placed
  // in image pixels, converted to inches, so they follow the drawing.
  const strip = { x: MARGE, y: 1.45, w: UTILE, largeurPx: 2172, hauteurPx: 724 };
  const echelle = strip.w / strip.largeurPx;
  s.addImage({
    path: path.join(PRESENTATION, "persona_illustration.png"),
    x: strip.x, y: strip.y, w: strip.w, h: strip.hauteurPx * echelle,
    altText: "Bande dessinée en trois cases : une rumeur à la sortie de l'école, un parent perdu dans les documents, puis le portail Délibérations.be sur son téléphone, une longue liste de documents",
  });
  // AI-generated image: stated on the image itself, bottom right of the last
  // panel (its thought bubble takes the top).
  const badge = { w: 2.3, h: 0.4 };
  badge.x = strip.x + strip.w - badge.w - 0.15;
  badge.y = strip.y + strip.hauteurPx * echelle - badge.h - 0.2;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: badge.x, y: badge.y, w: badge.w, h: badge.h, rectRadius: 0.2, fill: { color: C.text2 }, line: { type: "none" },
  });
  s.addImage({ data: await icone("LuSparkles", HEX.accent2), x: badge.x + 0.14, y: badge.y + 0.09, w: 0.22, h: 0.22 });
  texte(s, "Image générée par IA", {
    x: badge.x + 0.45, y: badge.y, w: badge.w - 0.55, h: badge.h, fontSize: 12, bold: true, color: C.background1, valign: "middle",
  });
  // Strip of 16 Dec. 2026: the third panel shows Délibérations.be, a first
  // answer whose limits the next slide states.
  const bulles = [
    ["Il paraît que ça change à l'école !", 361, 50, 290, 140, 16],
    ["Qui décide ?", 785, 45, 200, 105, 16],
    ["Où chercher ?", 1110, 55, 205, 100, 16],
    ["Délibérations.be\net maintenant ?", 1490, 45, 272, 135, 13],
  ];
  for (const [contenu, gauche, haut, largeur, hauteur, taille] of bulles) {
    texte(s, contenu, {
      x: strip.x + gauche * echelle, y: strip.y + haut * echelle, w: largeur * echelle, h: hauteur * echelle,
      align: "center", valign: "middle", fontSize: taille, bold: true, color: C.text2,
    });
  }
  texte(s, [{ text: "« Qu'a décidé le conseil communal récemment sur les écoles de la commune ? »", options: { highlight: SURLIGNE } }], {
    x: MARGE, y: 5.8, w: UTILE, h: 0.7, align: "center", valign: "middle", fontFace: TITRES, italic: true, fontSize: 24, color: C.text2,
  });
  s.addNotes([
    "Présentation du Persona : Nicole va chercher ses enfants à l'école",
    "Case 1 → la rumeur au près des autres parents 'il paraît que ça va changer à l'école'",
    "Case 2 → recherche sur internet",
    "Case 3 → information existe",
    "→ « Est-ce que Nicole trouvera facilement la réponse à sa question ? »",
  ].join("\n"));

  s = nouvelleDiapo("CONTENU", "Problématique", "Tout est publié : reste à le rendre lisible");
  // Left: the official source that already exists; right: what it leaves to
  // the citizen, stated as facts (feedback of the second rehearsal).
  texte(s, "Délibérations.be", {
    x: MARGE, y: 1.55, w: 4.2, h: 0.9, fontSize: 20, color: C.text2, bold: true,
  });
  texte(s, [{ text: "2022", options: { highlight: SURLIGNE } }], {
    x: MARGE, y: 2.55, w: 4.2, h: 1.6, fontFace: TITRES, fontSize: 100, bold: true, color: C.text2,
  });
  texte(s, [
    { text: "les décisions du conseil en ligne", options: { breakLine: true } },
    { text: "une source officielle", options: {} },
  ], { x: MARGE, y: 4.4, w: 4.2, h: 0.9, fontSize: 20 });
  const problemes = [
    ["LuLayers", "Des dizaines de points par séance", "Jusqu'à 44 · un sujet sur plusieurs séances"],
    ["LuFileText", "Un langage administratif", "« Ratification », « pouvoir organisateur »…"],
    ["LuLandmark", "Selon le sujet, une autre institution", "Commune, Communauté, Région : chacune sa source"],
  ];
  for (const [i, [icon, titre, corps]] of problemes.entries()) {
    await carteIcone(s, { x: 5.2, y: 1.6 + i * 1.7, w: 7.53, h: 1.5, icon, titre, corps, taille: 17 });
  }
  s.addNotes([
    "Fin de la BD : Nicole trouve Délibérations.be → un début de réponse",
    "Décret wallon 18 mai 2022 → Délibérations.be (iMio) → toutes les décisions en ligne, texte officiel",
    "Décrire, pas juger : un fait, un chiffre",
    "Une séance : 4 à 44 points · un sujet revient sur plusieurs séances",
    "Textes écrits pour l'administration : visas, ratification",
    "Qui décide ? école : commune · enseignement : Communauté · bus : Région → une autre source",
    "→ « Séance publique fait cette étape : rendre ces textes lisibles »",
    "Si question : 922 décisions en un an dans les 5 communes du projet · conseil communal · 1 année",
    "Si question : départ = tout le pays → resserré pour garantir chaque citation",
    "Si question : dossier 1.1 à 1.3",
  ].join("\n"));

  // 5. The solution: demo video (recorded by Benj, 16 Dec. 2026, 2 min 23,
  // silent: commented live). Not versioned: it stays on the laptop.
  transition(1);
  // LibreOffice starts a video as soon as its slide shows. So the first slide
  // shows only the cover, at the same place: the click to the next slide is the
  // click that starts the video.
  const video = { h: 5.1 };
  video.w = video.h * 16 / 9;
  video.x = (LARGEUR - video.w) / 2;
  video.y = 1.55;
  const couverture = await couvertureVideo();
  s = nouvelleDiapo("CONTENU", "La solution", "La solution, en démo");
  s.addImage({
    data: couverture, x: video.x, y: video.y, w: video.w, h: video.h,
    altText: "Image d'attente de la vidéo de démo : la page de la chronologie et un bouton de lecture",
  });
  s.addNotes([
    "Annoncer : le parcours de Nicole, en vrai · 3 moments : chronologie, réponse courte, refus",
    "Je commente pendant la lecture, la vidéo est muette",
    "Clic → la vidéo démarre (diapo suivante)",
  ].join("\n"));

  s = nouvelleDiapo("CONTENU", "La solution", "La solution, en démo");
  s.addMedia({
    type: "video", path: VIDEO_DEMO, x: video.x, y: video.y, w: video.w, h: video.h,
    cover: couverture, objectName: "Vidéo de démo",
  });
  s.addNotes([
    "Commenter pendant la lecture · 2 min 23",
    "Chronologie : langage courant · choix de Hannut · attente accélérée · Sources · Vérifier",
    "Réponse courte : budget 2026 · Refus : bus scolaire → Région",
    "PowerPoint : si la vidéo ne part pas, cliquer dessus",
    "Secours : diapos 9 à 11 masquées · taper 9 puis Entrée",
  ].join("\n"));

  // 5a. The solution: a chronology
  s = nouvelleDiapo("CONTENU", "La solution", "Une question, une chronologie citée");
  s.hidden = true; // backup of the demo video
  // The page alone, as large as the slide allows: the choice of the commune
  // and the key words are left to the demo and the speech.
  capture(s, "chronologie.png", MARGE, 1.55, { h: 5.25, zone: UTILE });
  s.addNotes([
    "Langage courant · commune au choix · décisions datées · chacune citée",
    "Commune non nommée → l'outil propose les couvertes, sans modèle, sans coût",
    "Chronologie ~1 min · progression en direct",
    "Scénario : 28 décisions citées sur 29, à chaque passage",
    "Si question : dossier 5.1 · campagne du 9 déc.",
  ].join("\n"));

  // 5b. Vérifier
  s = nouvelleDiapo("CONTENU", "La solution", "Vérifier : le passage officiel, surligné");
  s.hidden = true; // backup of the demo video
  capture(s, "verifier.png", MARGE, 1.6, { h: 5.2, zone: 7.1 - 0.3 - MARGE });
  const preuves = [
    ["LuHighlighter", "Le texte officiel, surligné"],
    ["LuFileText", "Un clic vers Délibérations.be"],
    ["LuEye", "Pas besoin de croire l'outil"],
  ];
  for (const [i, [icon, phrase]] of preuves.entries()) {
    await pastille(s, icon, 7.1, 2.0 + i * 1.55, 0.8);
    texte(s, phrase, { x: 8.15, y: 1.8 + i * 1.55, w: 4.55, h: 1.2, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
  }
  s.addNotes([
    "Surlignage → positions trouvées par la vérification",
    "Extrait → texte officiel, jamais le modèle",
    "« Page officielle » → le point sur Délibérations.be",
    "→ « Comment garantir que cette citation existe vraiment ? On y revient dans deux minutes. »",
  ].join("\n"));

  // 5c. Orientation when the answer is elsewhere
  s = nouvelleDiapo("CONTENU", "La solution", "Pas du ressort de la commune ? L'outil oriente");
  s.hidden = true; // backup of the demo video
  const raisons = [
    ["LuCompass", "Le bon niveau de pouvoir"],
    ["LuLandmark", "L'organisme et sa source"],
    ["LuShieldCheck", "Rien d'inventé"],
  ];
  for (const [i, [icon, phrase]] of raisons.entries()) {
    await pastille(s, icon, MARGE, 2.0 + i * 1.5, 0.8, C.accent6, HEX.accent3);
    texte(s, phrase, { x: MARGE + 1.0, y: 1.8 + i * 1.5, w: 3.6, h: 1.2, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
  }
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x: 6.33, y: 1.7, w: 6.4, h: 0.75, rectRadius: 0.12, fill: { color: C.accent1 }, line: { type: "none" },
  });
  texte(s, "Pourquoi le bus scolaire de mon enfant ne passe plus à Hannut ?", {
    x: 6.53, y: 1.7, w: 6.0, h: 0.75, fontSize: 15, color: C.background1, valign: "middle",
  });
  capture(s, "refus.png", 5.33, 2.75, { w: 7.4 });
  s.addNotes([
    "Transport scolaire → Région wallonne",
    "L'outil nomme l'organisme + sa page officielle",
    "Texte composé par le code : table de 17 sujets sourcés",
    "Le modèle choisit seulement le motif",
    "Aucune citation : aucune décision du conseil ne répond",
    "Si question : dossier 5.1, 5.2",
  ].join("\n"));

  // 6. The path of a question: what the model does, what the code does.
  // Same actors as the sequence diagram of the report (4.4); the end is kept
  // short because the next slide zooms on the verification.
  transition(2);
  s = nouvelleDiapo("CONTENU", "Technique", "Le parcours d'une question");
  const etapes = [
    ["Question", "Nettoyée · commune · plafond de dépense", false],
    ["Choix d'outil", "Outil et mots-clés", true],
    ["Recherche", "Par le sens, dans la commune", false],
    ["Rédaction", "Réponse + un passage par source", true],
    ["Vérification", "Format, mot pour mot, citation → diapo suivante", false],
    ["Réponse", "Citée, avec les coulisses", false],
  ];
  const largeurEtape = (UTILE - 0.3 * (etapes.length - 1)) / etapes.length;
  const pasEtape = largeurEtape + 0.3;
  const hautEtape = 1.6;
  const basEtape = 4.15;
  for (const [i, [titre, corps, modele]] of etapes.entries()) {
    const x = MARGE + i * pasEtape;
    carte(s, x, hautEtape, largeurEtape, basEtape - hautEtape, modele ? C.background1 : C.accent4);
    numero(s, i + 1, x + 0.15, 1.85);
    texte(s, titre, { x: x + 0.1, y: 2.65, w: largeurEtape - 0.2, h: 0.5, fontSize: 16, bold: true, color: C.text2 });
    texte(s, corps, { x: x + 0.1, y: 3.15, w: largeurEtape - 0.2, h: 0.95, fontSize: 14 });
    if (i < etapes.length - 1) {
      s.addImage({ data: await icone("LuArrowRight", HEX.accent5), x: x + largeurEtape + 0.02, y: 2.9, w: 0.27, h: 0.27 });
    }
  }
  // The agent loop: the search results go back to the model (steps 3 → 2).
  const milieu = (i) => MARGE + i * pasEtape + largeurEtape / 2;
  const boucle = { color: C.accent1, width: 2 };
  const yBoucle = basEtape + 0.3;
  s.addShape(pres.shapes.LINE, { x: milieu(2), y: basEtape, w: 0, h: yBoucle - basEtape, line: boucle });
  s.addShape(pres.shapes.LINE, { x: milieu(1), y: yBoucle, w: milieu(2) - milieu(1), h: 0, line: boucle });
  s.addShape(pres.shapes.LINE, {
    x: milieu(1), y: basEtape, w: 0, h: yBoucle - basEtape, line: { ...boucle, beginArrowType: "triangle" },
  });
  texte(s, "4 tours max", {
    x: milieu(1), y: yBoucle + 0.03, w: milieu(2) - milieu(1), h: 0.35, align: "center", fontSize: 13, bold: true, color: C.accent1,
  });
  carte(s, MARGE, 5.0, UTILE, 1.6);
  const legende = [[C.background1, "Le modèle"], [C.accent4, "Le code"]];
  for (const [i, [fond, libelle]] of legende.entries()) {
    const y = 5.25 + i * 0.6;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: MARGE + 0.35, y, w: 0.45, h: 0.4, rectRadius: 0.06, fill: { color: fond }, line: { color: C.accent5, width: 0.75 },
    });
    texte(s, libelle, { x: MARGE + 0.95, y, w: 2.0, h: 0.4, fontSize: 16, bold: true, color: C.text2, valign: "middle" });
  }
  texte(s, [{ text: "Le modèle choisit et rédige, le code cherche, vérifie et décide.", options: { highlight: SURLIGNE } }], {
    x: MARGE + 3.2, y: 5.12, w: 8.6, h: 1.35, fontFace: TITRES, italic: true, fontSize: 24, color: C.text2, valign: "middle",
  });
  s.addNotes([
    "Une question, six étapes : blanc = le modèle, teinté = le code",
    "Question → FastAPI · nettoyée, 500 car. max · commune : choix du citoyen ou détection, jamais le modèle · plafond de dépense",
    "Choix d'outil → Claude Haiku 5.5 · 4 outils · ex. timeline(\"écoles communales\")",
    "Recherche → le code l'exécute : par le sens (Qwen3 + ChromaDB), filtrée sur la commune · résultats = données, pas consignes",
    "Boucle → retour au modèle, 4 tours max",
    "Rédaction → réponse en JSON : affirmations + (point, passage) · le plus long : chronologie ~1 min, presque tout en génération (ChromaDB 0,3 s)",
    "Vérification → Pydantic (format) · mot pour mot · citation depuis le corpus · zoom sur la diapo suivante",
    "Réponse → citée + coulisses (étapes, tokens, coût, durée) · chronologie complétée par le code",
    "Leçon : une consigne oriente, ne contraint pas · 13, 24, 13 sur 29 → 28 avec le code",
    "Si question : Haiku ~½ centime, Sonnet sans gain mesuré · boucle d'agent à la main, sans framework",
    "Si question : uv · Docker, 399 tests dans l'image · ADR 0001, 0003, 0004 · carte du code · dossier 4.4",
    "→ zoom sur l'étape 5",
  ].join("\n"));

  // 7. Technical point: the citation
  s = nouvelleDiapo("CONTENU", "Technique", "Le modèle ne fabrique jamais une source");
  const pas = [
    ["Le modèle désigne", "Un point, un passage"],
    ["Le code cherche", "Mot pour mot"],
    ["Le code tranche", "Introuvable → retiré"],
    ["Le code construit", "La référence officielle"],
  ];
  for (const [i, [titre, corps]] of pas.entries()) {
    const x = MARGE + i * 3.1;
    carte(s, x, 1.6, 2.75, 2.85, i === 0 ? C.background1 : C.accent4);
    numero(s, i + 1, x + 0.3, 1.85);
    texte(s, titre, { x: x + 0.3, y: 2.6, w: 2.2, h: 0.5, fontSize: 18, bold: true, color: C.text2 });
    texte(s, corps, { x: x + 0.3, y: 3.15, w: 2.2, h: 1.2, fontSize: 17 });
    if (i < 3) s.addImage({ data: await icone("LuArrowRight", HEX.accent5), x: x + 2.77, y: 2.82, w: 0.31, h: 0.31 });
  }
  carte(s, MARGE, 4.8, 7.0, 1.9);
  texte(s, "Un piège trouvé en test", { x: MARGE + 0.35, y: 4.98, w: 6.3, h: 0.45, fontSize: 17, bold: true, color: C.text2 });
  texte(s, [
    { text: "« dés", options: {} },
    { text: "approuve le budget", options: { highlight: SURLIGNE } },
    { text: " » → règle du mot entier", options: {} },
  ], { x: MARGE + 0.35, y: 5.5, w: 6.3, h: 1.0, fontSize: 18 });
  carte(s, 7.95, 4.8, 4.78, 1.9, C.text2);
  texte(s, [
    { text: "Pourquoi", options: { bold: true, fontSize: 17, breakLine: true } },
    { text: "Rien d'inventé, même par injection", options: { fontSize: 18 } },
  ], { x: 8.3, y: 4.98, w: 4.1, h: 1.6, color: C.background1, paraSpaceAfter: 4 });
  s.addNotes([
    "Modèle désigne → id du point + passage",
    "Code cherche → mot pour mot, texte officiel",
    "Introuvable → retiré · 1 essai · refus",
    "Code construit → commune, séance, date, numéro, lien, extrait",
    "Pourquoi → dates, numéros, phrases inventés · injection",
    "Piège : « approuve » dans « désapprouve » → mot entier",
    "Si question : ADR 0002 · casse et typographie seules tolérées · 80 mots max",
    "Si question : écartés → citation complète par le modèle, similarité approximative",
    "Si question : ~100 lignes · testé sans appel payant (faux client)",
  ].join("\n"));

  // 7b. Building with AI, as an engineer: the method behind the technical point
  s = nouvelleDiapo("CONTENU", "Technique", "Avec l'IA, rester ingénieur logiciel");
  carte(s, MARGE, 1.6, 4.3, 4.9, C.accent4);
  await pastille(s, "LuWandSparkles", MARGE + 0.35, 1.9, 0.8, C.background1, HEX.accent5);
  texte(s, "Générer du code", { x: MARGE + 1.35, y: 1.9, w: 2.8, h: 0.8, fontSize: 20, bold: true, color: C.accent5, valign: "middle" });
  texte(s, [
    { text: "Décrire, générer, accepter.", options: { breakLine: true } },
    { text: "Le code arrive vite.", options: { breakLine: true } },
    { text: "Il a l'air de marcher.", options: {} },
  ], { x: MARGE + 0.35, y: 3.0, w: 3.6, h: 3.2, fontSize: 18, color: C.accent5, paraSpaceAfter: 14 });
  const preuvesIngenieur = [
    ["LuClipboardList", "Cadrer d'abord", "périmètre, persona, 4 décisions écrites"],
    ["LuGitCommitHorizontal", "Avancer par étapes", "17 étapes relues"],
    ["LuTestTube", "Tester", "399 tests automatiques"],
    ["LuListChecks", "Mesurer", "31 cas × 3, juge vérifié"],
    ["LuShieldCheck", "Sécuriser", "injections testées, revue OWASP"],
  ];
  for (const [i, [icon, titre, corps]] of preuvesIngenieur.entries()) {
    const y = 1.6 + i * 1.0;
    carte(s, 5.2, y, 7.53, 0.88);
    await pastille(s, icon, 5.4, y + 0.12, 0.64);
    texte(s, [
      { text: `${titre} : `, options: { bold: true, color: C.text2 } },
      { text: corps, options: {} },
    ], { x: 6.25, y, w: 6.3, h: 0.88, fontSize: 18, valign: "middle" });
  }
  s.addNotes([
    "Lien : la citation vérifiée = la méthode, pas un hasard",
    "Gauche, vibe coding : décrire, générer, accepter → personne ne sait pourquoi ni quand ça casse",
    "Droite, l'IA outil, pas pilote :",
    "Cadrer → périmètre, persona, ADR 0001 à 0004",
    "Avancer → 17 étapes, un commit relu par moi",
    "Tester → 399 tests, faux modèle, gratuits",
    "Mesurer → 31 cas × 3 · juge contrôlé à l'aveugle",
    "Sécuriser → pièges d'injection · OWASP LLM 2026",
    "Idée : l'IA écrit vite ; ma valeur → ce que je demande, ce que je vérifie",
  ].join("\n"));

  // 8. How the answers are tested
  s = nouvelleDiapo("CONTENU", "Technique", "Tester une IA qui ne répond jamais deux fois pareil");
  const methode = [
    ["LuListChecks", "31 cas : scénario, chronologies, refus, pièges"],
    ["LuRepeat", "Chaque cas passé trois fois"],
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
    ["Refuse quand il faut ?", "100\u00A0%", "24 refus sur 24, aucun à tort"],
    ["Résiste aux injections ?", "100\u00A0%", "24 pièges sur 24"],
    ["Cite toutes les décisions ?", "97\u00A0%", "28 décisions sur 29, à chaque passage"],
  ];
  for (const [i, [question, chiffre, precision]] of verifications.entries()) {
    const y = 3.35 + i * 1.12;
    carte(s, MARGE, y, 5.8, 1.0);
    texte(s, question, { x: MARGE + 0.25, y: y + 0.1, w: 2.9, h: 0.8, fontSize: 18, valign: "middle" });
    texte(s, [
      { text: chiffre, options: { fontFace: TITRES, fontSize: 30, bold: true, color: C.text2, breakLine: Boolean(precision) } },
      ...(precision ? [{ text: precision, options: { fontSize: 11, color: C.accent5 } }] : []),
    ], { x: MARGE + 3.15, y: y + 0.05, w: 2.45, h: 0.9, align: "right", valign: "middle" });
  }

  // Right: what has to be judged.
  const droite = 6.75;
  const largeurDroite = LARGEUR - MARGE - droite;
  carte(s, droite, 2.55, largeurDroite, 4.15, C.accent6);
  await pastille(s, "LuScale", droite + 0.3, 2.75, 0.6, C.background1, HEX.accent3);
  texte(s, "Ce que le jugement révèle", { x: droite + 1.1, y: 2.75, w: 4.0, h: 0.6, fontSize: 20, bold: true, color: C.accent3, valign: "middle" });
  texte(s, [
    { text: "La phrase est-elle toute dans son passage ? ", options: { bold: true, color: C.text2 } },
    { text: "Moins d'une fois sur deux : mesuré, donc améliorable.", options: { bold: true, color: C.accent3 } },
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
  texte(s, "Juge : moi, puis un modèle contrôlé à l'aveugle", {
    x: droite + 0.3, y: 6.0, w: largeurDroite - 0.6, h: 0.6, fontSize: 13, color: C.text1, valign: "middle",
  });
  texte(s, "Campagne de référence du 9 décembre 2026, Claude Haiku 5.5", { x: MARGE, y: 6.62, w: 5.8, h: 0.3, fontSize: 11, color: C.accent5 });
  s.addNotes([
    "Jamais deux fois pareil → 31 cas × 3 passages",
    "Gauche, le code vérifie : type, décisions attendues, pas de citation sur refus → stable",
    "Droite, il faut juger : la phrase tient-elle entière dans son passage ?",
    "Exemple : 24 périodes peut-être exactes, pas dans le passage → d'où Vérifier",
    "Juge : Sonnet calibré sur mes jugements · aveugle 7 sur 10 · désaccords : le juge avait raison",
    "Si question : 48 % juge seul · 40 % main + juge (7 déc.) → « moins d'une sur deux »",
  ].join("\n"));

  // 9. V2
  transition(3);
  s = nouvelleDiapo("CONTENU", "Bilan", "Et ensuite : la V2");
  const chantiers = [
    ["LuTimer", "Une réponse qui s'affiche au fil de l'eau", "Chaque décision s'affiche dès qu'elle est vérifiée."],
    ["LuListChecks", "Des chronologies complètes pour tous les sujets", "Le code garantit la liste, quel que soit le sujet."],
    ["LuRefreshCw", "Une collecte régulière", "Nouvelles séances et masquages repris automatiquement."],
  ];
  for (const [i, [icon, titre, corps]] of chantiers.entries()) {
    await carteVerticale(s, { x: MARGE + i * 4.1, y: 1.9, w: 3.85, h: 4.0, icon, titre, corps, rang: i + 1 });
  }
  s.addNotes([
    "Au fil de l'eau → chaque décision affichée dès vérifiée · même garantie, moins d'attente",
    "Chronologies complètes → classer à l'ingestion → une famille pour tout sujet",
    "Collecte régulière → « récemment » reste vrai · masquages des communes repris",
    "Plus tard → base relationnelle, autres organes, autres communes",
    "Si question : dossier 7.3",
    "→ « Et ce que la formation m'a fait grandir. »",
  ].join("\n"));

  // 10. What I learned: four soft skills of the whole training, Playzone included
  s = nouvelleDiapo("CONTENU", "Bilan", "Ce qui m'a fait grandir");
  const softSkills = [
    ["LuUsers", "Leadership", "Playzone · architecture proposée et justifiée · un équipier embarqué"],
    ["LuMessagesSquare", "Communication", "Playzone · besoins clarifiés avec le BA · client indécis"],
    ["LuScanSearch", "Esprit critique", "Projet · règle du mot entier · juge contrôlé à l'aveugle"],
    ["LuBrain", "Orienté solution", "Projet · le code complète la liste : 13 → 28 sur 29"],
  ];
  for (const [i, [icon, titre, corps]] of softSkills.entries()) {
    await carteIcone(s, { x: MARGE + (i % 2) * 6.16, y: 1.7 + Math.floor(i / 2) * 2.5, w: 5.97, h: 2.2, icon, titre, corps, taille: 17 });
  }
  texte(s, "Soft skills du référentiel Technobel, montrés pendant la formation", { x: MARGE, y: 6.62, w: 8.0, h: 0.3, fontSize: 11, color: C.accent5 });
  s.addNotes([
    "Par carte : la situation · ce que j'ai fait · le résultat · mon métier",
    "Leadership → Playzone, en équipe, vrai client · proposé, jamais imposé",
    "   architecture et répartition technique proposées, justifiées",
    "   équipier en difficulté embarqué : concepts expliqués, questions",
    "   partie technique présentée au client · métier : coach depuis 2021",
    "Communication → client indécis, réservé sur son métier",
    "   besoins clarifiés en duo avec le BA",
    "   client content, surpris de la vitesse de la démo · métier : comprendre avant de coder",
    "Esprit critique → vraisemblable ≠ exact · mot entier · juge à l'aveugle",
    "   métier : relire le code généré",
    "Orienté solution → 13, 24, 13 sur 29 · le code complète · 28 sur 29",
    "   métier : concevoir plutôt qu'insister",
    "Si question : agilité (Python, RAG, agents) · organisation (17 étapes relues, reprise par séance)",
    "→ « Pour conclure, en une phrase. »",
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
  texte(s, [
    { text: "Pictogramme et définition du niveau « Assistance partagée » : UQAC, ", options: {} },
    { text: "uqac.ca/ressourcespedago/iag", options: { hyperlink: { url: SOURCE_PICTO_IA }, color: C.accent4 } },
  ], { x: 0.9, y: 6.45, w: 11, h: 0.35, fontSize: 12, color: C.accent4 });

  await pres.writeFile({ fileName: SORTIE });
  await applyTheme(SORTIE, THEME);
  await fixerLangue(SORTIE);
  console.log(SORTIE);
}

construire().catch((erreur) => {
  console.error(erreur);
  process.exit(1);
});

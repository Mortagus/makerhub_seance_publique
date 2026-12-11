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
  ["Le projet", "Le projet", "Des décisions publiques, à rendre lisibles"],
  ["La solution", "La solution", "En captures : chronologie, vérification, refus"],
  ["Technique", "Sous le capot", "Où intervient l'IA, et ce que le code garantit"],
  ["Bilan", "Bilan", "Ma façon de travailler, et la suite"],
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
  s.addNotes("15 secondes : le titre, puis enchaîner sur la scène du parent d'élève.");

  // 2. The scene: a parent in Hannut
  s = nouvelleDiapo("CONTENU", "Ouverture", "Un parent d'élève, à Hannut");
  carte(s, MARGE, 1.6, 4.4, 4.9);
  await pastille(s, "LuUser", MARGE + 0.35, 2.0, 1.1, C.accent1, HEX.lt1);
  texte(s, [
    { text: "Il a entendu dire que « ça change à l'école ».", options: { breakLine: true } },
    { text: "Il ne connaît pas les institutions.", options: { breakLine: true } },
    { text: "Il veut comprendre, simplement.", options: {} },
  ], { x: MARGE + 0.35, y: 3.4, w: 3.7, h: 2.8, fontSize: 18, paraSpaceAfter: 12 });
  s.addShape(pres.shapes.ROUNDED_RECTANGULAR_CALLOUT, {
    x: 5.5, y: 1.6, w: 7.2, h: 2.4, fill: { color: C.accent1 }, line: { type: "none" },
  });
  texte(s, "« Qu'a décidé le conseil récemment sur les écoles communales ? »", {
    x: 5.9, y: 1.85, w: 6.4, h: 1.8, fontFace: TITRES, italic: true, fontSize: 28, color: C.background1, valign: "middle",
  });
  texte(s, "Ce qu'il attend", { x: 5.5, y: 4.45, w: 7.2, h: 0.4, fontSize: 16, bold: true, color: C.accent5 });
  const attentes = [["LuBadgeCheck", "Une réponse juste"], ["LuScale", "Neutre"], ["LuEye", "Qu'il peut vérifier"]];
  for (const [i, [icon, libelle]] of attentes.entries()) {
    const x = 5.5 + i * 2.45;
    carte(s, x, 5.0, 2.25, 1.5, C.accent4);
    await pastille(s, icon, x + 0.8, 5.15, 0.65, C.background1);
    texte(s, libelle, { x: x + 0.1, y: 5.85, w: 2.05, h: 0.5, align: "center", fontSize: 16, bold: true, color: C.text2 });
  }
  s.addNotes([
    "45 secondes. Raconter, ne pas lire.",
    "• Un parent d'élève de Hannut entend que « ça change à l'école ». Il ne sait pas qui décide, ni où chercher.",
    "• Sa question, en langage courant : « Qu'a décidé le conseil récemment sur les écoles communales ? »",
    "• Ce qu'il attend : une réponse juste (jamais d'invention), neutre (pas d'avis politique), qu'il peut vérifier (le texte officiel). Ce sont les trois principes du projet.",
    "• Transition : « C'est pour lui que j'ai construit Séance publique. Avant, deux mots sur moi. »",
  ].join("\n"));

  // 3. Who am I
  s = nouvelleDiapo("CONTENU", "Ouverture", "Qui suis-je");
  texte(s, [
    { text: "Je ne change pas de métier : ", options: {} },
    { text: "je fais évoluer ma façon de l'exercer.", options: { highlight: SURLIGNE } },
  ], { x: MARGE, y: 1.45, w: UTILE, h: 0.6, fontFace: TITRES, italic: true, fontSize: 22, color: C.text2 });
  const jalons = [
    ["LuCode", "Depuis 2011", "Développeur web backend, 15 ans d'expérience"],
    ["LuPresentation", "Depuis 2021", "Coach et formateur"],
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
    "45 secondes. Repères, pas un texte à réciter.",
    "• 2011 : développeur web, surtout backend : PHP, Symfony, Drupal, SQL, intégration d'API, systèmes existants à faire vivre.",
    "• 2021 : coach ; transmettre fait partie de mon métier.",
    "• 2026 : la formation, pour revenir sur le marché avec des compétences à jour et tirer vraiment parti de l'IA.",
    "• Message : développer avec l'IA, et développer des applications qui intègrent l'IA. Séance publique, c'est le second.",
    "• Transition : « Revenons à notre parent. Pourquoi est-ce si difficile pour lui ? »",
  ].join("\n"));

  // 4. The problem
  transition(0);
  s = nouvelleDiapo("CONTENU", "Le projet", "Tout est publié : reste à le rendre lisible");
  texte(s, "Depuis 2022, les communes wallonnes publient leurs décisions en ligne.", {
    x: MARGE, y: 1.55, w: 4.2, h: 0.9, fontSize: 17, color: C.text2, bold: true,
  });
  texte(s, [{ text: "922", options: { highlight: SURLIGNE } }], {
    x: MARGE, y: 2.55, w: 4.2, h: 1.6, fontFace: TITRES, fontSize: 100, bold: true, color: C.text2,
  });
  texte(s, "décisions en un an, pour cinq communes de Hesbaye", { x: MARGE, y: 4.4, w: 4.0, h: 0.9, fontSize: 20 });
  const problemes = [
    ["LuLayers", "Dispersées", "Un sujet, plusieurs séances."],
    ["LuFileText", "Écrites pour l'administration", "« Ratification », « pouvoir organisateur »…"],
    ["LuLandmark", "Qui décide ?", "Commune, Communauté, Région."],
  ];
  for (const [i, [icon, titre, corps]] of problemes.entries()) {
    await carteIcone(s, { x: 5.2, y: 1.6 + i * 1.7, w: 7.53, h: 1.5, icon, titre, corps });
  }
  s.addNotes([
    "1 minute.",
    "• Le contexte, positif : décret wallon du 18 mai 2022, les communes publient leurs décisions sur Délibérations.be (iMio). C'est un vrai progrès de transparence.",
    "• Mais pour notre parent : un sujet traverse plusieurs séances (4 à 44 points chacune) ; le texte est écrit pour l'administration ; et il faut savoir qui décide (l'école : la commune ; l'enseignement : la Communauté française ; le bus scolaire : la Région).",
    "• Le projet : cinq communes, le conseil communal, une année. Au départ je voulais tout couvrir, de la commune au fédéral ; j'ai resserré pour pouvoir garantir chaque citation.",
    "Source : dossier 1.1 à 1.3.",
  ].join("\n"));

  // 5a. The solution: a chronology
  transition(1);
  s = nouvelleDiapo("CONTENU", "La solution", "Une question, une chronologie citée");
  const motsCles = [
    ["LuMessageCircleQuestion", "Langage courant"],
    ["LuMapPin", "Commune au choix"],
    ["LuCalendar", "Décisions datées"],
    ["LuQuote", "Chacune citée"],
  ];
  for (const [i, [icon, libelle]] of motsCles.entries()) {
    const y = 1.7 + i * 0.85;
    await pastille(s, icon, MARGE, y, 0.65);
    texte(s, libelle, { x: MARGE + 0.85, y, w: 3.5, h: 0.65, fontSize: 19, bold: true, color: C.text2, valign: "middle" });
  }
  capture(s, "choix_commune.png", MARGE, 5.15, 4.4, 4.4 * 490 / 1600);
  capture(s, "chronologie.png", 5.25, 1.6, 7.48, 7.48 * 1900 / 3000);
  s.addNotes("La question ne nomme pas la commune : l'outil propose les communes couvertes, sans appeler le modèle, donc sans coût. Une chronologie prend environ une minute, la progression s'affiche en direct. Pour le scénario : 28 décisions citées sur 29 attendues, à chaque passage de l'évaluation. Source : dossier 5.1 ; campagne de référence du 9 déc.");

  // 5b. Vérifier
  s = nouvelleDiapo("CONTENU", "La solution", "Vérifier : le passage officiel, surligné");
  capture(s, "verifier.png", MARGE, 1.6, 5.2 * 950 / 878, 5.2);
  const preuves = [
    ["LuHighlighter", "Le texte officiel, surligné"],
    ["LuFileText", "Un clic vers Délibérations.be"],
    ["LuEye", "Pas besoin de croire l'outil"],
  ];
  for (const [i, [icon, phrase]] of preuves.entries()) {
    await pastille(s, icon, 7.1, 2.0 + i * 1.55, 0.8);
    texte(s, phrase, { x: 8.15, y: 1.8 + i * 1.55, w: 4.55, h: 1.2, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
  }
  s.addNotes("Le surlignage vient des positions trouvées par la vérification ; l'extrait vient du texte officiel, jamais du modèle. « Page officielle » ouvre le point sur Délibérations.be. Transition : « Comment garantir que cette citation existe vraiment ? On y revient dans deux minutes. »");

  // 5c. Orientation when the answer is elsewhere
  s = nouvelleDiapo("CONTENU", "La solution", "Pas du ressort de la commune ? L'outil oriente");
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
  capture(s, "refus.png", 5.33, 2.75, 7.4, 7.4 * 531 / 1600);
  s.addNotes("Le transport scolaire relève de la Région wallonne : l'outil le dit, nomme l'organisme et donne sa page officielle. Ce texte est composé par le code, à partir d'une table de 17 sujets sourcés ; le modèle choisit seulement le motif. Aucune citation, puisqu'aucune décision du conseil ne répond. Source : dossier 5.1, 5.2.");

  // 6a. The technologies, and why
  transition(2);
  s = nouvelleDiapo("CONTENU", "Technique", "Les briques, et pourquoi elles");
  const briques = [
    ["LuCode", "Python et FastAPI", "Le langage de l'IA ; une seule application pour l'interface et l'API."],
    ["LuBot", "Claude Haiku 5.5", "Le modèle le plus rapide et le moins cher : un demi-centime par question."],
    ["LuSearch", "Qwen3, en local", "Cherche par le sens, pas par les mots. Gratuit, sur ma machine."],
    ["LuDatabase", "ChromaDB", "Retrouve en un instant les passages proches de la question."],
    ["LuBraces", "Pydantic", "Contrôle la forme de tout ce que renvoie le modèle."],
    ["LuContainer", "Docker", "Le même environnement partout ; les tests passent aussi dans le conteneur."],
  ];
  for (const [i, [icon, titre, corps]] of briques.entries()) {
    await carteIcone(s, { x: MARGE + (i % 2) * 6.16, y: 1.6 + Math.floor(i / 2) * 1.65, w: 5.97, h: 1.45, icon, titre, corps });
  }
  s.addNotes([
    "1 minute. Une phrase par brique, en langage simple.",
    "• Python 3.14 avec uv (environnement et dépendances verrouillées) ; FastAPI sert l'interface, l'API JSON, la progression en direct et le serveur MCP.",
    "• Claude Haiku 5.5 : le compte Anthropic est fourni par la formation ; dans la gamme, Haiku est le plus rapide et le moins cher, et Sonnet n'a pas fait mieux sur le jeu de test.",
    "• Embeddings Qwen3-Embedding-0.6B : un texte devient une liste de nombres qui représente son sens ; deux textes proches ont des nombres proches. Modèle multilingue, gratuit, exécuté en local : aucun texte ne sort pour l'indexation.",
    "• ChromaDB : la base qui range ces vecteurs et retrouve les plus proches de la question, avec un filtre par commune.",
    "• Pydantic : la réponse du modèle est une sortie structurée (un schéma JSON) ; Pydantic la valide avant tout affichage.",
    "• Docker : une image reproductible ; les 399 tests passent dans le conteneur (make docker-test).",
    "Source : dossier 4.2 et 4.3.",
  ].join("\n"));

  // 6b. Where AI steps in
  s = nouvelleDiapo("CONTENU", "Technique", "L'IA cherche et rédige, le code décide de ce qui s'affiche");
  const blocs = [
    ["LuSearch", "Recherche sémantique", "« École » retrouve aussi « enseignement fondamental ».", false],
    ["LuBot", "Agent", "Il choisit ses recherches et rédige la réponse.", false],
    ["LuShieldCheck", "Code", "Il vérifie chaque citation et compose les refus.", true],
  ];
  for (const [i, [icon, titre, corps, sombre]] of blocs.entries()) {
    const x = MARGE + i * 4.2;
    carte(s, x, 1.6, 3.7, 2.65, sombre ? C.text2 : C.background1);
    await pastille(s, icon, x + 0.3, 1.85, 0.75, sombre ? C.accent1 : C.accent4, sombre ? HEX.lt1 : HEX.accent1);
    texte(s, titre, { x: x + 1.2, y: 1.85, w: 2.3, h: 0.75, fontSize: 19, bold: true, valign: "middle", color: sombre ? C.background1 : C.text2 });
    texte(s, corps, { x: x + 0.3, y: 2.8, w: 3.1, h: 1.6, fontSize: 17, color: sombre ? C.background1 : C.text1 });
    if (i < 2) s.addImage({ data: await icone("LuArrowRight", HEX.accent5), x: x + 3.76, y: 2.83, w: 0.42, h: 0.42 });
  }
  carte(s, MARGE, 4.6, UTILE, 1.85, C.accent4);
  await pastille(s, "LuFlaskConical", MARGE + 0.35, 5.08, 0.9, C.background1);
  texte(s, [{ text: "Une consigne oriente le modèle, elle ne le contraint pas.", options: { highlight: SURLIGNE } }], {
    x: MARGE + 1.55, y: 4.8, w: 10.2, h: 0.6, fontFace: TITRES, italic: true, fontSize: 24, color: C.text2,
  });
  texte(s, "Scénario : 13, 24, puis 13 décisions sur 29 avec les seules consignes ; 28 quand le code complète la liste.", {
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
  texte(s, "Ce que le jugement révèle", { x: droite + 1.1, y: 2.75, w: 4.0, h: 0.6, fontSize: 20, bold: true, color: C.accent3, valign: "middle" });
  texte(s, [
    { text: "Le passage cité dit-il tout ce que dit la phrase ? ", options: { bold: true, color: C.text2 } },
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

  // 9a. Building with AI, as an engineer
  transition(3);
  s = nouvelleDiapo("CONTENU", "Bilan", "Avec l'IA, rester ingénieur logiciel");
  carte(s, MARGE, 1.6, 4.3, 4.9, C.accent4);
  await pastille(s, "LuWandSparkles", MARGE + 0.35, 1.9, 0.8, C.background1, HEX.accent5);
  texte(s, "Générer du code", { x: MARGE + 1.35, y: 1.9, w: 2.8, h: 0.8, fontSize: 20, bold: true, color: C.accent5, valign: "middle" });
  texte(s, [
    { text: "Décrire, générer, accepter.", options: { breakLine: true } },
    { text: "Le code arrive vite.", options: { breakLine: true } },
    { text: "Il a l'air de marcher.", options: {} },
  ], { x: MARGE + 0.35, y: 3.0, w: 3.6, h: 3.2, fontSize: 18, color: C.accent5, paraSpaceAfter: 14 });
  const preuvesIngenieur = [
    ["LuClipboardList", "Cadrer d'abord", "Périmètre, persona, 4 décisions d'architecture écrites"],
    ["LuGitCommitHorizontal", "Avancer par étapes", "17 étapes, chacune relue et validée par moi"],
    ["LuTestTube", "Tester", "399 tests automatiques, sans appel payant"],
    ["LuListChecks", "Mesurer", "31 cas passés trois fois, juge contrôlé à l'aveugle"],
    ["LuShieldCheck", "Sécuriser", "Injections testées, risques OWASP passés en revue"],
  ];
  for (const [i, [icon, titre, corps]] of preuvesIngenieur.entries()) {
    const y = 1.6 + i * 1.0;
    carte(s, 5.2, y, 7.53, 0.88);
    await pastille(s, icon, 5.4, y + 0.12, 0.64);
    texte(s, [
      { text: `${titre} : `, options: { bold: true, color: C.text2 } },
      { text: corps, options: {} },
    ], { x: 6.25, y, w: 6.3, h: 0.88, fontSize: 16, valign: "middle" });
  }
  s.addNotes([
    "1 minute.",
    "• À gauche, le « vibe coding » : on décrit, l'IA génère, on accepte. C'est rapide, ça a l'air de marcher, mais personne ne sait vraiment pourquoi, ni quand ça casse.",
    "• À droite, ce que j'ai fait sur Séance publique, avec l'IA comme outil et pas comme pilote :",
    "• cadrer d'abord (périmètre, persona, ADR 0001 à 0004) ; avancer en 17 étapes (E0 à E16), un commit par étape relu par moi ;",
    "• tester (399 tests, avec un faux modèle, donc gratuits et reproductibles) ; mesurer (31 cas × 3, modèle juge calibré puis contrôlé à l'aveugle) ; sécuriser (pièges d'injection, revue OWASP LLM 2026).",
    "• Idée à faire passer : l'IA écrit vite ; la valeur de l'ingénieur est dans ce qu'il lui demande, et dans ce qu'il vérifie.",
  ].join("\n"));

  // 9b. What I learned: four soft skills, shown in the project
  s = nouvelleDiapo("CONTENU", "Bilan", "Ce qui m'a fait grandir");
  const softSkills = [
    ["LuScanSearch", "Esprit critique", "« approuve » trouvé dans « désapprouve » : la règle du mot entier. Un juge contrôlé à l'aveugle avant de lui confier l'évaluation."],
    ["LuSparkles", "Agilité d'apprentissage", "Python, RAG, agents, évaluation d'un modèle : appris en formation, appliqués dans un projet complet."],
    ["LuWorkflow", "Sens de l'organisation", "17 étapes planifiées et datées, chacune relue avant la suivante ; une note de reprise à chaque séance."],
    ["LuBrain", "Orienté solution", "Le modèle oubliait des décisions : le code complète la liste, de 13 à 28 sur 29."],
  ];
  for (const [i, [icon, titre, corps]] of softSkills.entries()) {
    await carteIcone(s, { x: MARGE + (i % 2) * 6.16, y: 1.7 + Math.floor(i / 2) * 2.5, w: 5.97, h: 2.2, icon, titre, corps });
  }
  texte(s, "Soft skills du référentiel Technobel, chacun montré dans le projet", { x: MARGE, y: 6.62, w: 8.0, h: 0.3, fontSize: 11, color: C.accent5 });
  s.addNotes([
    "1 min 45, environ 25 secondes par carte. Pour chacune : ce que c'est, où je l'ai montré, ce que j'en fais dans mon métier.",
    "• Esprit critique (analyser, recouper, vérifier ses sources) : ma principale difficulté, rester alerte. Un texte vraisemblable n'est pas un texte exact, c'est tout le sujet de Séance publique. La vérification trouvait « approuve le budget » dans « désapprouve le budget » : d'où la règle du mot entier. Et le modèle juge n'a été utilisé qu'après un contrôle à l'aveugle ; sur les désaccords, c'est lui qui appliquait la règle le plus strictement. Questionner aussi ses propres jugements. Dans mon métier : relire le code généré, ne pas croire un résultat parce qu'il a l'air juste.",
    "• Agilité d'apprentissage (savoir ce qui est pertinent d'apprendre) : ma plus grande surprise, la richesse de l'écosystème qu'on peut brancher sur l'IA ; et en même temps, elle est moins autonome que je l'imaginais. Python, RAG, agents, évaluation : appris en formation, appliqués de bout en bout. Dans mon métier : une veille ciblée, apprendre ce qui sert le projet.",
    "• Sens de l'organisation (planifier dans un délai) : le plan E0 à E16, daté, un commit par étape relu et validé par moi, une note de reprise à chaque séance. Le travail avec les agents de code est structuré : analyse en amont, intentions écrites, délégation, relecture. Je reste responsable du code. Dans mon métier : découper, et rendre un projet transmissible.",
    "• Orienté solution (mobiliser les ressources pour résoudre) : quand une consigne stricte n'a pas suffi (13, 24, puis 13 décisions sur 29), j'ai déplacé la responsabilité vers le code, qui complète la liste (28 sur 29). Connaître un langage reste utile, mais la valeur est de plus en plus dans l'analyse : comprendre le système, formuler le problème, concevoir la solution. Dans mon métier : résoudre par la conception, pas par l'insistance.",
    "• Transition : « Et pour le projet, la suite. »",
  ].join("\n"));

  // 10. V2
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

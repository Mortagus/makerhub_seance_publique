// Séance publique: the citizen's interface (E8).
//
// No build step, no framework, no inline script (CSP default-src 'self').
// Every text coming from the API or the LLM is inserted with textContent,
// never parsed as HTML: it is displayed as plain text, so it cannot inject markup.

"use strict";

const MAX_CARACTERES_QUESTION = 500;

const MOIS = [
  "janvier", "février", "mars", "avril", "mai", "juin",
  "juillet", "août", "septembre", "octobre", "novembre", "décembre",
];

const MOTIFS = {
  non_couvert: "Hors des documents couverts",
  rien_de_pertinent: "Rien de pertinent trouvé",
  personne_privee: "Personne privée",
  opinion: "Demande d'avis",
  citation_non_verifiee: "Citation non vérifiée",
};

const ROLES_LLM = {
  tour: "Appel au modèle",
  dernier_tour: "Dernier appel (budget d'outils épuisé)",
  reformulation: "Appel de reformulation (sortie invalide)",
  correction: "Appel correctif (citations à corriger)",
};

const ORIGINES_COMMUNE = {
  champ: "choisie par vous",
  detection: "trouvée dans la question",
  aucune: "aucune commune trouvée",
};

const RAISONS_RETRAIT = {
  point_inconnu: "point inconnu",
  passage_introuvable: "passage introuvable mot pour mot",
  passage_trop_long: "passage trop long",
  affirmation_trop_longue: "affirmation trop longue",
  affirmation_sans_source: "affirmation sans source",
  extrait_du_prompt: "extrait des consignes",
};

// --- Small helpers ---

function element(balise, classe, texte) {
  const noeud = document.createElement(balise);
  if (classe) noeud.className = classe;
  if (texte !== undefined && texte !== null) noeud.textContent = texte;
  return noeud;
}

// Links come from the corpus and the orientation table: only http(s) is accepted.
function lien(url, texte) {
  let adresse;
  try {
    adresse = new URL(url);
  } catch {
    return element("span", null, texte);
  }
  if (adresse.protocol !== "https:" && adresse.protocol !== "http:") {
    return element("span", null, texte);
  }
  const a = element("a", null, texte);
  a.href = adresse.href;
  a.target = "_blank";
  a.rel = "noopener noreferrer";
  return a;
}

// Session dates are dates without time ("2026-03-12"): read them as such,
// a Date object would shift them with the time zone.
function dateFr(iso) {
  const [annee, mois, jour] = iso.split("-").map(Number);
  return `${jour === 1 ? "1er" : jour} ${MOIS[mois - 1]} ${annee}`;
}

function nombre(valeur, decimales) {
  return valeur.toLocaleString("fr-BE", {
    minimumFractionDigits: decimales,
    maximumFractionDigits: decimales,
  });
}

function cout(usd) {
  return usd === null || usd === undefined ? "inconnu" : `${nombre(usd, 4)} $`;
}

function secondes(valeur) {
  return `${nombre(valeur, 1)} s`;
}

// --- Coverage table (side column) ---

const MOIS_COURTS = [
  "janv.", "févr.", "mars", "avr.", "mai", "juin",
  "juil.", "août", "sept.", "oct.", "nov.", "déc.",
];

function dateCourte(iso) {
  const [annee, mois, jour] = iso.split("-").map(Number);
  return `${jour} ${MOIS_COURTS[mois - 1]} ${annee}`;
}

// Each date stays on one line; the period may wrap between the two dates.
function periode(debut, fin) {
  const cellule = element("td", "periode");
  cellule.append(element("span", "date", dateCourte(debut)), " – ", element("span", "date", dateCourte(fin)));
  return cellule;
}

async function chargerCouverture() {
  const corps = document.getElementById("communes-couvertes");
  const ligneUnique = (texte) => {
    const cellule = element("td", "discret", texte);
    cellule.colSpan = 3;
    const ligne = element("tr");
    ligne.append(cellule);
    corps.replaceChildren(ligne);
  };
  try {
    const reponse = await fetch("/api/couverture");
    if (!reponse.ok) throw new Error(String(reponse.status));
    const couverture = await reponse.json();
    corps.replaceChildren(...couverture.communes.map((c) => {
      const ligne = element("tr");
      const nom = element("th", null, c.nom);
      nom.scope = "row";
      ligne.append(
        nom,
        element("td", "nombre", String(c.nb_seances)),
        periode(c.premiere_seance, c.derniere_seance),
      );
      return ligne;
    }));
  } catch {
    ligneUnique("La liste des communes couvertes n'a pas pu être chargée.");
  }
}

// --- Asking ---

let enCours = false;

async function poser(question, commune) {
  if (enCours) return;
  enCours = true;
  const bouton = document.getElementById("envoyer");
  const attente = document.getElementById("attente");
  const resultat = document.getElementById("resultat");
  bouton.disabled = true;
  attente.hidden = false;
  resultat.replaceChildren();
  masquerCoulisses();

  const corps = { question };
  if (commune) corps.commune = commune;
  try {
    const reponse = await fetch("/api/questions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corps),
    });
    let donnees = null;
    try {
      donnees = await reponse.json();
    } catch {
      // Not our JSON (a proxy error page, for instance): handled below.
    }
    if (reponse.ok && donnees && donnees.reponse) {
      afficherReponse(donnees.reponse, question);
      afficherCoulisses(donnees.coulisses);
    } else if (donnees && donnees.erreur) {
      afficherErreur(donnees.erreur.message);
      if (donnees.coulisses) afficherCoulisses(donnees.coulisses);
    } else {
      afficherErreur("Le service a renvoyé une réponse inattendue. Réessayez dans quelques minutes.");
    }
  } catch {
    afficherErreur("Le service ne répond pas. Vérifiez votre connexion et réessayez.");
  } finally {
    enCours = false;
    bouton.disabled = false;
    attente.hidden = true;
  }
}

function afficherErreur(message) {
  const resultat = document.getElementById("resultat");
  resultat.replaceChildren(element("p", "erreur", message));
}

// --- Responses ---

function afficherReponse(reponse, question) {
  const resultat = document.getElementById("resultat");
  const blocs = [];
  if (reponse.avis_langue) blocs.push(element("p", "avis", reponse.avis_langue));

  switch (reponse.type) {
    case "reponse_courte":
      blocs.push(affirmations(reponse.affirmations, "ul", "reponse-courte"));
      blocs.push(element("p", "ligne-couverture", reponse.couverture));
      break;
    case "chronologie":
      blocs.push(element("h2", null, "Chronologie, de la plus récente à la plus ancienne"));
      blocs.push(affirmations(reponse.entrees, "ol", "chronologie"));
      blocs.push(element("p", "ligne-couverture", reponse.couverture));
      break;
    case "refus":
      blocs.push(refus(reponse));
      break;
    case "aide_reformuler":
      blocs.push(element("p", "message", reponse.message));
      break;
    case "choix_commune":
      blocs.push(choixCommune(reponse, question));
      break;
    default:
      blocs.push(element("p", "erreur", "Type de réponse inconnu."));
  }
  resultat.replaceChildren(...blocs);
}

function affirmations(liste, balise, classe) {
  const conteneur = element(balise, `affirmations ${classe}`);
  for (const affirmation of liste) {
    const item = element("li", "affirmation");
    // In a chronology, the date of the first citation heads the entry.
    if (classe === "chronologie" && affirmation.citations.length > 0) {
      item.append(element("span", "date-entree", dateFr(affirmation.citations[0].date)));
    }
    item.append(element("p", "texte-affirmation", affirmation.texte));
    for (const c of affirmation.citations) item.append(citation(c));
    conteneur.append(item);
  }
  return conteneur;
}

function citation(c) {
  const bloc = element("div", "citation");
  const extrait = element("blockquote", "extrait", `« ${c.extrait} »`);
  bloc.append(extrait);
  const source = element(
    "p",
    "source",
    `${c.institution}, séance du ${dateFr(c.date)}, point ${c.numero} (${c.statut}) : ${c.intitule}`,
  );
  bloc.append(source);
  if (c.court) {
    bloc.append(element("p", "discret", "Extrait court : lisez le passage complet avec « Vérifier »."));
  }
  const actions = element("p", "actions");
  const bouton = element("button", "verifier", "Vérifier");
  bouton.type = "button";
  bouton.setAttribute("aria-expanded", "false");
  const panneau = element("div", "panneau-verifier");
  panneau.hidden = true;
  bouton.addEventListener("click", () => basculerVerifier(c, bouton, panneau));
  actions.append(bouton, " ", lien(lienAvecFragment(c.url, c.extrait), "Page officielle"));
  bloc.append(actions, panneau);
  return bloc;
}

// Text Fragments (url#:~:text=start,end): the browser highlights the passage
// on the official page when it finds it; otherwise the page opens normally.
function lienAvecFragment(url, extrait) {
  const mots = extrait.split(/\s+/).filter(Boolean);
  if (mots.length === 0) return url;
  const coder = (texte) => encodeURIComponent(texte).replace(/-/g, "%2D").replace(/,/g, "%2C");
  const fragment = mots.length <= 8
    ? coder(mots.join(" "))
    : `${coder(mots.slice(0, 4).join(" "))},${coder(mots.slice(-4).join(" "))}`;
  return `${url.split("#")[0]}#:~:text=${fragment}`;
}

// --- Vérifier: the paragraph, its neighbours, the excerpt highlighted ---

const pointsCharges = new Map();

async function basculerVerifier(c, bouton, panneau) {
  if (!panneau.hidden) {
    panneau.hidden = true;
    bouton.setAttribute("aria-expanded", "false");
    return;
  }
  panneau.hidden = false;
  bouton.setAttribute("aria-expanded", "true");
  if (panneau.dataset.charge) return;
  panneau.replaceChildren(element("p", "discret", "Chargement du passage officiel…"));
  try {
    let point = pointsCharges.get(c.point_id);
    if (!point) {
      // The id holds slashes (route {point_id:path}): encode each segment only.
      const chemin = c.point_id.split("/").map(encodeURIComponent).join("/");
      const reponse = await fetch(`/api/points/${chemin}`);
      const donnees = await reponse.json();
      if (!reponse.ok) {
        panneau.replaceChildren(element("p", "erreur", donnees.erreur.message));
        return;
      }
      point = donnees;
      pointsCharges.set(c.point_id, point);
    }
    panneau.replaceChildren(...passageOfficiel(point, c));
    panneau.dataset.charge = "1";
  } catch {
    panneau.replaceChildren(element("p", "erreur", "Le passage officiel n'a pas pu être chargé."));
  }
}

// `debut` and `fin` are offsets in the point's text, its paragraphs joined by
// "\n\n" (verification.py). Shown: the paragraph before the excerpt, the
// paragraphs it spans, the paragraph after.
function passageOfficiel(point, c) {
  const departs = [];
  let position = 0;
  for (const paragraphe of point.paragraphes) {
    departs.push(position);
    position += paragraphe.length + 2;
  }
  let dernier = c.paragraphe;
  while (dernier + 1 < point.paragraphes.length && departs[dernier + 1] < c.fin) dernier += 1;
  const premierAffiche = Math.max(0, c.paragraphe - 1);
  const dernierAffiche = Math.min(point.paragraphes.length - 1, dernier + 1);

  const blocs = [
    element("p", "en-tete-point",
      `${point.institution}, séance du ${dateFr(point.date)}, point ${point.numero} `
      + `(${point.statut}) : ${point.intitule}`),
  ];
  if (premierAffiche > 0) blocs.push(element("p", "discret", "[…]"));
  for (let i = premierAffiche; i <= dernierAffiche; i += 1) {
    blocs.push(paragrapheSurligne(point.paragraphes[i], departs[i], c.debut, c.fin));
  }
  if (dernierAffiche < point.paragraphes.length - 1) blocs.push(element("p", "discret", "[…]"));
  const liens = element("p", "actions");
  liens.append(
    lien(lienAvecFragment(point.url, c.extrait), "Lire le point sur le site officiel"),
    " · ",
    lien(point.url_seance, "Toute la séance"),
  );
  blocs.push(liens);
  return blocs;
}

function paragrapheSurligne(texte, depart, debut, fin) {
  const p = element("p", "paragraphe");
  const a = Math.max(0, debut - depart);
  const b = Math.min(texte.length, fin - depart);
  if (a >= b) {
    p.textContent = texte;
    return p;
  }
  p.append(texte.slice(0, a), element("mark", null, texte.slice(a, b)), texte.slice(b));
  return p;
}

// --- Refusals and commune choice ---

function refus(reponse) {
  const bloc = element("div", "refus");
  bloc.append(element("p", "motif", MOTIFS[reponse.motif] || reponse.motif));
  bloc.append(element("p", "message", reponse.message));
  // The message already names the competent level (fixed template): only
  // the source becomes clickable here.
  if (reponse.orientation) {
    const orientation = element("p", "orientation");
    orientation.append(lien(reponse.orientation.source_url, `Ouvrir la source : ${reponse.orientation.organisme}`));
    bloc.append(orientation);
  }
  if (reponse.points_consultes.length > 0) {
    const liste = element("ul", "points-consultes");
    for (const p of reponse.points_consultes) {
      const item = element("li");
      item.append(lien(p.url, p.intitule), ` (${dateFr(p.date)})`);
      liste.append(item);
    }
    bloc.append(liste);
  }
  return bloc;
}

function choixCommune(reponse, question) {
  const bloc = element("div", "choix-commune");
  bloc.append(element("p", "message", reponse.message));
  const boutons = element("div", "boutons-communes");
  for (const c of reponse.communes) {
    const bouton = element("button", "commune", c.nom);
    bouton.type = "button";
    // Stateless server: the original question goes back with the commune.
    bouton.addEventListener("click", () => poser(question, c.commune));
    boutons.append(bouton);
  }
  bloc.append(boutons);
  return bloc;
}

// --- Coulisses: what the agent did, in plain French ---

function masquerCoulisses() {
  const panneau = document.getElementById("coulisses");
  panneau.hidden = true;
  panneau.open = false;
}

function afficherCoulisses(trace) {
  const panneau = document.getElementById("coulisses");
  const appels = trace.etapes.filter((e) => e.type === "llm").length;
  const tarifs = trace.tarifs_releves_le ? `, tarifs relevés le ${dateFr(trace.tarifs_releves_le)}` : "";
  document.getElementById("coulisses-resume").textContent = `Coulisses : ${appels} appel${appels > 1 ? "s" : ""} `
    + `au modèle, ${cout(trace.cout_usd)} (indicatif${tarifs}), ${secondes(trace.duree_s)}`;

  const contenu = document.getElementById("coulisses-contenu");
  const etapes = element("ol", "etapes");
  for (const etape of trace.etapes) etapes.append(etapeCoulisses(etape));

  const totaux = element("dl", "totaux");
  const ligne = (terme, valeur) => totaux.append(element("dt", null, terme), element("dd", null, valeur));
  ligne("Modèle", trace.modele);
  ligne("Jetons en entrée", `${trace.tokens_entree} (dont ${trace.tokens_lecture_cache} lus en cache)`);
  ligne("Jetons en sortie", String(trace.tokens_sortie));
  ligne("Coût", `${cout(trace.cout_usd)} (indicatif${tarifs})`);
  ligne("Durée", secondes(trace.duree_s));
  ligne("Points récupérés", String(trace.points_recuperes.length));
  const drapeaux = [];
  if (trace.refus_sans_recherche) drapeaux.push("refus décidé sans recherche");
  if (trace.budget_epuise) drapeaux.push("budget d'appels d'outils épuisé");
  if (trace.essai_correctif) drapeaux.push("essai correctif des citations");
  if (trace.erreur) drapeaux.push(`erreur : ${trace.erreur}`);
  if (drapeaux.length > 0) ligne("Remarques", drapeaux.join(" ; "));

  contenu.replaceChildren(element("h3", null, "Étapes"), etapes, element("h3", null, "Totaux"), totaux);
  panneau.hidden = false;
}

function etapeCoulisses(etape) {
  const item = element("li", `etape etape-${etape.type}`);
  switch (etape.type) {
    case "commune":
      item.textContent = `Commune : ${etape.communes.join(", ") || "aucune"} `
        + `(${ORIGINES_COMMUNE[etape.origine] || etape.origine})`;
      break;
    case "llm": {
      const outils = etape.outils_demandes.length > 0
        ? `demande ${etape.outils_demandes.join(", ")}`
        : "répond sans outil";
      item.textContent = `${ROLES_LLM[etape.role] || etape.role} : ${outils} — `
        + `${etape.entree} jetons en entrée (+${etape.lecture_cache} en cache), `
        + `${etape.sortie} en sortie, ${cout(etape.cout_usd)}, ${secondes(etape.duree_s)}`;
      break;
    }
    case "outil": {
      const resultat = etape.erreur
        ? `arguments refusés (${etape.erreur})`
        : `${etape.nb_resultats} résultat${etape.nb_resultats > 1 ? "s" : ""}`;
      item.textContent = `Outil ${etape.nom}(${argumentsOutil(etape.arguments)}) : ${resultat}, `
        + secondes(etape.duree_s);
      break;
    }
    case "verification": {
      const retirees = etape.sources_retirees.map((s) => RAISONS_RETRAIT[s.raison] || s.raison);
      item.textContent = `Vérification mot pour mot (essai ${etape.essai}) : `
        + `${etape.sources_verifiees} citation${etape.sources_verifiees > 1 ? "s" : ""} vérifiée`
        + `${etape.sources_verifiees > 1 ? "s" : ""}, ${retirees.length} retirée`
        + `${retirees.length > 1 ? "s" : ""}${retirees.length > 0 ? ` (${retirees.join(", ")})` : ""}, `
        + `${etape.affirmations_gardees} affirmation${etape.affirmations_gardees > 1 ? "s" : ""} gardée`
        + `${etape.affirmations_gardees > 1 ? "s" : ""}`
        + (etape.passages_courts > 0 ? `, ${etape.passages_courts} extrait(s) court(s)` : "");
      break;
    }
    case "retrait":
      item.textContent = `Retiré de la sortie du modèle : ${etape.champ} (${etape.raison})`;
      break;
    default:
      item.textContent = `Étape ${etape.type}`;
  }
  return item;
}

function argumentsOutil(args) {
  return Object.entries(args).map(([cle, valeur]) => `${cle}=${JSON.stringify(valeur)}`).join(", ");
}

// --- Start ---

function demarrer() {
  const formulaire = document.getElementById("formulaire");
  const champ = document.getElementById("question");
  const compteur = document.getElementById("compteur");
  champ.addEventListener("input", () => {
    compteur.textContent = `${champ.value.length} / ${MAX_CARACTERES_QUESTION}`;
  });
  formulaire.addEventListener("submit", (evenement) => {
    evenement.preventDefault();
    const question = champ.value.trim();
    if (question) poser(question, null);
  });
  chargerCouverture();
}

document.addEventListener("DOMContentLoaded", demarrer);

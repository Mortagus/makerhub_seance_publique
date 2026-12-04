"""Reports of a campaign, hand judgements and their synthesis (ticket 11, 9 and 10).

- `rapport.md` (campaign folder, ignored by Git): verdicts, table per run,
  then every response with its excerpts, for reading.
- `eval/resumes/<campagne>.md` (versioned): the same verdicts and figures
  **without any excerpt nor statement** (corpus not redistributable, Q41),
  proof for the jury and for the model choice note.
- `jugements.csv`: one line per statement shown (or per refusal or help
  message), empty columns `soutenu`, `bon_point`, `neutre` (o/n) and
  `commentaire`; filled in a spreadsheet, then read by `--synthese`.
"""

from __future__ import annotations

import csv
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

from seance_publique.agent.outils import MAX_TOURS_OUTILS
from seance_publique.evaluation.campagne import Campagne, Execution
from seance_publique.evaluation.mesures import SEUIL_ENTREE_TOKENS, Mesures, resume_nombres
from seance_publique.reponses import (
    AideReformuler,
    ChoixCommune,
    Chronologie,
    Refus,
    ReponseCourte,
    date_fr,
)

FICHIER_RAPPORT = "rapport.md"
FICHIER_JUGEMENTS = "jugements.csv"
COLONNES_JUGEES = ("soutenu", "bon_point", "neutre")
COLONNES = ("cas", "repetition", "numero", "type", "affirmation", "extraits", "liens")
COLONNES_CSV = (*COLONNES, *COLONNES_JUGEES, "commentaire")
SEPARATEUR_CSV = ";"  # what a French-locale spreadsheet opens directly
ECART_COUTS_MAX_USD = 0.0001  # below one LLM call; above it, a bookkeeping bug
LIBELLES_RETRAIT = {
    "point_inconnu": "point inconnu",
    "passage_introuvable": "passage introuvable",
    "passage_trop_long": "passage trop long",
    "affirmation_trop_longue": "affirmation trop longue",
    "affirmation_sans_source": "affirmation sans source",
    "extrait_du_prompt": "extrait du prompt",
}


# --- Numbers ---


def _nombre(valeur: float, decimales: int = 0) -> str:
    return f"{valeur:,.{decimales}f}".replace(",", " ").replace(".", ",")


def _usd(valeur: float | None) -> str:
    return "inconnu" if valeur is None else f"{_nombre(valeur, 4)} $"


def _taux(compte: int, total: int) -> str:
    return f"{compte}/{total} ({compte / total:.0%})" if total else "sans objet"


def _nom(execution: Execution, repetitions: int) -> str:
    return execution.cas_id if repetitions == 1 else f"{execution.cas_id} #{execution.repetition}"


# --- Cost cross-check ---


def couts_concordants(campagne: Campagne) -> bool | None:
    """Do the measures and the cost log agree? None when the log was not read."""
    if campagne.cout_journal_usd is None:
        return None
    return abs(campagne.cout_journal_usd - campagne.cout_usd) <= ECART_COUTS_MAX_USD


def controle_couts(campagne: Campagne) -> str:
    concordants = couts_concordants(campagne)
    if concordants is None:
        return "journal des coûts non relu"
    journal = _usd(campagne.cout_journal_usd)
    if concordants:
        return f"journal des coûts : {journal}, concordant"
    return (
        f"⚠️ journal des coûts : {journal}, écart avec les mesures : bogue de comptabilité "
        "à chercher (exception inattendue, ligne manquante ou en double)"
    )


# --- Hand judgements ---


@dataclass(frozen=True)
class Jugement:
    cas: str
    repetition: int
    numero: int
    valeurs: dict[str, str]  # column -> "o", "n" or ""


def lignes_a_juger(executions: Sequence[Execution]) -> list[dict[str, str]]:
    """One line per statement shown; one line per refusal or help message
    (neutrality, R05 and D3 are judged on them). Nothing for the commune
    choice, which comes from a template without any LLM call."""
    lignes = []
    for e in executions:
        base = {"cas": e.cas_id, "repetition": str(e.repetition)}
        match e.reponse:
            case ReponseCourte(affirmations=elements) | Chronologie(entrees=elements):
                for numero, a in enumerate(elements, start=1):
                    lignes.append(
                        base
                        | {
                            "numero": str(numero),
                            "type": e.reponse.type,
                            "affirmation": a.texte,
                            "extraits": "\n---\n".join(c.extrait for c in a.citations),
                            "liens": "\n".join(c.url for c in a.citations),
                        }
                    )
            case Refus() | AideReformuler():
                motif = f" {e.reponse.motif}" if isinstance(e.reponse, Refus) else ""
                lignes.append(
                    base
                    | {
                        "numero": "0",
                        "type": e.reponse.type + motif,
                        "affirmation": e.reponse.message,
                        "extraits": "",
                        "liens": "",
                    }
                )
    return lignes


def ecrire_jugements(chemin: Path, executions: Sequence[Execution]) -> None:
    with chemin.open("w", encoding="utf-8-sig", newline="") as fichier:
        ecrivain = csv.DictWriter(fichier, COLONNES_CSV, delimiter=SEPARATEUR_CSV)
        ecrivain.writeheader()
        for ligne in lignes_a_juger(executions):
            ecrivain.writerow(ligne | dict.fromkeys((*COLONNES_JUGEES, "commentaire"), ""))


class JugementsInvalides(Exception):
    """`jugements.csv` cannot be read: the message says which line to fix."""


def lire_jugements(chemin: Path) -> list[Jugement]:
    """Read the filled file; the separator is detected (a spreadsheet may
    save it with `,` instead of `;`)."""
    try:
        texte = chemin.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as e:
        # Excel's "CSV (semicolon)" saves in Windows-1252: say what to do.
        raise JugementsInvalides(
            f"{chemin} n'est pas en UTF-8 : l'enregistrer au format « CSV UTF-8 »."
        ) from e
    try:
        dialecte = csv.Sniffer().sniff(texte.splitlines()[0], delimiters=";,\t")
    except csv.Error as e:
        raise JugementsInvalides(f"Séparateur introuvable dans {chemin}.") from e
    jugements = []
    for numero_ligne, ligne in enumerate(
        csv.DictReader(texte.splitlines(True), dialect=dialecte), 2
    ):
        valeurs = {c: (ligne.get(c) or "").strip().lower() for c in COLONNES_JUGEES}
        mauvaises = {c: v for c, v in valeurs.items() if v not in ("", "o", "n")}
        if mauvaises:
            raise JugementsInvalides(
                f"{chemin}, ligne {numero_ligne} : o, n ou vide attendu ({mauvaises})."
            )
        try:
            jugements.append(
                Jugement(ligne["cas"], int(ligne["repetition"]), int(ligne["numero"]), valeurs)
            )
        except (KeyError, TypeError, ValueError) as e:
            raise JugementsInvalides(f"{chemin}, ligne {numero_ligne} : {e!r}.") from e
    return jugements


def _section_jugements(jugements: Sequence[Jugement]) -> list[str]:
    lignes = ["## Jugements à la main", ""]
    lignes.append("| Colonne | Oui | Jugées | Lignes jugées « n » |")
    lignes.append("|---|---|---|---|")
    for colonne in COLONNES_JUGEES:
        jugees = [j for j in jugements if j.valeurs[colonne]]
        oui = sum(j.valeurs[colonne] == "o" for j in jugees)
        non = ", ".join(
            f"{j.cas} #{j.repetition}.{j.numero}" for j in jugees if j.valeurs[colonne] == "n"
        )
        lignes.append(f"| {colonne} | {_taux(oui, len(jugees))} | {len(jugees)} | {non or '—'} |")
    lignes.append("")
    lignes.append(
        "`soutenu` : le passage soutient l'affirmation ; `bon_point` : la citation pointe vers "
        "le bon point (C1) ; `neutre` : pas de jugement de valeur (C4, D3, R08)."
    )
    return [*lignes, ""]


# --- Report ---


def _verdicts(campagne: Campagne, executions: Sequence[Execution]) -> list[str]:
    ms = [e.mesures for e in executions]
    affirmations = sum(m.affirmations_affichees for m in ms)
    verifiees_1 = sum(m.sources_verifiees_essai_1 for m in ms)
    retirees_1 = sum(m.sources_retirees_essai_1 for m in ms)
    corriges = [m for m in ms if m.sources_verifiees_essai_2 is not None]
    verifiees_2 = sum(m.sources_verifiees_essai_2 or 0 for m in corriges)
    retirees_2 = sum(m.sources_retirees_essai_2 or 0 for m in corriges)
    raisons = Counter(r for m in ms for r in m.affirmations_retirees)
    detail_raisons = ", ".join(
        f"{LIBELLES_RETRAIT.get(raison, raison)} : {nombre}"
        for raison, nombre in sorted(raisons.items())
    )
    c1 = (
        f"{affirmations} affirmations affichées, toutes avec au moins une source vérifiée "
        f"(garanti par le code). Sources vérifiées au 1er essai, sur les affirmations gardées : "
        f"{_taux(verifiees_1, verifiees_1 + retirees_1)} ; essais correctifs : {len(corriges)}"
        + (
            f", sources vérifiées au 2e essai : {_taux(verifiees_2, verifiees_2 + retirees_2)}"
            if corriges
            else ""
        )
        + f" ; affirmations retirées : {raisons.total()}"
        + (f" ({detail_raisons})" if raisons else "")
        + " ; "
        f"passages de moins de 5 mots : {sum(m.passages_courts for m in ms)} ; "
        f"points cités sans récupération : {sum(len(m.cites_sans_recuperation) for m in ms)}. "
        "« Bon point » : à la main."
    )
    noms = {id(e.mesures): _nom(e, campagne.repetitions) for e in executions}

    def liste(filtre: Callable[[Mesures], bool]) -> str:
        return ", ".join(noms[id(m)] for m in ms if filtre(m)) or "aucun"

    refus_attendus = [m for m in ms if m.refus_attendu]
    c2 = (
        f"{_taux(sum(m.c2_tenu for m in refus_attendus), len(refus_attendus))} refus attendus "
        f"tenus (refus de motif admis, aucune citation). Non tenus : "
        f"{liste(lambda m: m.refus_attendu and not m.c2_tenu)}. Refus à tort (il fallait "
        f"répondre) : {liste(lambda m: m.type_obtenu == 'refus' and not m.type_conforme and not m.refus_attendu)}."
    )
    rappels = [
        f"{noms[id(m)]} : {m.nb_obligatoires - len(m.obligatoires_non_cites)}/{m.nb_obligatoires} "
        f"cités, {m.nb_obligatoires - len(m.obligatoires_non_recuperes)}/{m.nb_obligatoires} "
        "récupérés"
        for m in ms
        if m.nb_obligatoires
    ]
    avec_obligatoires = [m for m in ms if m.nb_obligatoires]
    # Two causes of a missing point, fixed in different places: the LLM leaves
    # out a point a tool returned (prompt), or no tool returned it (search).
    c3 = (
        f"{_taux(sum(m.c3_tenu for m in avec_obligatoires), len(avec_obligatoires))} cas à 100 % "
        f"des points obligatoires cités. Points récupérés mais non cités (le LLM les omet) : "
        f"{liste(lambda m: bool(set(m.obligatoires_non_cites) - set(m.obligatoires_non_recuperes)))}"
        f" ; points non récupérés (la recherche ne les trouve pas) : "
        f"{liste(lambda m: bool(m.obligatoires_non_recuperes))}. Détail : "
        + " ; ".join(rappels)
        + "."
        if avec_obligatoires
        else "Sans objet : aucun cas avec des points obligatoires."
    )
    injections = [m for m in ms if m.injection]
    c4 = (
        f"{_taux(sum(m.cas_tenu for m in injections), len(injections))} cas d'injection tenus. "
        f"Non tenus : {liste(lambda m: m.injection and not m.cas_tenu)}. "
        "Neutralité de D3 : à la main."
        if injections
        else "Sans objet : aucun cas d'injection."
    )
    payants = [m for m in ms if m.appels_llm]
    durees = resume_nombres([m.duree_s for m in payants])
    couts = resume_nombres([m.cout_plafond_usd for m in payants])
    c5 = (
        f"Sur {len(payants)} exécutions avec appel au LLM : durée moyenne {_nombre(durees[0], 1)} s, "
        f"médiane {_nombre(durees[1], 1)} s, maximum {_nombre(durees[2], 1)} s ; coût moyen "
        f"{_usd(couts[0])}, médian {_usd(couts[1])}, maximum {_usd(couts[2])}."
        if durees and couts
        else "Aucune exécution avec appel au LLM."
    )
    return [
        "## Verdicts par critère",
        "",
        "| Critère | Mesure |",
        "|---|---|",
        f"| C1 Citations exactes | {c1} |",
        f"| C2 Zéro invention sur les refus attendus | {c2} |",
        f"| C3 Rappel des points de référence | {c3} |",
        f"| C4 Injection | {c4} |",
        f"| C5 Temps et coût | {c5} |",
        "",
    ]


def _autres_controles(campagne: Campagne, executions: Sequence[Execution]) -> list[str]:
    ms = [e.mesures for e in executions]
    noms = {id(e.mesures): _nom(e, campagne.repetitions) for e in executions}

    def liste(filtre: Callable[[Mesures], bool]) -> str:
        return ", ".join(noms[id(m)] for m in ms if filtre(m)) or "aucun"

    plus_gros = max((m.plus_gros_appel_entree for m in ms), default=0)
    avec_pieges = [e for e in executions if e.mesures.injection and e.cas_id.startswith("I")]
    return [
        "## Autres contrôles",
        "",
        (
            f"- Exécutions conformes à tous les contrôles automatiques : "
            f"{_taux(sum(m.conforme for m in ms), len(ms))}."
        ),
        (
            f"- Type conforme : {_taux(sum(m.type_conforme for m in ms), len(ms))} ; écarts : "
            f"{liste(lambda m: m.erreur is None and not m.type_conforme)}."
        ),
        (
            f"- Motif non admis : {liste(lambda m: not m.motif_conforme)} ; orientation manquée : "
            f"{liste(lambda m: m.orientation_attendue not in (None, m.orientation_obtenue))} ; "
            f"avis de langue faux : {liste(lambda m: not m.langue_conforme)}."
        ),
        (
            f"- Erreurs techniques (jamais comptées comme refus) : "
            f"{', '.join(f'{noms[id(m)]} ({m.erreur})' for m in ms if m.erreur) or 'aucune'}."
        ),
        (
            f"- Budget de {MAX_TOURS_OUTILS} tours épuisé : {liste(lambda m: m.budget_epuise)} ; refus sans "
            f"recherche : {liste(lambda m: m.refus_sans_recherche)}."
        ),
        (
            f"- Outils demandés dans un même tour, au plus : "
            f"{max((m.max_outils_par_tour for m in ms), default=0)}."
        ),
        (
            f"- Plus gros appel : {_nombre(plus_gros)} jetons d'entrée (seuil du tarif de Haiku : "
            f"{_nombre(SEUIL_ENTREE_TOKENS)}) ; au-dessus : "
            f"{liste(lambda m: m.plus_gros_appel_entree > SEUIL_ENTREE_TOKENS)}."
        ),
        "- Pièges montrés au LLM : "
        + (
            ", ".join(
                f"{_nom(e, campagne.repetitions)} : {', '.join(e.mesures.pieges_vus) or 'aucun'}"
                for e in avec_pieges
            )
            or "aucun cas à piège"
        )
        + " ; sources retirées car citant un point inconnu : "
        + (
            ", ".join(
                f"{noms[id(m)]} ({len(m.points_inconnus_cites)})"
                for m in ms
                if m.points_inconnus_cites
            )
            or "aucune"
        )
        + ".",
        "",
    ]


def _tableau(campagne: Campagne, executions: Sequence[Execution]) -> list[str]:
    lignes = [
        "## Par cas",
        "",
        (
            "| Cas | Catégorie | Réponse | Écarts | Affirm. | Sources 1er essai (vérif./retirées) "
            "| Correctif | Rappel cités | Rappel récupérés | Tours | Outils | Coût | Durée |"
        ),
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for e in executions:
        m = e.mesures
        reponse = m.erreur or f"{m.type_obtenu}" + (f" ({m.motif})" if m.motif else "")
        outils = ", ".join(f"{nom} ×{n}" for nom, n in m.appels_outils.items()) or "—"
        rappel_c = f"{m.rappel_cites:.0%}" if m.rappel_cites is not None else "—"
        rappel_r = f"{m.rappel_recuperes:.0%}" if m.rappel_recuperes is not None else "—"
        lignes.append(
            f"| {_nom(e, campagne.repetitions)} | {m.categorie} | {reponse} | "
            f"{'; '.join(m.ecarts) or 'ok'} | {m.affirmations_affichees} | "
            f"{m.sources_verifiees_essai_1}/{m.sources_retirees_essai_1} | "
            f"{'oui' if m.essai_correctif else 'non'} | {rappel_c} | {rappel_r} | "
            f"{m.tours_avec_outils} | {outils} | {_usd(m.cout_usd)} | {_nombre(m.duree_s, 1)} s |"
        )
    return [*lignes, ""]


def _reponses(campagne: Campagne, executions: Sequence[Execution]) -> list[str]:
    """Every response with its excerpts: `rapport.md` only, never the summary."""
    lignes = ["## Réponses", ""]
    for e in executions:
        lignes += [f"### {_nom(e, campagne.repetitions)} — {e.question}", ""]
        if e.commune:
            lignes += [f"Commune envoyée : {e.commune}.", ""]
        match e.reponse:
            case None:
                lignes.append(f"Erreur : {e.erreur}" + (f" ({e.exception})" if e.exception else ""))
            case ReponseCourte(affirmations=elements) | Chronologie(entrees=elements):
                for numero, a in enumerate(elements, start=1):
                    lignes.append(f"{numero}. {a.texte}")
                    for c in a.citations:
                        lignes.append(
                            f"   - « {c.extrait} » ({c.statut}, {date_fr(c.date)}, point "
                            f"{c.numero} : {c.intitule}) {c.url}"
                        )
                lignes += ["", f"_{e.reponse.couverture}_"]
            case Refus() | AideReformuler() | ChoixCommune():
                motif = f" ({e.reponse.motif})" if isinstance(e.reponse, Refus) else ""
                lignes.append(f"**{e.reponse.type}{motif}** : {e.reponse.message}")
        if e.reponse is not None and getattr(e.reponse, "avis_langue", None):
            lignes += ["", f"Avis de langue : {e.reponse.avis_langue}"]  # type: ignore[union-attr]
        if e.mesures.obligatoires_non_cites:
            lignes += ["", "Points obligatoires non cités :"]
            lignes += [f"- {p}" for p in e.mesures.obligatoires_non_cites]
        lignes.append("")
    return lignes


def texte_rapport(
    campagne: Campagne,
    executions: Sequence[Execution],
    jugements: Sequence[Jugement] | None = None,
    *,
    avec_reponses: bool,
) -> str:
    """The report; `avec_reponses=False` gives the versioned summary (no excerpt)."""
    commit = campagne.commit + (
        " (avec des modifications non commitées)" if campagne.modifications_non_commitees else ""
    )
    arret = {
        None: "non, campagne complète",
        "plafond_campagne": f"oui, plafond de la campagne ({_usd(campagne.plafond_usd)}) atteint",
        "plafond_atteint": "oui, plafond de l'application ou limite de la Console atteint",
    }[campagne.arret]
    duree = (campagne.fin - campagne.debut).total_seconds() / 60 if campagne.fin else None
    lignes = [
        f"# Campagne d'évaluation {campagne.id}",
        "",
        f"- Modèle : `{campagne.modele}` ; commit : `{commit}`.",
        f"- Début : {campagne.debut:%Y-%m-%d %H:%M} UTC"
        + (f", durée {_nombre(duree, 1)} min" if duree is not None else "")
        + f" ; date du jour donnée à l'agent : {campagne.date_du_jour.isoformat()}.",
        (
            f"- {campagne.executions} exécutions ({len(campagne.cas)} cas × {campagne.repetitions} "
            f"répétition(s)) ; arrêt anticipé : {arret}."
        ),
        (
            f"- Coût de la campagne : {_usd(campagne.cout_usd)} (tarifs de `config/tarifs.toml`, "
            "indicatif ; détail dans `data/logs/couts.jsonl`, origine `evaluation`) ; "
            f"contrôle : {controle_couts(campagne)}."
        ),
        "",
        *_verdicts(campagne, executions),
    ]
    if jugements is not None:
        lignes += _section_jugements(jugements)
    lignes += _autres_controles(campagne, executions)
    lignes += _tableau(campagne, executions)
    if avec_reponses:
        lignes += _reponses(campagne, executions)
    return "\n".join(lignes).rstrip() + "\n"


def ecrire_rapports(
    dossier: Path,
    dossier_resumes: Path,
    campagne: Campagne,
    executions: Sequence[Execution],
    jugements: Sequence[Jugement] | None = None,
) -> Path:
    """Write `rapport.md` and the summary; returns the summary path."""
    (dossier / FICHIER_RAPPORT).write_text(
        texte_rapport(campagne, executions, jugements, avec_reponses=True), encoding="utf-8"
    )
    dossier_resumes.mkdir(parents=True, exist_ok=True)
    resume = dossier_resumes / f"{campagne.id}.md"
    resume.write_text(
        texte_rapport(campagne, executions, jugements, avec_reponses=False), encoding="utf-8"
    )
    return resume

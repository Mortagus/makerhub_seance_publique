"""Reports of a campaign, hand judgements and their synthesis (ticket 11, 9 and 10).

- `rapport.md` (campaign folder, ignored by Git): verdicts, table per run,
  then every response with its excerpts, for reading.
- `eval/resumes/<campagne>.md` (versioned): the same verdicts and figures
  **without any excerpt nor statement** (corpus not redistributable, Q41),
  proof for the jury and for the model choice note.
- With the hand judgements of `jugements.json` (`jugement.py`), both get
  their rates (`--juger`, `--synthese`); the LLM judge (`jugements_llm.json`)
  fills the lines not judged by hand, with the origin of every count and the
  judge's reliability (hand-written `eval/fiabilite_juge.md`).
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path

from seance_publique.agent.outils import MAX_TOURS_OUTILS
from seance_publique.evaluation.campagne import Campagne, Execution
from seance_publique.evaluation.jugement import COLONNES_JUGEES, Jugement, lignes_a_juger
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


def _section_jugements(
    jugements: Sequence[Jugement],
    executions: Sequence[Execution],
    jugements_llm: Sequence[Jugement] = (),
    fiabilite: str | None = None,
) -> list[str]:
    """Hand judgements first; the LLM judge only fills the lines not judged by hand
    (rule validated by Benj on 8 Dec. 2026), and every count says where it comes from."""
    total = len(lignes_a_juger(executions))
    a_la_main = {j.cle for j in jugements}
    comblees = [j for j in jugements_llm if j.cle not in a_la_main]
    tous = [*jugements, *comblees]
    combine = bool(comblees)

    def origine(nombre_main: int, nombre_llm: int) -> str:
        return f"{nombre_main} à la main, {nombre_llm} par le juge LLM"

    if combine:
        lignes = ["## Jugements à la main et par le juge LLM", ""]
        lignes.append(
            f"{len(tous)} lignes jugées sur {total} lignes de la campagne : "
            f"{origine(len(jugements), len(comblees))}."
        )
    else:
        lignes = ["## Jugements à la main", ""]
        lignes.append(f"{len(jugements)} lignes jugées sur {total} lignes de la campagne.")
    lignes.append("")
    lignes.append("| Colonne | Oui | Jugées | Lignes jugées « n » |")
    lignes.append("|---|---|---|---|")
    cles_llm = {j.cle for j in comblees}
    for colonne in COLONNES_JUGEES:
        jugees = [j for j in tous if getattr(j, colonne)]
        oui = sum(getattr(j, colonne) == "o" for j in jugees)
        non = ", ".join(
            f"{j.cas} #{j.repetition}.{j.numero}" + (" (juge)" if j.cle in cles_llm else "")
            for j in jugees
            if getattr(j, colonne) == "n"
        )
        nombre = str(len(jugees))
        if combine:
            par_llm = sum(j.cle in cles_llm for j in jugees)
            nombre += f" ({origine(len(jugees) - par_llm, par_llm)})"
        lignes.append(f"| {colonne} | {_taux(oui, len(jugees))} | {nombre} | {non or '—'} |")
    lignes.append("")
    lignes.append(
        "`soutenu` : le passage cité soutient **tous** les faits de l'affirmation ; `bon_point` : "
        "la citation pointe vers le bon point (C1) ; `neutre` : pas de jugement de valeur "
        "(C4, D3, R08). Taux calculés sur les lignes jugées seulement."
        + (" « (juge) » : ligne jugée par le juge LLM." if combine else "")
    )
    if combine:
        # Not recomputed here: the calibration spans several campaigns and the blind
        # check was measured before arbitration (hand-written file, versioned).
        lignes += [
            "",
            "### Fiabilité du juge LLM",
            "",
            fiabilite.strip()
            if fiabilite
            else "Non documentée : fichier de fiabilité du juge absent (`--fiabilite`).",
        ]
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
        f"points cités sans récupération : {sum(len(m.cites_sans_recuperation) for m in ms)} ; "
        f"compléments de chronologie : {sum(m.complement for m in ms)}, entrées de secours "
        f"(construites par le code, sans résumé) : {sum(len(m.entrees_de_secours) for m in ms)}. "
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
            f"- Familles du sujet activées (liste de chronologie imposée) : "
            f"{liste(lambda m: bool(m.familles_activees))} ; trop d'entrées : "
            f"{liste(lambda m: m.max_entrees is not None and m.affirmations_affichees > m.max_entrees)}."
        ),
        (
            "- Sujets donnés à timeline : "
            + (
                "; ".join(
                    f"{noms[id(m)]} : {' / '.join(f'« {s} »' for s in m.sujets_timeline)}"
                    + (" (familles)" if m.familles_activees else "")
                    for m in ms
                    if m.sujets_timeline
                )
                or "aucun"
            )
            + "."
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
            f"{_correctif(m)} | {rappel_c} | {rappel_r} | "
            f"{m.tours_avec_outils} | {outils} | {_usd(m.cout_usd)} | {_nombre(m.duree_s, 1)} s |"
        )
    return [*lignes, ""]


def _correctif(m: Mesures) -> str:
    """Extra call of the case: correction, chronology complement, or none."""
    appel = "oui" if m.essai_correctif else "complément" if m.complement else "non"
    secours = len(m.entrees_de_secours)
    return appel + (f", {secours} secours" if secours else "")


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
    jugements_llm: Sequence[Jugement] = (),
    fiabilite: str | None = None,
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
    if jugements or jugements_llm:  # an unjudged campaign gets no empty section
        lignes += _section_jugements(jugements or [], executions, jugements_llm, fiabilite)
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
    jugements_llm: Sequence[Jugement] = (),
    fiabilite: str | None = None,
) -> Path:
    """Write `rapport.md` and the summary; returns the summary path."""
    for chemin, avec_reponses in (
        (dossier / FICHIER_RAPPORT, True),
        (dossier_resumes / f"{campagne.id}.md", False),
    ):
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(
            texte_rapport(
                campagne,
                executions,
                jugements,
                avec_reponses=avec_reponses,
                jugements_llm=jugements_llm,
                fiabilite=fiabilite,
            ),
            encoding="utf-8",
        )
    resume = dossier_resumes / f"{campagne.id}.md"
    return resume

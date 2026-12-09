"""Plain-text rendering of a response and of its trace, for `demander`.

User-facing text is in French; the trace keeps the field names of the code,
so it can be read next to `agent/trace.py`.
"""

from __future__ import annotations

from seance_publique.agent.trace import (
    EtapeCommune,
    EtapeLLM,
    EtapeOutil,
    EtapeRetrait,
    EtapeSecours,
    EtapeVerification,
    Trace,
)
from seance_publique.reponses import (
    Affirmation,
    AideReformuler,
    ChoixCommune,
    Chronologie,
    Refus,
    ReponseAPI,
    ReponseCourte,
    date_fr,
    source_orientation,
)


def texte_reponse(reponse: ReponseAPI) -> str:
    lignes: list[str] = []
    match reponse:
        case ReponseCourte(affirmations=affirmations) | Chronologie(entrees=affirmations):
            lignes.append(reponse.message)
            for i, affirmation in enumerate(affirmations, 1):
                lignes += _affirmation(i, affirmation)
            lignes.append(reponse.couverture)
        case Refus():
            lignes.append(f"[refus : {reponse.motif}] {reponse.message}")
            if reponse.orientation is not None:
                lignes.append(source_orientation(reponse.orientation))
        case AideReformuler() | ChoixCommune():
            lignes.append(reponse.message)
    if not isinstance(reponse, ChoixCommune) and reponse.avis_langue:
        lignes.insert(0, reponse.avis_langue)
    if isinstance(reponse, ChoixCommune):
        lignes.append("Relancer avec --commune " + " | ".join(c.commune for c in reponse.communes))
    return "\n".join(lignes)


def _affirmation(numero: int, affirmation: Affirmation) -> list[str]:
    secours = "" if affirmation.redigee else " [sans résumé : entrée construite par le code]"
    lignes = [f"{numero}. {affirmation.texte}{secours}"]
    for c in affirmation.citations:
        lignes.append(
            f"   « {c.extrait} »"
            f"\n   — {c.institution}, séance du {date_fr(c.date)}, point {c.numero} "
            f"({c.statut}) : {c.intitule}"
            f"\n     {c.url}  [point_id {c.point_id}, paragraphe {c.paragraphe}"
            f"{', extrait court' if c.court else ''}]"
        )
    return lignes


def texte_trace(trace: Trace) -> str:
    lignes = [f"Coulisses ({trace.modele}, date du jour {trace.date_du_jour.isoformat()}) :"]
    for etape in trace.etapes:
        match etape:
            case EtapeCommune():
                lignes.append(f"  commune : {etape.communes or 'aucune'} ({etape.origine})")
            case EtapeLLM():
                cout = "inconnu" if etape.cout_usd is None else f"{etape.cout_usd:.5f} $"
                outils = ", ".join(etape.outils_demandes) or "aucun outil"
                lignes.append(
                    f"  LLM {etape.role} : {etape.entree} jetons en entrée "
                    f"(+{etape.lecture_cache} lus en cache, +{etape.ecriture_cache} écrits), "
                    f"{etape.sortie} en sortie, {cout}, arrêt {etape.arret}, {outils}, "
                    f"{etape.duree_s} s"
                )
            case EtapeOutil():
                erreur = f", erreur : {etape.erreur}" if etape.erreur else ""
                lignes.append(
                    f"  outil {etape.nom}({_arguments(etape.arguments)}) : "
                    f"{etape.nb_resultats} résultats{erreur}, {etape.duree_s} s"
                )
            case EtapeVerification():
                lignes.append(
                    f"  vérification (essai {etape.essai}) : {etape.sources_verifiees} sources "
                    f"vérifiées, {len(etape.sources_retirees)} retirées "
                    f"{[s.raison for s in etape.sources_retirees] or ''}, "
                    f"{etape.affirmations_gardees} affirmations gardées, "
                    f"citées sans récupération : {etape.cites_sans_recuperation or 'aucune'}"
                )
            case EtapeRetrait():
                lignes.append(f"  retrait : {etape.champ} ({etape.raison})")
            case EtapeSecours():
                lignes.append(f"  entrées de secours (sans résumé) : {etape.point_ids}")
    drapeaux = [
        nom
        for nom, actif in (
            ("refus_sans_recherche", trace.refus_sans_recherche),
            ("budget_epuise", trace.budget_epuise),
            ("essai_correctif", trace.essai_correctif),
        )
        if actif
    ]
    total_usd = trace.cout_usd  # a computed property: read once, then narrowed
    cout = "inconnu" if total_usd is None else f"{total_usd:.5f} $"
    lignes.append(
        f"  total : {len(trace.appels_llm)} appels LLM, {trace.tours_avec_outils} tours avec "
        f"outils, {trace.tokens_entree} jetons en entrée, {trace.tokens_sortie} en sortie, "
        f"{cout} (indicatif), {trace.duree_s} s"
        + (f", drapeaux : {', '.join(drapeaux)}" if drapeaux else "")
    )
    return "\n".join(lignes)


def _arguments(arguments: dict[str, object]) -> str:
    return ", ".join(f"{k}={v!r}" for k, v in arguments.items())

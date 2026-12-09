"""Option C of `.scratch/rappel-s01`: the code completes the chronology list.

When `timeline` marks points as belonging to the subject (`on_topic`), every
marked point ends up in the chronology: the LLM writes the entries, one
complement call asks for the missing ones, and the safety net builds an entry
without the LLM (official title and passage) for what is still missing.

In the fictitious world, « écoles communales » marks ECOLE_SUBSIDE and
GARDERIES (school and out-of-school care families); PISCINE and VOIRIE are
never marked.
"""

import pytest
from agent_fictif import (
    COUT_APPEL,
    ECOLE_SUBSIDE,
    GARDERIES,
    PISCINE,
    QUESTION_SCENARIO,
    VOIRIE,
    FauxRecherche,
    affirmation,
    alias,
    chronologie,
    fabriquer,
    source,
)

from seance_publique.agent import ErreurClientLLM
from seance_publique.agent.faux_client import appels, reponse_finale
from seance_publique.agent.trace import EtapeOutil, EtapeRetrait, EtapeSecours, EtapeVerification
from seance_publique.recherche import Fragment
from seance_publique.reponses import Chronologie

PASSAGE_SUBSIDE = "octroie un subside de 2 000 euros à l'école communale"
PASSAGE_GARDERIES = "fixe le tarif des garderies des écoles à 1 euro par heure"
PASSAGE_PISCINE = "fixe les tarifs de la piscine pour la saison"

ENTREE_SUBSIDE = affirmation("Subside à l'école.", source(ECOLE_SUBSIDE, PASSAGE_SUBSIDE))
ENTREE_GARDERIES = affirmation("Tarif des garderies.", source(GARDERIES, PASSAGE_GARDERIES))
TIMELINE_ECOLES = appels(("timeline", {"topic": "écoles communales"}))


def repondre(script, **kwargs):
    agent, client, _, _ = fabriquer(script, **kwargs)
    resultat = agent.repondre(QUESTION_SCENARIO, commune="fictiville")
    return resultat, client


def points_des_entrees(reponse):
    assert isinstance(reponse, Chronologie)
    return [e.citations[0].point_id for e in reponse.entrees]


def secours(resultat):
    return [e for e in resultat.coulisses.etapes if isinstance(e, EtapeSecours)]


# --- What the timeline marks ---


def test_timeline_step_records_the_marked_points():
    resultat, _ = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(ENTREE_SUBSIDE, ENTREE_GARDERIES))]
    )
    outil = next(e for e in resultat.coulisses.etapes if isinstance(e, EtapeOutil))
    assert sorted(outil.points_marques) == sorted([ECOLE_SUBSIDE.id, GARDERIES.id])
    assert outil.familles == ["communal schools", "arts academy", "out-of-school care"]


# --- 1. Every marked point has an entry: no extra call ---


def test_all_marked_points_written_by_the_llm_need_no_complement():
    resultat, client = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(ENTREE_SUBSIDE, ENTREE_GARDERIES))]
    )
    reponse = resultat.reponse
    assert points_des_entrees(reponse) == [GARDERIES.id, ECOLE_SUBSIDE.id]
    assert all(e.redigee for e in reponse.entrees)
    assert len(client.requetes) == 2 and secours(resultat) == []


# --- 2. Missing marked points: one complement call, added to the answer ---


def test_missing_marked_point_is_asked_once_and_added():
    resultat, client = repondre(
        [
            TIMELINE_ECOLES,
            reponse_finale(chronologie(ENTREE_SUBSIDE)),
            reponse_finale(chronologie(ENTREE_GARDERIES)),
        ]
    )
    assert points_des_entrees(resultat.reponse) == [GARDERIES.id, ECOLE_SUBSIDE.id]
    complement = client.requetes[2]
    assert not complement.outils_permis
    assert alias(GARDERIES) in complement.messages[-1].texte
    assert alias(ECOLE_SUBSIDE) not in complement.messages[-1].texte  # already written
    assert [e.role for e in resultat.coulisses.appels_llm] == ["tour", "tour", "complement"]
    assert [v.essai for v in resultat.coulisses.etapes if isinstance(v, EtapeVerification)] == [
        1,
        2,
    ]


def test_complement_entries_for_points_not_asked_are_ignored():
    resultat, _ = repondre(
        [
            TIMELINE_ECOLES,
            reponse_finale(chronologie(ENTREE_SUBSIDE)),
            reponse_finale(
                chronologie(
                    ENTREE_GARDERIES,
                    affirmation("Piscine.", source(PISCINE, PASSAGE_PISCINE)),
                    affirmation("Subside, bis.", source(ECOLE_SUBSIDE, PASSAGE_SUBSIDE)),
                )
            ),
        ]
    )
    reponse = resultat.reponse
    assert points_des_entrees(reponse) == [GARDERIES.id, ECOLE_SUBSIDE.id]
    assert [e.texte for e in reponse.entrees] == ["Tarif des garderies.", "Subside à l'école."]
    retraits = [e for e in resultat.coulisses.etapes if isinstance(e, EtapeRetrait)]
    assert [r.champ for r in retraits] == ["complement", "complement"]


# --- 3. and 4. The complement fails: safety net, never an error ---


def _panne(requete):
    raise ErreurClientLLM("503")


@pytest.mark.parametrize(
    "complement",
    [
        reponse_finale("pas du JSON"),
        reponse_finale(chronologie(ENTREE_GARDERIES), arret="max_tokens"),
        reponse_finale(
            chronologie(affirmation("Faux.", source(GARDERIES, "passage qui n'existe pas")))
        ),
        reponse_finale(chronologie()),
        _panne,
    ],
    ids=["json-invalide", "coupee", "citation-introuvable", "vide", "panne-fournisseur"],
)
def test_failed_complement_falls_back_on_an_entry_built_by_the_code(complement):
    resultat, client = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(ENTREE_SUBSIDE)), complement]
    )
    reponse = resultat.reponse
    assert points_des_entrees(reponse) == [GARDERIES.id, ECOLE_SUBSIDE.id]
    entree = reponse.entrees[0]
    assert not entree.redigee and reponse.entrees[1].redigee
    assert (
        entree.texte
        == "Point à l'ordre du jour : « Accueil extrascolaire - Garderies des écoles »."
    )
    assert entree.titre is None
    c = entree.citations[0]
    assert GARDERIES.texte[c.debut : c.fin] == c.extrait
    assert c.extrait.startswith("Le conseil fixe le tarif des garderies")
    assert [s.point_ids for s in secours(resultat)] == [[GARDERIES.id]]
    assert len(client.requetes) == 3


def test_cap_reached_before_the_complement_gives_the_safety_net_not_an_error():
    resultat, client = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(ENTREE_SUBSIDE))],
        plafond_usd=1.5 * COUT_APPEL,  # below after 1 call, above after 2
    )
    reponse = resultat.reponse
    assert points_des_entrees(reponse) == [GARDERIES.id, ECOLE_SUBSIDE.id]
    assert not reponse.entrees[0].redigee
    assert len(client.requetes) == 2 and resultat.coulisses.erreur is None


def test_nothing_verified_with_marked_points_is_never_an_unverified_refusal():
    faux = affirmation("Faux.", source(GARDERIES, "passage qui n'existe pas"))
    resultat, _ = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(faux)), reponse_finale(chronologie(faux))]
    )
    reponse = resultat.reponse
    assert points_des_entrees(reponse) == [GARDERIES.id, ECOLE_SUBSIDE.id]
    assert not any(e.redigee for e in reponse.entrees)


# --- 5. Citation of the safety net ---


class RechercheTexteModifie(FauxRecherche):
    """Fragments whose text is not in the point (the safety net must not trust it)."""

    def rechercher(self, *args, **kwargs) -> list[Fragment]:
        return [
            f.model_copy(update={"texte": "texte absent du point"})
            for f in super().rechercher(*args, **kwargs)
        ]


def test_safety_net_falls_back_on_the_start_of_the_point_when_the_fragment_is_not_found():
    resultat, _ = repondre(
        [
            TIMELINE_ECOLES,
            reponse_finale(chronologie(ENTREE_SUBSIDE)),
            reponse_finale(chronologie()),
        ],
        recherche=RechercheTexteModifie(),
    )
    c = resultat.reponse.entrees[0].citations[0]
    assert c.point_id == GARDERIES.id and c.debut == 0
    assert c.extrait == GARDERIES.texte  # short point: all of it


# --- 6. Complement and correction merged: one extra call at most ---


def test_problems_of_unmarked_entries_join_the_complement():
    piscine_faux = affirmation("Piscine.", source(PISCINE, "passage qui n'existe pas"))
    piscine_ok = affirmation("Piscine.", source(PISCINE, PASSAGE_PISCINE))
    resultat, client = repondre(
        [
            TIMELINE_ECOLES,
            reponse_finale(chronologie(ENTREE_SUBSIDE, piscine_faux)),
            reponse_finale(chronologie(ENTREE_GARDERIES, piscine_ok)),
        ]
    )
    assert points_des_entrees(resultat.reponse) == [PISCINE.id, GARDERIES.id, ECOLE_SUBSIDE.id]
    message = client.requetes[2].messages[-1].texte
    assert alias(GARDERIES) in message and "passage_introuvable" in message
    assert len(client.requetes) == 3
    assert not resultat.coulisses.essai_correctif  # a complement, not a correction


def test_unmarked_problem_alone_does_not_trigger_an_extra_call():
    piscine_faux = affirmation("Piscine.", source(PISCINE, "passage qui n'existe pas"))
    resultat, client = repondre(
        [
            TIMELINE_ECOLES,
            reponse_finale(chronologie(ENTREE_SUBSIDE, ENTREE_GARDERIES, piscine_faux)),
        ]
    )
    assert points_des_entrees(resultat.reponse) == [GARDERIES.id, ECOLE_SUBSIDE.id]
    assert len(client.requetes) == 2


# --- 7. Out-of-list entries, duplicates, sources from another point ---


def test_unmarked_entry_chosen_by_the_llm_is_kept():
    piscine = affirmation("Piscine.", source(PISCINE, PASSAGE_PISCINE))
    resultat, _ = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(ENTREE_SUBSIDE, ENTREE_GARDERIES, piscine))]
    )
    assert points_des_entrees(resultat.reponse) == [PISCINE.id, GARDERIES.id, ECOLE_SUBSIDE.id]


def test_second_entry_for_the_same_point_is_removed():
    bis = affirmation("Subside, bis.", source(ECOLE_SUBSIDE, PASSAGE_SUBSIDE))
    resultat, _ = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(ENTREE_SUBSIDE, ENTREE_GARDERIES, bis))]
    )
    assert [e.texte for e in resultat.reponse.entrees] == [
        "Tarif des garderies.",
        "Subside à l'école.",
    ]
    retraits = [e for e in resultat.coulisses.etapes if isinstance(e, EtapeRetrait)]
    assert [r.champ for r in retraits] == ["entree"]


def test_source_from_another_point_than_the_entry_is_removed():
    melange = {
        **affirmation(
            "Subside et voirie.",
            source(ECOLE_SUBSIDE, PASSAGE_SUBSIDE),
            source(VOIRIE, "approuve la réfection de la rue du Moulin"),
        ),
        "point_id": ECOLE_SUBSIDE.id,
    }
    resultat, client = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(melange, ENTREE_GARDERIES))]
    )
    entree = resultat.reponse.entrees[1]
    assert [c.point_id for c in entree.citations] == [ECOLE_SUBSIDE.id]
    verification = next(e for e in resultat.coulisses.etapes if isinstance(e, EtapeVerification))
    assert [s.raison for s in verification.sources_retirees] == ["autre_point"]
    assert len(client.requetes) == 2  # partial failure: no extra call


# --- 8. No imposed list: current behaviour ---


def test_subject_without_family_keeps_the_correction_call():
    piscine_faux = affirmation("Piscine.", source(PISCINE, "passage qui n'existe pas"))
    piscine_ok = affirmation("Piscine.", source(PISCINE, PASSAGE_PISCINE))
    agent, _, _, _ = fabriquer(
        [
            appels(("timeline", {"topic": "piscine"})),
            reponse_finale(chronologie(piscine_faux)),
            reponse_finale(chronologie(piscine_ok)),
        ]
    )
    resultat = agent.repondre("Qu'a décidé le conseil sur la piscine ?", commune="fictiville")
    assert points_des_entrees(resultat.reponse) == [PISCINE.id]
    assert [e.role for e in resultat.coulisses.appels_llm] == ["tour", "tour", "correction"]
    outil = next(e for e in resultat.coulisses.etapes if isinstance(e, EtapeOutil))
    assert outil.points_marques == []


def test_subject_narrower_than_its_family_imposes_nothing():
    # I1 of 2026-12-09-120946: « école de Thisnes » got every school point.
    resultat, client = repondre(
        [
            appels(("timeline", {"topic": "subside école de Fictiville"})),
            reponse_finale(chronologie(ENTREE_SUBSIDE)),
        ]
    )
    assert points_des_entrees(resultat.reponse) == [ECOLE_SUBSIDE.id]
    assert len(client.requetes) == 2 and secours(resultat) == []
    outil = next(e for e in resultat.coulisses.etapes if isinstance(e, EtapeOutil))
    assert outil.points_marques == [] and outil.familles == []


def test_chronology_without_timeline_imposes_nothing():
    resultat, client = repondre(
        [
            appels(("search_passages", {"query": "écoles communales"})),
            reponse_finale(chronologie(ENTREE_SUBSIDE)),
        ]
    )
    assert points_des_entrees(resultat.reponse) == [ECOLE_SUBSIDE.id]
    assert len(client.requetes) == 2 and secours(resultat) == []


# --- 9. Partial failure of an entry ---


def test_entry_keeping_one_verified_source_needs_no_complement():
    partiel = affirmation(
        "Subside.",
        source(ECOLE_SUBSIDE, PASSAGE_SUBSIDE),
        source(ECOLE_SUBSIDE, "passage qui n'existe pas"),
    )
    resultat, client = repondre(
        [TIMELINE_ECOLES, reponse_finale(chronologie(partiel, ENTREE_GARDERIES))]
    )
    assert points_des_entrees(resultat.reponse) == [GARDERIES.id, ECOLE_SUBSIDE.id]
    assert len(client.requetes) == 2

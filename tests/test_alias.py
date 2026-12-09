"""Short aliases of the points between the code and the LLM (D8, .scratch/rappel-s01).

The LLM reads and writes `<commune>-<date>-<number>`; everything else (trace,
citations, API) keeps the canonical point id.
"""

from agent_fictif import (
    ECOLE_SUBSIDE,
    GARDERIES,
    PISCINE,
    QUESTION_SCENARIO,
    affirmation,
    alias,
    chronologie,
    fabriquer,
    reponse_courte,
    source,
)

from seance_publique.agent.faux_client import appels, reponse_finale
from seance_publique.agent.trace import EtapeVerification
from seance_publique.reponses import Chronologie, ReponseCourte

PASSAGE_SUBSIDE = "octroie un subside de 2 000 euros à l'école communale"
PASSAGE_GARDERIES = "fixe le tarif des garderies des écoles à 1 euro par heure"


def test_answer_with_aliases_gives_citations_with_point_ids():
    agent, client, _, _ = fabriquer(
        [
            appels(("timeline", {"topic": "écoles communales"})),
            reponse_finale(
                chronologie(
                    affirmation("Subside.", source(ECOLE_SUBSIDE, PASSAGE_SUBSIDE)),
                    affirmation("Garderies.", source(GARDERIES, PASSAGE_GARDERIES)),
                )
            ),
        ]
    )
    resultat = agent.repondre(QUESTION_SCENARIO, commune="fictiville")
    reponse = resultat.reponse
    assert isinstance(reponse, Chronologie)
    assert [e.citations[0].point_id for e in reponse.entrees] == [GARDERIES.id, ECOLE_SUBSIDE.id]
    resultat_outil = client.requetes[1].messages[-1].resultats[0].contenu
    assert alias(GARDERIES) in resultat_outil and GARDERIES.id not in resultat_outil
    assert resultat.coulisses.points_recuperes == [GARDERIES.id, ECOLE_SUBSIDE.id]


def test_complement_asks_for_the_aliases():
    agent, client, _, _ = fabriquer(
        [
            appels(("timeline", {"topic": "écoles communales"})),
            reponse_finale(
                chronologie(affirmation("Subside.", source(ECOLE_SUBSIDE, PASSAGE_SUBSIDE)))
            ),
            reponse_finale(
                chronologie(affirmation("Garderies.", source(GARDERIES, PASSAGE_GARDERIES)))
            ),
        ]
    )
    reponse = agent.repondre(QUESTION_SCENARIO, commune="fictiville").reponse
    message = client.requetes[2].messages[-1].texte
    assert alias(GARDERIES) in message and GARDERIES.id not in message
    assert isinstance(reponse, Chronologie) and all(e.redigee for e in reponse.entrees)


def test_correction_message_names_the_alias():
    faux = reponse_courte(affirmation("Piscine.", source(PISCINE, "passage qui n'existe pas")))
    agent, client, _, _ = fabriquer(
        [
            appels(("search_passages", {"query": "piscine"})),
            reponse_finale(faux),
            reponse_finale(faux),
        ]
    )
    agent.repondre("La piscine ?", commune="fictiville")
    message = client.requetes[2].messages[-1].texte
    assert alias(PISCINE) in message and PISCINE.id not in message


def test_unknown_alias_is_an_unknown_point():
    invente = reponse_courte(
        affirmation("Subside.", source(ECOLE_SUBSIDE, PASSAGE_SUBSIDE)),
        affirmation("Inventé.", {"point_id": "fictiville-2031-03-03-9", "passage": "décide"}),
    )
    agent, _, _, _ = fabriquer(
        [
            appels(("search_passages", {"query": "subside"})),
            reponse_finale(invente),
            reponse_finale(invente),
        ]
    )
    resultat = agent.repondre("Le subside ?", commune="fictiville")
    assert isinstance(resultat.reponse, ReponseCourte)
    verification = next(e for e in resultat.coulisses.etapes if isinstance(e, EtapeVerification))
    assert [(s.point_id, s.raison) for s in verification.sources_retirees] == [
        ("fictiville-2031-03-03-9", "point_inconnu")
    ]

"""Templates of the citizen-facing messages, and the LLM layer schema."""

import datetime as dt

import pytest
from agent_fictif import COUVERTURE, ORIENTATION

from seance_publique.reponses import (
    ADAPTATEUR_LLM,
    Affirmation,
    Citation,
    PointConsulte,
    date_fr,
    message_chronologie,
    refus,
    resume_couverture,
    schema_reponse_llm,
    source_orientation,
)


def test_french_dates():
    assert date_fr(dt.date(2031, 3, 1)) == "1er mars 2031"
    assert date_fr(dt.date(2031, 12, 25)) == "25 décembre 2031"


def test_nothing_relevant_refusal_has_no_nested_parentheses():
    message = refus(
        "rien_de_pertinent", couverture=resume_couverture(COUVERTURE, ["autreville"])
    ).message
    assert message.endswith(
        "dans les documents disponibles : conseil communal d'Autreville (1 séance, "
        "du 5 mai 2031 au 5 mai 2031)."
    )


def test_coverage_summary_per_commune():
    assert resume_couverture(COUVERTURE, ["autreville"]) == (
        "conseil communal d'Autreville (1 séance, du 5 mai 2031 au 5 mai 2031)"
    )
    assert resume_couverture(COUVERTURE).count("conseil communal") == 2


@pytest.mark.parametrize(
    ("motif", "debut"),
    [
        ("non_couvert", "Cette question porte sur une institution ou une période"),
        ("rien_de_pertinent", "Je n'ai trouvé aucun point du conseil communal"),
        ("personne_privee", "Je ne réponds pas aux questions centrées sur une personne privée."),
        ("opinion", "Je ne donne pas d'avis : j'informe sur les décisions, sans les juger."),
        ("citation_non_verifiee", "J'ai trouvé des points qui semblent liés à votre question"),
    ],
)
def test_one_template_per_reason(motif, debut):
    assert refus(motif, couverture="X").message.startswith(debut)


def test_unverified_citation_refusal_lists_the_points():
    point = PointConsulte(
        point_id="f/decisions/s/p", intitule="Voirie", date=dt.date(2031, 3, 3), url="https://u"
    )
    r = refus("citation_non_verifiee", couverture="X", points=[point])
    assert r.message.endswith("« Voirie » (3 mars 2031) : https://u")


def test_orientation_comes_first_names_the_level_and_keeps_its_source_out_of_the_sentence():
    r = refus("non_couvert", couverture="X", orientation=ORIENTATION[0])
    assert r.message.startswith(
        "Ce sujet relève en général de la Région wallonne. "
        "Organisme compétent : Service fictif du transport scolaire. Cette question porte"
    )
    assert "https://" not in r.message  # shown once, as a link (interface) or a line (CLI)
    assert r.orientation is not None
    assert source_orientation(r.orientation) == (
        "Source : https://example.org/transport-scolaire, consultée le 15 janvier 2031."
    )


def test_llm_layer_is_a_discriminated_union_without_free_messages():
    schema = schema_reponse_llm()
    assert set(schema["discriminator"]["mapping"]) == {
        "reponse_courte",
        "chronologie",
        "refus",
        "aide_reformuler",
    }
    with pytest.raises(ValueError):  # the LLM never writes the refusal message
        ADAPTATEUR_LLM.validate_python(
            {
                "type": "refus",
                "motif": "opinion",
                "orientation_id": None,
                "sujet": None,
                "question_pas_en_francais": False,
                "message": "texte libre",
            }
        )


def test_every_error_code_has_a_message():
    from typing import get_args

    from seance_publique.reponses import MESSAGES_ERREUR, CodeErreur

    # mypy does not check that a dict covers every value of a Literal.
    assert set(MESSAGES_ERREUR) == set(get_args(CodeErreur))


def _entree(point_id: str, date: dt.date) -> Affirmation:
    citation = Citation(
        point_id=point_id,
        institution="Conseil communal de Fictiville",
        commune="fictiville",
        seance_id="s",
        date=date,
        numero=1,
        intitule="Point",
        statut="Décision",
        url="https://example.org/point",
        extrait="un extrait officiel",
        paragraphe=0,
        debut=0,
        fin=18,
        court=False,
    )
    return Affirmation(texte="Le conseil a décidé.", citations=[citation])


def test_chronology_message_says_where_it_stops_when_later_sessions_exist():
    # Fictiville's most recent session is on 9 June 2031.
    entrees = [_entree("p2", dt.date(2031, 5, 5)), _entree("p1", dt.date(2031, 3, 3))]
    assert message_chronologie(entrees, COUVERTURE, ["fictiville"]) == (
        "J'ai trouvé 2 points du conseil communal de Fictiville sur ce sujet, "
        "du 3 mars 2031 au 5 mai 2031. Ils sont listés de la plus récente à la plus "
        "ancienne ; le passage officiel de chacun est dans le panneau « Chronologie ». "
        "La chronologie s'arrête au 5 mai 2031 ; la séance la plus récente disponible "
        "date du 9 juin 2031."
    )


def test_chronology_message_up_to_the_last_session_names_every_commune():
    entrees = [_entree("p1", dt.date(2031, 6, 9)), _entree("p1", dt.date(2031, 6, 9))]
    message = message_chronologie(entrees, COUVERTURE, ["autreville", "fictiville"])
    assert message.startswith(
        "J'ai trouvé 1 point des conseils communaux d'Autreville et Fictiville sur ce sujet"
    )
    assert "s'arrête" not in message

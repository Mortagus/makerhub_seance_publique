"""Templates of the citizen-facing messages, and the LLM layer schema."""

import datetime as dt

import pytest
from agent_fictif import COUVERTURE, ORIENTATION

from seance_publique.reponses import (
    ADAPTATEUR_LLM,
    PointConsulte,
    date_fr,
    refus,
    resume_couverture,
    schema_reponse_llm,
)


def test_french_dates():
    assert date_fr(dt.date(2031, 3, 1)) == "1er mars 2031"
    assert date_fr(dt.date(2031, 12, 25)) == "25 décembre 2031"


def test_coverage_summary_per_commune():
    assert resume_couverture(COUVERTURE, ["autreville"]) == (
        "conseil communal de Autreville (1 séance, du 5 mai 2031 au 5 mai 2031)"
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


def test_orientation_suffix_is_sourced_and_dated():
    r = refus("non_couvert", couverture="X", orientation=ORIENTATION[0])
    assert "Source : https://example.org/transport-scolaire, consultée le 15 janvier 2031." in (
        r.message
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

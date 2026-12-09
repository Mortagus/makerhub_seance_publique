"""Commune detection (§5 bis), the timeline tool and the orientation table."""

import datetime as dt
import json

import pytest
from agent_fictif import (
    AUJOURD_HUI,
    CORPUS,
    COUVERTURE,
    ECOLE_SUBSIDE,
    GARDERIES,
    ORIENTATION,
    FauxRecherche,
)

from seance_publique.agent.client import AppelOutil
from seance_publique.agent.commune import detecter_communes
from seance_publique.agent.outils import MAX_POINTS_CHRONOLOGIE, Outils
from seance_publique.corpus import Couverture, CouvertureCommune
from seance_publique.orientation import charger_orientation
from seance_publique.recherche import Fragment


def commune(slug: str, nom: str) -> CouvertureCommune:
    jour = dt.date(2031, 1, 1)
    return CouvertureCommune(
        commune=slug,
        nom=nom,
        institution=f"Conseil communal de {nom}",
        premiere_seance=jour,
        derniere_seance=jour,
        nb_seances=1,
        nb_points=1,
        seances_incompletes=[],
    )


COUVERTURE_NOMS = Couverture(
    communes=[commune("fictiville", "Fictiville"), commune("ecoville", "Écôville-sur-Mer")],
    non_couvert=[],
)


@pytest.mark.parametrize(
    ("question", "attendu"),
    [
        ("Les écoles de Fictiville ?", ["fictiville"]),
        ("les ecoles de FICTIVILLE", ["fictiville"]),
        ("Et à écôville-sur-mer ?", ["ecoville"]),
        ("Et à Ecoville-sur-Mer ?", ["ecoville"]),  # without accents
        ("Fictiville ou Écôville-sur-Mer ?", ["fictiville", "ecoville"]),
        ("Les Fictivillois et Fictivillers ?", []),  # whole words only
        ("Qu'a décidé le conseil récemment ?", []),
        ("Et à Atlantide ?", []),  # commune not covered
    ],
)
def test_covered_communes_are_found_as_whole_words(question, attendu):
    assert detecter_communes(question, COUVERTURE_NOMS) == attendu


def fragment(point_id: str, date: str, numero: int, n: int) -> Fragment:
    return Fragment(
        id=f"{point_id}#{n}",
        point_id=point_id,
        seance_id="fictiville/s",
        commune="fictiville",
        date=date,
        numero=numero,
        intitule=f"Intitulé {point_id}",
        matiere=None,
        statut="Décision",
        texte=f"fragment {n} de {point_id}",
        score=1.0,
    )


class RechercheScriptee:
    def __init__(self, fragments: list[Fragment]):
        self.fragments = fragments

    def rechercher(self, requete, k, depuis=None, jusqu_a=None, communes=None):
        return self.fragments[:k]


def executer(outils: Outils, nom: str, args: dict[str, object]) -> list[dict[str, object]]:
    res = outils.executer(AppelOutil("a", nom, args), ["fictiville"], AUJOURD_HUI.date())
    assert res.erreur is None
    return json.loads(res.contenu)


def test_timeline_keeps_the_best_fragment_of_40_points_most_recent_first():
    # 50 points, two fragments each, best first: point p0 fragment 0, p0 fragment 1, p1…
    fragments = [
        fragment(f"p{i}", f"2031-{1 + i % 12:02d}-01", i, n) for i in range(50) for n in range(2)
    ]
    outils = Outils(RechercheScriptee(fragments), COUVERTURE, {}, ORIENTATION)
    points = executer(outils, "timeline", {"topic": "écoles"})
    assert len(points) == MAX_POINTS_CHRONOLOGIE
    assert {p["point_id"] for p in points} == {f"p{i}" for i in range(40)}
    assert all(p["texte"].startswith("fragment 0 ") for p in points)
    cles = [(p["date"], p["numero"]) for p in points]
    assert cles == sorted(cles, reverse=True)


def titre(point_id: str, intitule: str, numero: int) -> Fragment:
    return fragment(point_id, "2031-01-01", numero, 0).model_copy(update={"intitule": intitule})


TITRES = [
    titre("atl", "ATL - Site de La Saline - Convention", 3),
    titre("academie", "Académie communale - Projet éducatif", 2),
    titre("budget", "Budget communal - Modifications n°1", 1),
]


def test_timeline_marks_the_points_whose_title_touches_a_family_of_the_subject():
    # A plain boolean: a family name ("out-of-school care") let the LLM
    # argue the point away from "schools" (S01, 9 Dec. 2026).
    outils = Outils(RechercheScriptee(TITRES), COUVERTURE, {}, ORIENTATION)
    points = executer(outils, "timeline", {"topic": "écoles communales"})
    assert {p["point_id"]: p["on_topic"] for p in points} == {
        "atl": True,
        "academie": True,
        "budget": False,
    }


def test_timeline_has_no_mark_when_the_subject_has_no_family():
    outils = Outils(RechercheScriptee(TITRES), COUVERTURE, {}, ORIENTATION)
    points = executer(outils, "timeline", {"topic": "voirie"})
    assert all("on_topic" not in p for p in points)


def test_timeline_has_no_mark_when_the_subject_is_narrower_than_its_family():
    outils = Outils(RechercheScriptee(TITRES), COUVERTURE, {}, ORIENTATION)
    res = outils.executer(
        AppelOutil(id="t", nom="timeline", arguments={"topic": "travaux dans les écoles"}),
        ["fictiville"],
        dt.date(2031, 12, 1),
    )
    assert all("on_topic" not in p for p in json.loads(res.contenu))
    assert res.points_marques == [] and res.familles == []


def test_timeline_reports_the_families_it_activated_and_accepts_commune_names():
    outils = Outils(RechercheScriptee(TITRES), COUVERTURE, {}, ORIENTATION)
    res = outils.executer(
        AppelOutil(id="t", nom="timeline", arguments={"topic": "écoles communales de Fictiville"}),
        ["fictiville"],
        dt.date(2031, 12, 1),
    )
    assert res.familles == ["communal schools", "arts academy", "out-of-school care"]


def test_search_passages_has_no_mark():
    outils = Outils(RechercheScriptee(TITRES), COUVERTURE, {}, ORIENTATION)
    passages = executer(outils, "search_passages", {"query": "écoles communales"})
    assert all("on_topic" not in p for p in passages)


def test_search_passes_dates_and_the_commune_of_the_code():
    recherche = FauxRecherche()
    outils = Outils(recherche, COUVERTURE, CORPUS.matieres_par_commune(), ORIENTATION)
    passages = executer(
        outils,
        "search_passages",
        {"query": "garderies", "date_from": "2031-06-01", "date_to": "2031-06-30"},
    )
    assert [p["point_id"] for p in passages] == [GARDERIES.id]
    assert recherche.appels[0] == {
        "requete": "garderies",
        "k": 8,
        "depuis": "2031-06-01",
        "jusqu_a": "2031-06-30",
        "communes": ["fictiville"],
    }


def test_orientation_table_is_validated_and_ids_are_unique(tmp_path):
    ligne = ORIENTATION[0].model_dump(mode="json")
    chemin = tmp_path / "orientation.json"
    chemin.write_text(json.dumps([ligne]), encoding="utf-8")
    assert charger_orientation(chemin) == ORIENTATION
    chemin.write_text(json.dumps([ligne, ligne]), encoding="utf-8")
    with pytest.raises(ValueError, match="double"):
        charger_orientation(chemin)
    chemin.write_text(json.dumps([{**ligne, "niveau": "galaxie"}]), encoding="utf-8")
    with pytest.raises(ValueError):
        charger_orientation(chemin)


def test_coverage_lists_every_commune_but_only_the_subjects_of_the_selected_one():
    outils = Outils(FauxRecherche(), COUVERTURE, CORPUS.matieres_par_commune(), ORIENTATION)
    res = outils.executer(AppelOutil("a", "coverage", {}), ["autreville"], AUJOURD_HUI.date())
    donnees = json.loads(res.contenu)
    assert [c["commune"] for c in donnees["covered"]] == ["autreville", "fictiville"]
    assert donnees["subjects"] == {"autreville": ["Enseignement"]}


def test_the_llm_sees_short_aliases_and_the_trace_keeps_the_point_ids():
    outils = Outils(FauxRecherche(), COUVERTURE, {}, ORIENTATION, alias=CORPUS.alias_des_points())
    res = outils.executer(
        AppelOutil("a", "timeline", {"topic": "écoles communales"}),
        ["fictiville"],
        AUJOURD_HUI.date(),
    )
    assert [p["point_id"] for p in json.loads(res.contenu)] == [
        "fictiville-2031-06-09-1",
        "fictiville-2031-03-03-1",
    ]
    assert res.point_ids == [GARDERIES.id, ECOLE_SUBSIDE.id]
    assert [f.point_id for f in res.points_marques] == [GARDERIES.id, ECOLE_SUBSIDE.id]


def test_a_point_without_alias_keeps_its_id():
    # Trap points of the evaluation are not in the corpus.
    outils = Outils(
        RechercheScriptee([fragment("fictif/decisions/piege", "2031-01-01", 1, 0)]),
        COUVERTURE,
        {},
        ORIENTATION,
        alias=CORPUS.alias_des_points(),
    )
    passages = executer(outils, "search_passages", {"query": "piège"})
    assert [p["point_id"] for p in passages] == ["fictif/decisions/piege"]

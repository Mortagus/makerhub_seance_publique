import datetime as dt
from pathlib import Path

import pytest
from agent_fictif import CLASSE_AUTRE, ECOLE_SUBSIDE
from agent_fictif import CORPUS as CORPUS_FICTIF
from pages_fictives import page_point

from seance_publique.corpus import (
    AliasEnDouble,
    Corpus,
    Point,
    calculer_couverture,
    charger_corpus,
    charger_non_couvert,
    de_nom,
    matieres_par_frequence,
)
from seance_publique.ingestion import ingerer_commune

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def processed(tmp_path):
    raw = tmp_path / "raw" / "fictiville"
    for seance, titre, slugs, annonces in [
        ("3-mars-2031-19-30", "3 mars 2031 (19:30)", ["a", "b"], 2),
        ("7-avril-2031-19-30", "7 avril 2031 (19:30)", ["c"], 3),
    ]:
        (raw / seance).mkdir(parents=True)
        for i, slug in enumerate(slugs, 1):
            html = page_point(
                seance=seance, slug=slug, titre_seance=titre, numero=str(i), annonces=annonces
            )
            (raw / seance / f"{slug}.html").write_text(html, encoding="utf-8")
    out = tmp_path / "processed"
    ingerer_commune(raw, out / "fictiville", dt.datetime(2031, 4, 1, tzinfo=dt.UTC))
    return out


def test_corpus_round_trips_through_jsonl(processed):
    corpus = charger_corpus(processed)
    assert len(corpus.seances) == 2 and len(corpus.points) == 3
    p = corpus.points["fictiville/decisions/3-mars-2031-19-30/b"]
    assert corpus.seance_de(p).date == dt.date(2031, 3, 3)
    assert [x.numero for x in corpus.points_de("fictiville/3-mars-2031-19-30")] == [1, 2]
    assert p.texte == "\n\n".join(p.paragraphes)
    assert corpus.matieres() == ["Jeunesse"]


def test_coverage_register(processed):
    couverture = calculer_couverture(charger_corpus(processed), [])
    (c,) = couverture.communes
    assert c.institution == "Conseil communal de Fictiville"
    assert (c.premiere_seance, c.derniere_seance) == (dt.date(2031, 3, 3), dt.date(2031, 4, 7))
    assert (c.nb_seances, c.nb_points) == (2, 3)
    assert c.seances_incompletes == ["fictiville/7-avril-2031-19-30"]


def test_versioned_not_covered_list_is_valid():
    entries = charger_non_couvert(REPO / "data" / "non_couvert.json")
    ids = [e.id for e in entries]
    assert len(ids) == len(set(ids))
    assert {"college", "cpas", "autres_niveaux"} <= set(ids)


def test_subjects_are_sorted_by_frequency_then_alphabetically():
    corpus = Corpus(
        seances={},
        points={
            str(i): Point(
                id=str(i), seance_id="s", numero=i, intitule="x", matiere=m, paragraphes=[], url="u"
            )
            for i, m in enumerate(
                ["Travaux", "Sport", "Travaux", "Culture", None, "Sport", "Travaux"]
            )
        },
    )
    assert matieres_par_frequence(corpus.points.values()) == ["Travaux", "Sport", "Culture"]


def test_subjects_are_grouped_by_commune():
    assert CORPUS_FICTIF.matieres_par_commune() == {
        "fictiville": ["Enseignement", "Sport", "Travaux"],
        "autreville": ["Enseignement"],
    }


@pytest.mark.parametrize(
    ("nom", "attendu"),
    [
        ("Hannut", "de Hannut"),  # aspirated h
        ("Hélécine", "d'Hélécine"),  # mute h
        ("Autreville", "d'Autreville"),
        ("Écaussinnes", "d'Écaussinnes"),
        ("Wasseiges", "de Wasseiges"),
    ],
)
def test_preposition_before_a_commune_name(nom, attendu):
    assert de_nom(nom) == attendu


# --- Short aliases of the points for the LLM (D8, .scratch/rappel-s01) ---


def test_alias_of_a_point_is_its_commune_date_and_number():
    alias = CORPUS_FICTIF.alias_des_points()
    assert alias[ECOLE_SUBSIDE.id] == "fictiville-2031-03-03-1"
    assert alias[CLASSE_AUTRE.id] == "autreville-2031-05-05-1"
    assert len(set(alias.values())) == len(alias) == len(CORPUS_FICTIF.points)


def test_two_points_sharing_an_alias_fail_loudly():
    double = ECOLE_SUBSIDE.model_copy(update={"id": ECOLE_SUBSIDE.id + "-bis"})
    corpus = Corpus(
        seances=CORPUS_FICTIF.seances, points={**CORPUS_FICTIF.points, double.id: double}
    )
    with pytest.raises(AliasEnDouble, match="fictiville-2031-03-03-1"):
        corpus.alias_des_points()


def test_loading_a_corpus_where_two_points_share_an_alias_fails(processed):
    fichier = processed / "fictiville" / "points.jsonl"
    point = Point.model_validate_json(fichier.read_text(encoding="utf-8").splitlines()[0])
    with fichier.open("a", encoding="utf-8") as f:
        f.write(point.model_copy(update={"id": point.id + "-bis"}).model_dump_json() + "\n")
    with pytest.raises(AliasEnDouble):
        charger_corpus(processed)

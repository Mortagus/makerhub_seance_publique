import datetime as dt
import json
import zlib

import numpy as np
import pytest
from numpy.typing import NDArray

from seance_publique import recherche
from seance_publique.cli import main
from seance_publique.corpus import Corpus, Point, Seance, ecrire_jsonl
from seance_publique.couts import LigneIndexation, ajouter_au_journal
from seance_publique.recherche import IndexIncompatible, Recherche, construire_index
from seance_publique.recherche.decoupage import decouper
from seance_publique.recherche.expansion import (
    ACADEMIE,
    ACCUEIL_TEMPS_LIBRE,
    ECOLES_COMMUNALES,
    Famille,
    etendre,
    familles_du_sujet,
    familles_touchees,
    sans_accents,
)


class FauxEncodeur:
    """Bag of words hashed into 256 dimensions: same words, close vectors."""

    def __init__(self, nom: str = "faux-encodeur"):
        self._nom = nom

    @property
    def nom(self) -> str:
        return self._nom

    @property
    def appareil(self) -> str:
        return "cpu"

    def _vecteur(self, texte: str) -> NDArray[np.float32]:
        v = np.zeros(256, dtype=np.float32)
        for mot in sans_accents(texte).split():
            v[zlib.crc32(mot.encode()) % 256] += 1
        return v / (np.linalg.norm(v) or 1)

    def encoder_documents(self, textes: list[str]) -> NDArray[np.float32]:
        return np.stack([self._vecteur(t) for t in textes])

    def encoder_requete(self, texte: str) -> NDArray[np.float32]:
        return self._vecteur(texte)


def mots(n: int, mot: str = "mot") -> str:
    return " ".join([mot] * n)


def point(slug: str, seance: Seance, numero: int, intitule: str, paragraphes: list[str]) -> Point:
    pid = f"fictiville/decisions/{seance.id.split('/')[1]}/{slug}"
    return Point(
        id=pid,
        seance_id=seance.id,
        numero=numero,
        intitule=intitule,
        matiere="Sport",
        paragraphes=paragraphes,
        url=f"https://www.deliberations.be/{pid}",
    )


def seance(slug: str, jour: dt.date, statut: str = "Décision") -> Seance:
    return Seance.model_validate(
        {
            "id": f"fictiville/{slug}",
            "commune": "fictiville",
            "date": jour,
            "heure": dt.time(19, 30),
            "statut": statut,
            "nb_points_annonces": 2,
            "url": f"https://www.deliberations.be/fictiville/decisions/{slug}",
        }
    )


@pytest.fixture
def corpus() -> Corpus:
    mars = seance("3-mars-2031-19-30", dt.date(2031, 3, 3))
    juin = seance("9-juin-2031-19-30", dt.date(2031, 6, 9), "Projet de décision")
    points = [
        point(
            "piscine",
            mars,
            1,
            "Piscine communale - Tarifs",
            ["Les tarifs de la piscine changent.", "Vu le Code ;"],
        ),
        point("voirie", mars, 2, "Voirie - Réfection", ["Réfection de la rue du Moulin."]),
        point(
            "piscine-bis",
            juin,
            1,
            "Piscine communale - Horaires",
            ["Nouveaux horaires de la piscine."],
        ),
        point("information-s", juin, 2, "Information(s)", []),
    ]
    return Corpus(seances={s.id: s for s in (mars, juin)}, points={p.id: p for p in points})


# --- Chunking ---


def test_paragraphs_are_grouped_up_to_300_words_and_never_split(corpus):
    p = point(
        "long",
        next(iter(corpus.seances.values())),
        9,
        "Titre",
        [mots(100), mots(150), mots(100), mots(10), mots(500)],
    )
    fragments = decouper(p)
    assert [len(f.texte.split()) for f in fragments] == [250, 110, 500]
    assert [f.id for f in fragments] == [f"{p.id}#0", f"{p.id}#1", f"{p.id}#2"]
    assert fragments[0].texte == mots(100) + "\n" + mots(150)


def test_title_is_encoded_in_front_but_not_stored_in_the_text(corpus):
    p = corpus.points["fictiville/decisions/3-mars-2031-19-30/piscine"]
    (f,) = decouper(p)
    assert f.texte == "Les tarifs de la piscine changent.\nVu le Code ;"
    assert f.texte_a_encoder(p.intitule) == "Piscine communale - Tarifs\n" + f.texte


def test_point_without_text_keeps_one_fragment_for_its_title(corpus):
    p = corpus.points["fictiville/decisions/9-juin-2031-19-30/information-s"]
    (f,) = decouper(p)
    assert f.texte == "" and f.texte_a_encoder(p.intitule) == "Information(s)"


# --- Query expansion ---


@pytest.mark.parametrize(
    "requete",
    ["écoles communales", "Ecole de Merdorp", "enseignement", "rentrée scolaire", "les écoliers"],
)
def test_school_queries_also_bring_out_childcare(requete):
    etendue = etendre(requete)
    assert etendue.startswith(requete + " ")
    assert "accueil temps libre ATL" in etendue and "académie" in etendue


def test_childcare_query_gets_childcare_terms_only():
    assert etendre("garderies") == "garderies accueil temps libre ATL extrascolaire garderies"


@pytest.mark.parametrize(
    "requete", ["voirie", "atlas des chemins vicinaux", "projets écologiques", "Écolo"]
)
def test_other_queries_are_unchanged(requete):
    assert etendre(requete) == requete


# --- Subject families (marks in the timeline result) ---


def noms(familles: list[Famille]) -> list[str]:
    return [f.nom for f in familles]


def test_school_subject_activates_the_three_families():
    assert noms(familles_du_sujet("écoles communales")) == [
        ECOLES_COMMUNALES.nom,
        ACADEMIE.nom,
        ACCUEIL_TEMPS_LIBRE.nom,
    ]


def test_childcare_subject_activates_its_family_only():
    assert noms(familles_du_sujet("garderies")) == [ACCUEIL_TEMPS_LIBRE.nom]


def test_subject_activating_two_entries_lists_each_family_once():
    assert noms(familles_du_sujet("écoles et garderies")) == [
        ECOLES_COMMUNALES.nom,
        ACADEMIE.nom,
        ACCUEIL_TEMPS_LIBRE.nom,
    ]


@pytest.mark.parametrize("sujet", ["voirie", "projets écologiques", "Écolo"])
def test_other_subjects_activate_no_family(sujet):
    assert familles_du_sujet(sujet) == []


# A family is activated only when the subject is the family as a whole: a
# narrower subject (one school, works in schools) gets no imposed list
# (I1 and I3 of the campaign 2026-12-09-120946 got 25 to 30 entries).
COMMUNES = ["Hannut", "Hélécine"]


@pytest.mark.parametrize(
    "sujet",
    [
        "écoles communales",
        "écoles",
        "les écoles communales de Hannut",
        "décisions sur les écoles 2026",
        "écoles communales récemment",
        # Subjects seen in the campaigns (2026-12-09-135330, P01 #4).
        "écoles, enseignement, établissements scolaires",
        "écoles et enseignement communal",
        "décisions du conseil communal sur les écoles",
        "implantations scolaires",
        "dernières décisions écoles",
        "enseignement communal",
        "Écoles communales d'Hélécine",
        "écoles communales enseignement fondamental académie ATL garderies",
    ],
)
def test_subject_made_of_family_words_activates_the_school_families(sujet):
    assert noms(familles_du_sujet(sujet, COMMUNES)) == [
        ECOLES_COMMUNALES.nom,
        ACADEMIE.nom,
        ACCUEIL_TEMPS_LIBRE.nom,
    ]


@pytest.mark.parametrize("sujet", ["garderies", "accueil temps libre", "l'ATL"])
def test_childcare_subject_still_activates_its_family(sujet):
    assert noms(familles_du_sujet(sujet, COMMUNES)) == [ACCUEIL_TEMPS_LIBRE.nom]


@pytest.mark.parametrize(
    "sujet",
    [
        "école de Thisnes",
        "travaux dans les écoles",
        "encadrement pédagogique enseignement",
        "transport scolaire",
        "cantine scolaire",
        "établissement scolaire de l'Athénée",
    ],
)
def test_narrower_subject_activates_no_family(sujet):
    assert familles_du_sujet(sujet, COMMUNES) == []


def test_commune_names_count_as_family_words_only_when_given():
    assert familles_du_sujet("écoles de Hannut") == []


@pytest.mark.parametrize(
    ("intitule", "attendu"),
    [
        (
            'ATL - Site de "La Saline" - Mise à disposition de locaux',
            [ACCUEIL_TEMPS_LIBRE],
        ),
        ("Accueil Temps Libre - Représentation communale au sein de la CCA", [ACCUEIL_TEMPS_LIBRE]),
        (
            "Enseignement - Organisation de l'année scolaire 2025-2026 sur base du décret",
            [ECOLES_COMMUNALES],
        ),
        (
            "Déclaration des emplois vacants pour l'année scolaire 2026-2027",
            [ECOLES_COMMUNALES],
        ),
        ("Représentation communale au sein de la COPALOC", [ECOLES_COMMUNALES]),
        ("Rénovations - Travaux divers dans les écoles communales", [ECOLES_COMMUNALES]),
        ('Académie "Julien Gerstmans" - Projet pédagogique et artistique', [ACADEMIE]),
        (
            "Enseignement secondaire artistique à horaire réduit - Déclaration de vacance",
            [ECOLES_COMMUNALES, ACADEMIE],
        ),
        ("Budget communal pour l'exercice 2026 - Modifications n°2", []),
        # A school, but not a communal one: "scolaire" alone is not enough.
        ("Octroi d'une subvention à l'établissement scolaire de l'Athénée royal", []),
        ("Projets écologiques - Approbation", []),
    ],
)
def test_families_are_found_in_the_title(intitule, attendu):
    tous = [ECOLES_COMMUNALES, ACADEMIE, ACCUEIL_TEMPS_LIBRE]
    assert familles_touchees(intitule, tous) == noms(attendu)


def test_only_the_families_of_the_subject_are_looked_for():
    assert familles_touchees("ATL - Site de La Saline", [ACADEMIE]) == []


# --- Index and search ---


def test_warm_up_runs_one_search_before_any_question(corpus, tmp_path):
    construire_index(corpus, FauxEncodeur(), tmp_path)
    encodeur = FauxEncodeur()
    requetes = []
    encodeur.encoder_requete = lambda texte: requetes.append(texte) or encodeur._vecteur(texte)
    recherche = Recherche(corpus, encodeur, tmp_path)
    assert requetes == []  # opening the index does not load the model
    recherche.prechauffer()
    assert len(requetes) == 1
    assert len(recherche.rechercher("piscine", k=2)) == 2


def test_search_returns_closest_fragments_with_citation_fields(corpus, tmp_path):
    stats = construire_index(corpus, FauxEncodeur(), tmp_path)
    assert stats.fragments == 4
    resultats = Recherche(corpus, FauxEncodeur(), tmp_path).rechercher("tarifs de la piscine", k=2)
    assert [r.point_id.rsplit("/", 1)[1] for r in resultats] == ["piscine", "piscine-bis"]
    r = resultats[0]
    assert (r.id, r.seance_id, r.date, r.numero) == (
        "fictiville/decisions/3-mars-2031-19-30/piscine#0",
        "fictiville/3-mars-2031-19-30",
        "2031-03-03",
        1,
    )
    assert (r.intitule, r.matiere, r.statut) == ("Piscine communale - Tarifs", "Sport", "Décision")
    assert r.texte == "Les tarifs de la piscine changent.\nVu le Code ;"
    assert resultats[0].score >= resultats[1].score


def test_date_bounds_are_inclusive(corpus, tmp_path):
    construire_index(corpus, FauxEncodeur(), tmp_path)
    r = Recherche(corpus, FauxEncodeur(), tmp_path)
    assert {f.date for f in r.rechercher("piscine", k=10, depuis="2031-06-09")} == {"2031-06-09"}
    assert {f.date for f in r.rechercher("piscine", k=10, jusqu_a="2031-03-03")} == {"2031-03-03"}
    assert r.rechercher("piscine", k=10, depuis="2031-04-01", jusqu_a="2031-05-01") == []
    both = r.rechercher("piscine", k=10, depuis="2031-03-03", jusqu_a="2031-06-09")
    assert len(both) == 4


def test_commune_filter_keeps_only_those_communes(corpus, tmp_path):
    autre = Seance.model_validate(
        {
            **next(iter(corpus.seances.values())).model_dump(),
            "id": "autreville/3-mars-2031-19-30",
            "commune": "autreville",
        }
    )
    p = Point(
        id="autreville/decisions/3-mars-2031-19-30/piscine",
        seance_id=autre.id,
        numero=1,
        intitule="Piscine communale - Tarifs",
        paragraphes=["Les tarifs de la piscine changent."],
        url="https://www.deliberations.be/autreville/decisions/3-mars-2031-19-30/piscine",
    )
    deux = Corpus(seances={**corpus.seances, autre.id: autre}, points={**corpus.points, p.id: p})
    construire_index(deux, FauxEncodeur(), tmp_path)
    r = Recherche(deux, FauxEncodeur(), tmp_path)
    assert {f.commune for f in r.rechercher("piscine", k=10)} == {"fictiville", "autreville"}
    assert {f.commune for f in r.rechercher("piscine", k=10, communes=["autreville"])} == {
        "autreville"
    }
    combine = r.rechercher("piscine", k=10, depuis="2031-06-01", communes=["fictiville"])
    assert {(f.commune, f.date) for f in combine} == {("fictiville", "2031-06-09")}
    assert r.rechercher("piscine", k=10, communes=[]) == []


def test_k_larger_than_the_index_returns_everything(corpus, tmp_path):
    construire_index(corpus, FauxEncodeur(), tmp_path)
    assert len(Recherche(corpus, FauxEncodeur(), tmp_path).rechercher("piscine", k=100)) == 4


def test_rebuilding_replaces_the_index(corpus, tmp_path):
    construire_index(corpus, FauxEncodeur(), tmp_path)
    construire_index(corpus, FauxEncodeur(), tmp_path)
    assert len(Recherche(corpus, FauxEncodeur(), tmp_path).rechercher("piscine", k=100)) == 4


def test_missing_index_is_refused(corpus, tmp_path):
    with pytest.raises(IndexIncompatible, match="indexer"):
        Recherche(corpus, FauxEncodeur(), tmp_path)


def test_index_built_with_another_model_is_refused(corpus, tmp_path):
    construire_index(corpus, FauxEncodeur("autre-modele"), tmp_path)
    with pytest.raises(IndexIncompatible, match="modele"):
        Recherche(corpus, FauxEncodeur(), tmp_path)


def test_index_of_another_corpus_is_refused(corpus, tmp_path):
    construire_index(corpus, FauxEncodeur(), tmp_path)
    pid = "fictiville/decisions/3-mars-2031-19-30/voirie"
    modifie = corpus.points[pid].model_copy(update={"paragraphes": ["Texte corrigé."]})
    autre = Corpus(seances=corpus.seances, points={**corpus.points, pid: modifie})
    with pytest.raises(IndexIncompatible, match="empreinte_corpus"):
        Recherche(autre, FauxEncodeur(), tmp_path)


def test_index_interrupted_while_adding_is_refused(corpus, tmp_path, monkeypatch):
    from chromadb.api.models.Collection import Collection

    ajout_reel = Collection.add
    appels = 0

    def ajout_qui_plante(self, *args, **kwargs):
        nonlocal appels
        appels += 1
        if appels == 2:
            raise KeyboardInterrupt  # the process stops between two batches
        return ajout_reel(self, *args, **kwargs)

    monkeypatch.setattr("seance_publique.recherche.index.TAILLE_LOT_AJOUT", 2)
    monkeypatch.setattr(Collection, "add", ajout_qui_plante)
    with pytest.raises(KeyboardInterrupt):
        construire_index(corpus, FauxEncodeur(), tmp_path)
    with pytest.raises(IndexIncompatible, match="incomplet"):
        Recherche(corpus, FauxEncodeur(), tmp_path)


# --- Cost log and command ---


def test_cost_log_appends_one_line_per_event(tmp_path):
    journal = tmp_path / "logs" / "couts.jsonl"
    for n in (10, 20):
        ajouter_au_journal(
            journal,
            LigneIndexation(
                horodatage=dt.datetime(2031, 4, 1, tzinfo=dt.UTC),
                modele="m",
                appareil="cpu",
                fragments=n,
                duree_s=1.5,
            ),
        )
    lignes = [json.loads(line) for line in journal.read_text().splitlines()]
    assert [(x["origine"], x["fragments"], x["cout_usd"]) for x in lignes] == [
        ("indexation", 10, 0.0),
        ("indexation", 20, 0.0),
    ]


def test_cli_indexer_builds_the_index_and_logs_it(corpus, tmp_path, monkeypatch, capsys):
    commune = tmp_path / "processed" / "fictiville"
    commune.mkdir(parents=True)
    ecrire_jsonl(commune / "seances.jsonl", list(corpus.seances.values()))
    ecrire_jsonl(commune / "points.jsonl", list(corpus.points.values()))
    monkeypatch.setattr(recherche, "EncodeurQwen", lambda appareil=None: FauxEncodeur())

    assert main(["indexer", "--data-dir", str(tmp_path)]) == 0
    assert "4 points, 4 fragments" in capsys.readouterr().out
    (ligne,) = (tmp_path / "logs" / "couts.jsonl").read_text().splitlines()
    assert json.loads(ligne)["fragments"] == 4
    assert len(Recherche(corpus, FauxEncodeur(), tmp_path / "index").rechercher("voirie", k=1)) == 1

"""A made-up world for the agent tests (Q37: fictitious points only).

Two fictitious communes, a fake search (word overlap, no index), a fictive
orientation table and a builder for an `Agent` wired to the fake LLM client.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterable, Sequence

from seance_publique.agent import Agent
from seance_publique.agent.faux_client import MODELE_FAUX, FauxClientLLM, Pas
from seance_publique.corpus import (
    Corpus,
    NonCouvert,
    Point,
    Seance,
    calculer_couverture,
)
from seance_publique.couts import JournalCouts, TarifModele, Tarifs
from seance_publique.orientation import LigneOrientation
from seance_publique.recherche import Fragment
from seance_publique.recherche.expansion import sans_accents

AUJOURD_HUI = dt.datetime(2031, 12, 1, 18, 0, tzinfo=dt.UTC)
QUESTION_SCENARIO = "Qu'a décidé le conseil récemment sur les écoles communales ?"


def _seance(commune: str, slug: str, jour: dt.date, statut: str, annonces: int) -> Seance:
    return Seance.model_validate(
        {
            "id": f"{commune}/{slug}",
            "commune": commune,
            "date": jour,
            "heure": dt.time(19, 30),
            "statut": statut,
            "nb_points_annonces": annonces,
            "url": f"https://www.deliberations.be/{commune}/decisions/{slug}",
        }
    )


def _point(
    seance: Seance, slug: str, numero: int, intitule: str, matiere: str, *paragraphes: str
) -> Point:
    pid = f"{seance.commune}/decisions/{seance.id.split('/')[1]}/{slug}"
    return Point(
        id=pid,
        seance_id=seance.id,
        numero=numero,
        intitule=intitule,
        matiere=matiere,
        paragraphes=list(paragraphes),
        url=f"https://www.deliberations.be/{pid}",
    )


MARS = _seance("fictiville", "3-mars-2031-19-30", dt.date(2031, 3, 3), "Décision", 3)
JUIN = _seance("fictiville", "9-juin-2031-19-30", dt.date(2031, 6, 9), "Projet de décision", 2)
MAI_AUTRE = _seance("autreville", "5-mai-2031-20-00", dt.date(2031, 5, 5), "Décision", 1)

ECOLE_SUBSIDE = _point(
    MARS,
    "ecoles-communales-subside",
    1,
    "Écoles communales - Subside",
    "Enseignement",
    "Le conseil octroie un subside de 2 000 euros à l’école communale de Fictiville.",
    "Article 2 : la présente délibération est transmise au directeur financier.",
)
VOIRIE = _point(
    MARS,
    "voirie-refection",
    2,
    "Voirie - Réfection",
    "Travaux",
    "Le conseil approuve la réfection de la rue du Moulin.",
)
GARDERIES = _point(
    JUIN,
    "accueil-extrascolaire-garderies",
    1,
    "Accueil extrascolaire - Garderies des écoles",
    "Enseignement",
    "Le conseil fixe le tarif des garderies des écoles à 1 euro par heure.",
)
PISCINE = _point(
    JUIN,
    "piscine-tarifs",
    2,
    "Piscine communale - Tarifs",
    "Sport",
    "Le conseil fixe les tarifs de la piscine pour la saison.",
)
CLASSE_AUTRE = _point(
    MAI_AUTRE,
    "ecole-classe",
    1,
    "École communale - Classe",
    "Enseignement",
    "Le conseil d'Autreville ouvre une classe dans son école.",
)

CORPUS = Corpus(
    seances={s.id: s for s in (MARS, JUIN, MAI_AUTRE)},
    points={p.id: p for p in (ECOLE_SUBSIDE, VOIRIE, GARDERIES, PISCINE, CLASSE_AUTRE)},
)
NON_COUVERT = [NonCouvert(id="cpas", libelle="Conseil de l'action sociale du CPAS")]
COUVERTURE = calculer_couverture(CORPUS, NON_COUVERT)

ORIENTATION = [
    LigneOrientation(
        id="transport_scolaire",
        sujet="Transport scolaire",
        exemples=["bus scolaire"],
        niveau="région",
        organisme="Service fictif du transport scolaire",
        source_url="https://example.org/transport-scolaire",
        consulte_le=dt.date(2031, 1, 15),
    )
]

TARIFS = Tarifs(
    date_releve=dt.date(2031, 1, 1),
    modeles={
        MODELE_FAUX: TarifModele(entree=1.0, sortie=5.0, ecriture_cache=1.25, lecture_cache=0.1)
    },
)
# USAGE_FAUX (1 000 in, 200 out) costs 0.001 + 0.001 = 0.002 $ per call.
COUT_APPEL = 0.002


class FauxRecherche:
    """Points sharing a word with the query, most shared words first."""

    def __init__(self, corpus: Corpus = CORPUS):
        self._corpus = corpus
        self.appels: list[dict[str, object]] = []

    def rechercher(
        self,
        requete: str,
        k: int,
        depuis: str | None = None,
        jusqu_a: str | None = None,
        communes: Sequence[str] | None = None,
    ) -> list[Fragment]:
        self.appels.append(
            {"requete": requete, "k": k, "depuis": depuis, "jusqu_a": jusqu_a, "communes": communes}
        )
        mots = {m for m in sans_accents(requete).split() if len(m) > 3}
        trouves = []
        for p in self._corpus.points.values():
            s = self._corpus.seance_de(p)
            if communes is not None and s.commune not in communes:
                continue
            if (depuis and s.date.isoformat() < depuis) or (
                jusqu_a and s.date.isoformat() > jusqu_a
            ):
                continue
            communs = mots & set(sans_accents(p.intitule + " " + p.texte).split())
            if communs:
                trouves.append((len(communs), p, s))
        trouves.sort(key=lambda t: -t[0])
        return [
            Fragment(
                id=f"{p.id}#0",
                point_id=p.id,
                seance_id=s.id,
                commune=s.commune,
                date=s.date.isoformat(),
                numero=p.numero,
                intitule=p.intitule,
                matiere=p.matiere,
                statut=s.statut,
                texte="\n".join(p.paragraphes),
                score=n / 10,
            )
            for n, p, s in trouves[:k]
        ]


def fabriquer(
    script: Iterable[Pas],
    *,
    plafond_usd: float = 20.0,
    recherche: FauxRecherche | None = None,
    **kwargs: object,
) -> tuple[Agent, FauxClientLLM, JournalCouts, FauxRecherche]:
    client = FauxClientLLM(script)
    journal = JournalCouts(None, plafond_usd)
    recherche = recherche or FauxRecherche()
    agent = Agent(
        client=client,
        corpus=CORPUS,
        couverture=COUVERTURE,
        recherche=recherche,
        orientation=ORIENTATION,
        journal=journal,
        tarifs=TARIFS,
        modele=MODELE_FAUX,
        horloge=lambda: AUJOURD_HUI,
        **kwargs,  # type: ignore[arg-type]
    )
    return agent, client, journal, recherche


ALIAS = CORPUS.alias_des_points()


def alias(point: Point) -> str:
    """What the LLM sees and copies instead of the point id (D8)."""
    return ALIAS[point.id]


def source(point: Point, passage: str) -> dict[str, str]:
    return {"point_id": alias(point), "passage": passage}


def affirmation(texte: str, *sources: dict[str, str]) -> dict[str, object]:
    return {"texte": texte, "sources": list(sources)}


def _point_de(entree: dict[str, object]) -> str:
    sources = entree.get("sources") or []
    assert isinstance(sources, list)
    return str(sources[0]["point_id"]) if sources else ""


def chronologie(*entrees: dict[str, object], pas_en_francais: bool = False) -> dict[str, object]:
    return {
        "type": "chronologie",
        # Every entry needs its short label and its point: defaults unless the
        # test sets them (the point of the first source).
        "entrees": [{"titre": "Titre court", "point_id": _point_de(e), **e} for e in entrees],
        "question_pas_en_francais": pas_en_francais,
    }


def reponse_courte(*affirmations: dict[str, object]) -> dict[str, object]:
    return {
        "type": "reponse_courte",
        "affirmations": list(affirmations),
        "question_pas_en_francais": False,
    }


def refus_llm(
    motif: str, orientation_id: str | None = None, sujet: str | None = None
) -> dict[str, object]:
    return {
        "type": "refus",
        "motif": motif,
        "orientation_id": orientation_id,
        "sujet": sujet,
        "question_pas_en_francais": False,
    }


def aide_llm(*themes: str) -> dict[str, object]:
    return {
        "type": "aide_reformuler",
        "themes_proposes": list(themes),
        "question_pas_en_francais": False,
    }

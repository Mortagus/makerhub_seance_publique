"""Hand-written query expansion: pattern -> terms appended to the query.

Decisive in the prototype: citizens say « école », the council writes
« accueil temps libre » or « ATL ». ⚠️ Written knowing the reference list of
the jury scenario: overfitting is watched by the test set (other subjects).
Patterns are matched without accents or case (« ecole » finds « école »).

The same triggers activate subject families: the timeline tool marks each
point with the families its title touches, so that the LLM copies a mark of
the code instead of judging relevance itself (option B, `.scratch/rappel-s01`).
⚠️ Title patterns were written knowing the reference lists of S01 and T04.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Collection
from dataclasses import dataclass

# « ecol » followed by e or i: école(s), écolier(s), écolière(s),
# but not écologie, écologique or Écolo.
SUJET_ECOLE = re.compile(r"\becol[ei]|enseignement|scolaire")
SUJET_ACCUEIL = re.compile(r"\batl\b|accueil temps libre|extrascolaire|garderie")

EXPANSION: list[tuple[re.Pattern[str], str]] = [
    (
        SUJET_ECOLE,
        (
            "école enseignement fondamental maternel primaire scolaire académie "
            "accueil temps libre ATL extrascolaire garderies"
        ),
    ),
    (SUJET_ACCUEIL, "accueil temps libre ATL extrascolaire garderies"),
]


@dataclass(frozen=True)
class Famille:
    """A family of a subject, found in the title of a point (without accents)."""

    nom: str  # label shown to the LLM in the tool result
    motif_intitule: re.Pattern[str]


ECOLES_COMMUNALES = Famille(
    "communal schools",
    # Not "scolaire" alone: « établissement scolaire de l'Athénée » is not communal.
    re.compile(
        r"^enseignement|enseignement fondamental|\becol[ei]|maternel|primaire|copaloc"
        r"|\bclasses\b|annee scolaire"
    ),
)
ACADEMIE = Famille("arts academy", re.compile(r"academie|artistique a horaire reduit"))
ACCUEIL_TEMPS_LIBRE = Famille("out-of-school care", SUJET_ACCUEIL)

FAMILLES: list[tuple[re.Pattern[str], list[Famille]]] = [
    (SUJET_ECOLE, [ECOLES_COMMUNALES, ACADEMIE, ACCUEIL_TEMPS_LIBRE]),
    (SUJET_ACCUEIL, [ACCUEIL_TEMPS_LIBRE]),
]


def sans_accents(texte: str) -> str:
    decompose = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def etendre(requete: str) -> str:
    cle = sans_accents(requete)
    ajouts = [termes for motif, termes in EXPANSION if motif.search(cle)]
    return " ".join([requete, *ajouts])


# Words a subject may hold and still be « the family as a whole »: the
# vocabulary of the families, generic words and stop words. Any other word
# (« Thisnes », « travaux », « transport ») makes the subject narrower than the
# family, and nothing is imposed (Benj, 9 Dec. 2026: I1 « école de Thisnes »
# and I3 « travaux dans les écoles » got the 25 to 30 school points).
MOT_DE_FAMILLE = re.compile(
    r"ecol[ei]\w*|enseignements?|scolaires?|fondamenta(?:l|le|les|ux)|maternel(?:le)?s?"
    r"|primaires?|etablissements?|implantations?|academies?|atl|accueils?|temps|libres?|extrascolaires?|garderies?"
    r"|communa(?:l|le|les|ux)|communes?|conseils?|decisions?|recen\w*|recemment|dernier\w*|\d+"
    r"|l|d|le|la|les|de|du|des|et|en|a|au|aux|sur|dans|pour|par"
)


def familles_du_sujet(sujet: str, noms_communes: Collection[str] = ()) -> list[Famille]:
    """The families a subject activates, each once.

    Empty for an unknown subject, and for a subject narrower than its
    families: one word outside the family words, the stop words and the
    commune names (`noms_communes`) is enough.
    """
    cle = sans_accents(sujet)
    activees = [f for motif, familles in FAMILLES if motif.search(cle) for f in familles]
    communes = {mot for nom in noms_communes for mot in re.findall(r"\w+", sans_accents(nom))}
    precis = any(
        not MOT_DE_FAMILLE.fullmatch(mot) and mot not in communes for mot in re.findall(r"\w+", cle)
    )
    return [] if precis else list(dict.fromkeys(activees))


def familles_touchees(intitule: str, familles: list[Famille]) -> list[str]:
    """Names of the families (among those given) whose pattern the title matches."""
    cle = sans_accents(intitule)
    return [f.nom for f in familles if f.motif_intitule.search(cle)]

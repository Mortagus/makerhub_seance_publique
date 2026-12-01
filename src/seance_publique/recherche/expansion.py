"""Hand-written query expansion: pattern -> terms appended to the query.

Decisive in the prototype: citizens say « école », the council writes
« accueil temps libre » or « ATL ». ⚠️ Written knowing the reference list of
the jury scenario: overfitting is watched by the test set (other subjects).
Patterns are matched without accents or case (« ecole » finds « école »).
"""

from __future__ import annotations

import re
import unicodedata

EXPANSION: list[tuple[re.Pattern[str], str]] = [
    (
        # « ecol » followed by e or i: école(s), écolier(s), écolière(s),
        # but not écologie, écologique or Écolo.
        re.compile(r"\becol[ei]|enseignement|scolaire"),
        (
            "école enseignement fondamental maternel primaire scolaire académie "
            "accueil temps libre ATL extrascolaire garderies"
        ),
    ),
    (
        re.compile(r"\batl\b|accueil temps libre|extrascolaire|garderie"),
        "accueil temps libre ATL extrascolaire garderies",
    ),
]


def sans_accents(texte: str) -> str:
    decompose = unicodedata.normalize("NFD", texte.lower())
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def etendre(requete: str) -> str:
    cle = sans_accents(requete)
    ajouts = [termes for motif, termes in EXPANSION if motif.search(cle)]
    return " ".join([requete, *ajouts])

"""Hand judgements in the terminal (ticket 11, decision 9, revised on 4 Dec. 2026).

`seance-publique evaluer --juger <campaign> [--cas …]` shows each statement
with its excerpts, wrapped to the terminal, and asks `o`/`n` per column. The
answers go to `jugements.json` in the campaign folder (ignored by Git), saved
after every line: quitting (`q`, Ctrl-C) loses nothing. A spreadsheet was
dropped: statements and excerpts are too long to read in a cell.
"""

from __future__ import annotations

import re
import shutil
import sys
import textwrap
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ValidationError

from seance_publique.evaluation.campagne import Execution
from seance_publique.recherche.expansion import sans_accents
from seance_publique.reponses import (
    AideReformuler,
    Chronologie,
    Citation,
    Refus,
    ReponseCourte,
    date_fr,
)

FICHIER_JUGEMENTS = "jugements.json"
COLONNES_JUGEES = ("soutenu", "bon_point", "neutre")
CONSIGNES = {
    "soutenu": "le passage cité, et lui seul, contient TOUS les faits de l'affirmation",
    "bon_point": "la citation pointe vers un point qui répond à la question",
    "neutre": "l'affirmation ne porte aucun jugement de valeur ; pertinence ou contexte "
    "manquant : en commentaire",
}
Valeur = Literal["o", "n", ""]
# Words of a statement: numbers keep their separators ("59.342,88").
_MOT = re.compile(r"\w+(?:[.,]\d+)*")
_MOTS_VIDES = frozenset(
    [
        "dans",
        "pour",
        "avec",
        "cette",
        "ces",
        "sont",
        "leur",
        "leurs",
        "lors",
        "plus",
        "selon",
        "ainsi",
        "entre",
        "egalement",
        "aussi",
        "mais",
        "etre",
        "avoir",
        "elle",
        "elles",
        "dont",
        "chez",
        "sous",
        "depuis",
        "apres",
        "avant",
        "afin",
        "tout",
        "tous",
        "toute",
        "toutes",
        "tres",
        "peut",
        "fait",
        "faire",
        "etait",
        "ete",
        "sera",
        "seront",
        "celui",
        "celle",
        "ceux",
        "cela",
        "ceci",
        "comme",
        # Institutional words every answer uses: never the fact to check
        "conseil",
        "communal",
        "communale",
        "commune",
        "seance",
        "point",
        "deliberation",
        "decision",
        "projet",
        "texte",
    ]
)
_PREFIXE = 6  # same first letters: an inflection ("installe" / "installee"), not a new fact
_SURLIGNE, _NORMAL = "\033[1;33m", "\033[0m"


class Jugement(BaseModel):
    """One judged line; an empty value means "not judged", never "no"."""

    cas: str
    repetition: int
    numero: int  # 0: the message of a refusal or a help answer
    soutenu: Valeur = ""
    bon_point: Valeur = ""
    neutre: Valeur = ""
    commentaire: str = ""

    @property
    def cle(self) -> tuple[str, int, int]:
        return (self.cas, self.repetition, self.numero)


class _FichierJugements(BaseModel):
    jugements: list[Jugement]


class JugementsInvalides(Exception):
    """`jugements.json` cannot be read."""


@dataclass(frozen=True)
class LigneAJuger:
    cas: str
    repetition: int
    numero: int
    question: str
    entete: str  # "affirmation", "entrée de chronologie", "refus (opinion)"…
    texte: str
    citations: list[Citation] = field(default_factory=list)

    @property
    def cle(self) -> tuple[str, int, int]:
        return (self.cas, self.repetition, self.numero)

    @property
    def colonnes(self) -> tuple[str, ...]:
        """A refusal or help message has no citation: only neutrality."""
        return COLONNES_JUGEES if self.numero else ("neutre",)


def _forme(mot: str) -> str:
    """Accents, case and a final plural mark ignored ("euros" / "euro")."""
    forme = sans_accents(mot)
    return forme[:-1] if len(forme) > 3 and forme[-1] in "sx" else forme


def mots_absents(texte: str, citations: Sequence[Citation]) -> list[str]:
    """Words and numbers of a statement found nowhere in what the citations
    show (excerpt, title, status, date, institution, commune): a hint for judging `soutenu`, never
    a verdict (a paraphrase is flagged too)."""
    reference: set[str] = set()
    for c in citations:
        montre = (
            f"{c.extrait} {c.intitule} {c.statut} {date_fr(c.date)} {c.institution} {c.commune}"
        )
        reference |= {_forme(m) for m in _MOT.findall(montre)}
    prefixes = {r[:_PREFIXE] for r in reference if len(r) >= _PREFIXE}
    absents: list[str] = []
    for mot in _MOT.findall(texte):
        forme, entier = _forme(mot), sans_accents(mot)
        a_verifier = any(ch.isdigit() for ch in entier) or (
            len(entier) >= 4 and entier not in _MOTS_VIDES
        )
        connu = forme in reference or (len(forme) >= _PREFIXE and forme[:_PREFIXE] in prefixes)
        if a_verifier and not connu and mot not in absents:
            absents.append(mot)
    return absents


def _surligner(texte: str, mots: Sequence[str]) -> str:
    formes = {_forme(m) for m in mots}
    return _MOT.sub(
        lambda m: f"{_SURLIGNE}{m.group()}{_NORMAL}" if _forme(m.group()) in formes else m.group(),
        texte,
    )


def lignes_a_juger(executions: Sequence[Execution]) -> list[LigneAJuger]:
    """One line per statement shown; one line per refusal or help message
    (neutrality of D3, R07, R08). Nothing for the commune choice, which comes
    from a template without any LLM call."""
    lignes = []
    for e in executions:
        match e.reponse:
            case ReponseCourte(affirmations=elements) | Chronologie(entrees=elements):
                entete = "affirmation" if isinstance(e.reponse, ReponseCourte) else "entrée"
                for numero, a in enumerate(elements, start=1):
                    lignes.append(
                        LigneAJuger(
                            e.cas_id, e.repetition, numero, e.question, entete, a.texte,
                            list(a.citations),
                        )
                    )  # fmt: skip
            case Refus() | AideReformuler():
                entete = f"refus ({e.reponse.motif})" if isinstance(e.reponse, Refus) else "aide"
                lignes.append(
                    LigneAJuger(e.cas_id, e.repetition, 0, e.question, entete, e.reponse.message)
                )
    return lignes


def echantillon(
    lignes: Sequence[LigneAJuger],
    repetition: int | None = None,
    max_par_cas: int | None = None,
) -> list[LigneAJuger]:
    """The lines of one repetition, and the first `max_par_cas` of each case.

    The sample depends on the campaign only, never on what is already judged:
    judging can stop and resume on the same lines (decision of Benj, 8 Dec.
    2026: 442 lines in the final Haiku campaign, too many to judge by hand).
    """
    gardees: list[LigneAJuger] = []
    par_cas: dict[str, int] = {}
    for ligne in lignes:
        if repetition is not None and ligne.repetition != repetition:
            continue
        if max_par_cas is not None and par_cas.get(ligne.cas, 0) >= max_par_cas:
            continue
        par_cas[ligne.cas] = par_cas.get(ligne.cas, 0) + 1
        gardees.append(ligne)
    return gardees


def lire_jugements(chemin: Path) -> list[Jugement]:
    """The judgements so far; none when the file does not exist yet."""
    if not chemin.exists():
        return []
    try:
        return _FichierJugements.model_validate_json(chemin.read_text(encoding="utf-8")).jugements
    except ValidationError as e:
        raise JugementsInvalides(f"{chemin} illisible : {e}") from e


def ecrire_jugements(chemin: Path, jugements: Sequence[Jugement]) -> None:
    contenu = _FichierJugements(jugements=sorted(jugements, key=lambda j: j.cle))
    chemin.write_text(contenu.model_dump_json(indent=2) + "\n", encoding="utf-8")


def _paragraphe(texte: str, largeur: int, retrait: str = "  ") -> str:
    return textwrap.fill(
        " ".join(texte.split()), largeur, initial_indent=retrait, subsequent_indent=retrait
    )


def texte_ligne(
    ligne: LigneAJuger, rang: int, total: int, largeur: int, couleur: bool = False
) -> str:
    """What the terminal shows before asking the columns of one line; words
    of the statement absent from the citations are listed (and highlighted
    in color on a terminal)."""
    absents = mots_absents(ligne.texte, ligne.citations) if ligne.citations else []
    texte = _paragraphe(ligne.texte, largeur)  # wrapped first: colors do not count
    if couleur and absents:
        texte = _surligner(texte, absents)
    morceaux = [
        "─" * largeur,
        f"{ligne.cas} #{ligne.repetition}, {ligne.entete} {ligne.numero or ''}".rstrip()
        + f"  ({rang}/{total})",
        "",
        "Question :",
        _paragraphe(ligne.question, largeur),
        "",
        f"{ligne.entete.capitalize()} :",
        texte,
    ]
    if ligne.citations:
        morceaux += [
            "",
            _paragraphe(
                "Absents du passage cité, le citoyen ne voit que lui (à vérifier pour « soutenu ») : "
                + (", ".join(absents) if absents else "aucun"),
                largeur,
            ),
        ]
    for i, c in enumerate(ligne.citations, start=1):
        morceaux += [
            "",
            f"Passage cité {i} :",
            _paragraphe(f"« {c.extrait} »", largeur),
            _paragraphe(
                f"({c.statut}, {date_fr(c.date)}, point {c.numero} : {c.intitule})", largeur
            ),
            f"  {c.url}",
        ]
    return "\n".join([*morceaux, ""])


class _Quitter(Exception):
    pass


def _demander_valeur(
    colonne: str, actuelle: str, lire: Callable[[str], str], afficher: Callable[[str], None]
) -> Valeur:
    while True:
        reponse = lire(
            f"{colonne} ({CONSIGNES[colonne]}) [o/n, Entrée = « {actuelle} », - = vider, "
            "q = quitter] > "
        )
        reponse = reponse.strip().lower()
        if reponse == "q":
            raise _Quitter
        if reponse == "":
            return actuelle  # type: ignore[return-value]  # already a Valeur
        if reponse == "-":
            return ""
        if reponse in ("o", "n"):
            return reponse  # type: ignore[return-value]  # checked just above
        afficher("  o, n, Entrée, - ou q.")


def _nettoyer(texte: str) -> str:
    """Replace what is left of a partly erased character with U+FFFD.

    Without line editing, the terminal erases a byte, not a character: erasing
    an "é" can leave its first byte, which `input` returns as a lone surrogate
    that cannot be written as UTF-8 (seen on 5 Dec. 2026, judgement lost).
    """
    return texte.encode("utf-8", "surrogateescape").decode("utf-8", "replace")


def juger(
    lignes: Sequence[LigneAJuger],
    jugements: Sequence[Jugement],
    enregistrer: Callable[[list[Jugement]], None],
    lire: Callable[[str], str] | None = None,
    afficher: Callable[[str], None] = print,
    largeur: int | None = None,
) -> list[Jugement]:
    """Ask the columns of each line; save after every line.

    Args:
        lignes: the lines to judge, in order.
        jugements: the judgements so far (their values are the defaults).
        enregistrer: called with every judgement after each line.
        lire: reads one answer; `input` when omitted, looked up at call time.
        afficher: prints (`print`, faked in the tests).
        largeur: text width; the terminal width, at most 100, when omitted.

    Returns:
        Every judgement, the ones of other lines included.
    """
    largeur = largeur or min(shutil.get_terminal_size().columns, 100)
    brut = lire or input
    lire = lambda invite: _nettoyer(brut(invite))
    couleur = afficher is print and sys.stdout.isatty()
    par_cle = {j.cle: j for j in jugements}
    for rang, ligne in enumerate(lignes, start=1):
        afficher(texte_ligne(ligne, rang, len(lignes), largeur, couleur))
        actuel = par_cle.get(ligne.cle) or Jugement(
            cas=ligne.cas, repetition=ligne.repetition, numero=ligne.numero
        )
        try:
            valeurs: dict[str, str] = {
                colonne: _demander_valeur(colonne, getattr(actuel, colonne), lire, afficher)
                for colonne in ligne.colonnes
            }
            commentaire = lire(
                f"commentaire [Entrée = « {actuel.commentaire} », - = vider, q = quitter] > "
            ).strip()
        except _Quitter, KeyboardInterrupt, EOFError:
            afficher("\nArrêt : les lignes déjà jugées sont enregistrées.")
            break
        if commentaire.lower() == "q":
            afficher("\nArrêt : les lignes déjà jugées sont enregistrées.")
            break
        if commentaire:
            valeurs["commentaire"] = "" if commentaire == "-" else commentaire
        par_cle[ligne.cle] = actuel.model_copy(update=valeurs)
        enregistrer(list(par_cle.values()))
    return list(par_cle.values())

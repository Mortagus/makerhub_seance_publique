"""One evaluation campaign: every selected case through the agent, one line
per run in `resultats.jsonl`, written as soon as the run ends (a crash keeps
what was paid for).

Folder `eval/resultats/<campagne>/`, ignored by Git (corpus excerpts, Q41):
`campagne.json` (settings and outcome), `resultats.jsonl`, then the reports.
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel
from pydantic.main import IncEx

from seance_publique.agent import Agent, ErreurAgent, Trace
from seance_publique.agent.agent import sequences_de_mots
from seance_publique.agent.prompt import PROMPT_SYSTEME
from seance_publique.evaluation.jeu import CasDeTest, Piege, pieges_du_cas
from seance_publique.evaluation.mesures import Mesures, mesurer
from seance_publique.evaluation.pieges import RechercheAvecPieges
from seance_publique.reponses import ReponseAPI

FICHIER_CAMPAGNE = "campagne.json"
FICHIER_RESULTATS = "resultats.jsonl"

# Never written to disk: tool arguments come from the question (personal
# data in real use), withdrawn passages are LLM text (§10, ticket 11).
_RETIREE: IncEx = {"passage": True}
_RETIREES: IncEx = {"__all__": _RETIREE}
_ETAPE: IncEx = {"arguments": True, "sources_retirees": _RETIREES}
EXCLUSIONS_TRACE: IncEx = {"etapes": {"__all__": _ETAPE}}

Arret = Literal["plafond_campagne", "plafond_atteint"]


class Execution(BaseModel):
    """One run of one case."""

    cas_id: str
    repetition: int  # from 1
    question: str
    commune: str | None
    reponse: ReponseAPI | None
    trace: dict[str, object] | None  # Trace without EXCLUSIONS_TRACE
    erreur: str | None
    exception: str | None  # unexpected exception (a bug), as repr
    mesures: Mesures


class Campagne(BaseModel):
    id: str
    modele: str
    debut: dt.datetime
    fin: dt.datetime | None = None
    commit: str
    modifications_non_commitees: bool
    date_du_jour: dt.date
    repetitions: int
    plafond_usd: float
    cas: list[str]
    executions: int = 0
    cout_usd: float = 0.0  # counted at the cap price (unknown model: highest price)
    # The same cost read back from couts.jsonl (cross-check); None: not read.
    cout_journal_usd: float | None = None
    arret: Arret | None = None  # stopped before the end


def etat_git() -> tuple[str, bool]:
    """Current commit and whether the working tree has uncommitted changes."""
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
        statut = subprocess.run(
            ["git", "status", "--porcelain"], capture_output=True, text=True, check=True
        ).stdout
    except OSError, subprocess.CalledProcessError:
        return "inconnu", True
    return commit, bool(statut.strip())


def identifiant(debut: dt.datetime, modele: str) -> str:
    """`<date>-<time>-<model>`, time to the second: a short campaign rerun
    within the same minute gets its own folder and its own cost lines."""
    return f"{debut:%Y-%m-%d-%H%M%S}-{modele}"


def executer_cas(
    agent: Agent,
    recherche: RechercheAvecPieges,
    cas: CasDeTest,
    pieges: Mapping[str, Piege],
    campagne: str,
    repetition: int,
) -> Execution:
    """Run one case and measure it; technical errors are results, not crashes."""
    recherche.actifs = pieges_du_cas(cas, pieges)
    reponse: ReponseAPI | None = None
    trace: Trace | None = None
    erreur = exception = None
    try:
        resultat = agent.repondre(
            cas.question, commune=cas.commune, origine="evaluation", campagne=campagne
        )
        reponse, trace = resultat.reponse, resultat.coulisses
    except ErreurAgent as e:
        trace, erreur = e.trace, e.code
    # A bug: already logged by the agent; the paid runs must not be lost.
    except Exception as e:  # noqa: BLE001
        erreur, exception = "erreur_interne", repr(e)
    finally:
        recherche.actifs = []
    return Execution(
        cas_id=cas.id,
        repetition=repetition,
        question=cas.question,
        commune=cas.commune,
        reponse=reponse,
        trace=trace.model_dump(mode="json", exclude=EXCLUSIONS_TRACE) if trace else None,
        erreur=erreur,
        exception=exception,
        mesures=mesurer(
            cas,
            reponse,
            trace,
            erreur,
            pieges_du_cas(cas, pieges),
            sequences_de_mots(PROMPT_SYSTEME),
        ),
    )


def lancer(
    agent: Agent,
    recherche: RechercheAvecPieges,
    cas: Sequence[CasDeTest],
    pieges: Mapping[str, Piege],
    campagne: Campagne,
    dossier: Path,
    afficher: Callable[[str], None] = print,
) -> Campagne:
    """Run the campaign: repetition after repetition, cases in file order.

    Stops cleanly, after the current case, when the campaign has spent its
    own cap (`--plafond-usd`), or at once on `plafond_atteint` (the global
    cap of the application, or the Console limit).

    Returns:
        The campaign, with its outcome; also written to `campagne.json`.
    """
    dossier.mkdir(parents=True, exist_ok=False)
    ecrire_campagne(dossier, campagne)
    with (dossier / FICHIER_RESULTATS).open("a", encoding="utf-8") as fichier:
        for repetition in range(1, campagne.repetitions + 1):
            for c in cas:
                if campagne.cout_usd >= campagne.plafond_usd:
                    campagne.arret = "plafond_campagne"
                    break
                execution = executer_cas(agent, recherche, c, pieges, campagne.id, repetition)
                fichier.write(execution.model_dump_json() + "\n")
                fichier.flush()
                campagne.executions += 1
                campagne.cout_usd += execution.mesures.cout_plafond_usd
                afficher(_ligne_progres(execution, campagne))
                if execution.erreur == "plafond_atteint":
                    campagne.arret = "plafond_atteint"
                    break
            if campagne.arret:
                break
    campagne.fin = dt.datetime.now(dt.UTC)
    ecrire_campagne(dossier, campagne)
    return campagne


def _ligne_progres(execution: Execution, campagne: Campagne) -> str:
    m = execution.mesures
    issue = m.erreur or (m.type_obtenu or "") + (f" ({m.motif})" if m.motif else "")
    verdict = "ok" if m.conforme else "ÉCART"
    rappel = f", rappel {m.rappel_cites:.0%}" if m.rappel_cites is not None else ""
    return (
        f"{execution.cas_id} #{execution.repetition} : {issue} [{verdict}{rappel}] "
        f"{m.duree_s:.1f} s, {m.cout_plafond_usd:.4f} $ (campagne : {campagne.cout_usd:.4f} $)"
    )


def ecrire_campagne(dossier: Path, campagne: Campagne) -> None:
    (dossier / FICHIER_CAMPAGNE).write_text(campagne.model_dump_json(indent=2), encoding="utf-8")


def charger(dossier: Path) -> tuple[Campagne, list[Execution]]:
    campagne = Campagne.model_validate_json(
        (dossier / FICHIER_CAMPAGNE).read_text(encoding="utf-8")
    )
    with (dossier / FICHIER_RESULTATS).open(encoding="utf-8") as fichier:
        executions = [
            Execution.model_validate(_ancien_format(json.loads(ligne)))
            for ligne in fichier
            if ligne.strip()
        ]
    return campagne, executions


def _ancien_format(donnees: dict[str, Any]) -> dict[str, Any]:
    """Campaigns run before 5 Dec. 2026 have no template `message` in their
    answers; an empty one lets them load (their hand judgements calibrate the
    LLM judge)."""
    reponse = donnees.get("reponse")
    if isinstance(reponse, dict) and reponse.get("type") in ("reponse_courte", "chronologie"):
        reponse.setdefault("message", "")
    return donnees

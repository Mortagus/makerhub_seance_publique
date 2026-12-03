"""Prices, cost log and spending cap."""

import datetime as dt
import json
from pathlib import Path

import pytest

from seance_publique.couts import (
    JournalCouts,
    JournalInvalide,
    LigneQuestion,
    TarifsInvalides,
    Usage,
    charger_tarifs,
)

RACINE = Path(__file__).resolve().parents[1]


def tarifs(tmp_path, contenu: str):
    chemin = tmp_path / "tarifs.toml"
    chemin.write_text(contenu, encoding="utf-8")
    return charger_tarifs(chemin)


TARIFS_FICTIFS = """
date_releve = 2031-01-01
[modeles.petit]
entree = 1.0
sortie = 5.0
ecriture_cache = 1.25
lecture_cache = 0.1
[modeles.grand]
entree = 3.0
sortie = 4.0
ecriture_cache = 3.75
lecture_cache = 0.3
"""


def test_the_versioned_price_file_is_valid():
    t = charger_tarifs(RACINE / "config" / "tarifs.toml")
    assert "claude-haiku-5-5" in t.modeles


def test_cost_per_million_tokens(tmp_path):
    t = tarifs(tmp_path, TARIFS_FICTIFS)
    usage = Usage(entree=1_000_000, sortie=200_000, lecture_cache=500_000, ecriture_cache=0)
    assert t.cout("petit", usage) == pytest.approx(1.0 + 1.0 + 0.05)


def test_unknown_model_costs_unknown_but_counts_at_the_highest_price(tmp_path):
    t = tarifs(tmp_path, TARIFS_FICTIFS)
    usage = Usage(entree=1_000_000, sortie=1_000_000)
    assert t.cout("inconnu", usage) is None
    assert t.cout_plafond("inconnu", usage) == pytest.approx(3.0 + 5.0)  # max per field
    assert t.cout_plafond("petit", usage) == pytest.approx(6.0)


@pytest.mark.parametrize(
    "contenu",
    [
        "date_releve = 2031-01-01\n",  # no model
        "date_releve = 2031-01-01\n[modeles.x]\nentree = 1\nsortie = 1\n",  # missing prices
        (  # negative price
            "date_releve = 2031-01-01\n[modeles.x]\nentree = -1\nsortie = 1\n"
            "ecriture_cache = 1\nlecture_cache = 1\n"
        ),
        "ceci n'est pas du TOML",
    ],
)
def test_invalid_price_file_is_refused_clearly(tmp_path, contenu):
    with pytest.raises(TarifsInvalides, match="tarifs"):
        tarifs(tmp_path, contenu)


def test_missing_price_file_is_refused(tmp_path):
    with pytest.raises(TarifsInvalides, match="introuvable"):
        charger_tarifs(tmp_path / "absent.toml")


def ligne(cout: float) -> LigneQuestion:
    return LigneQuestion(
        horodatage=dt.datetime(2031, 1, 1, tzinfo=dt.UTC),
        origine="cli",
        modele="petit",
        appels=[],
        cout_usd=cout,
        cout_plafond_usd=cout,
        duree_s=1.0,
        issue="reponse_courte",
    )


def test_spending_is_read_from_the_log_then_kept_in_memory(tmp_path):
    chemin = tmp_path / "logs" / "couts.jsonl"
    chemin.parent.mkdir()
    chemin.write_text(
        json.dumps({"origine": "indexation", "cout_usd": 0.0})
        + "\n"
        + json.dumps({"origine": "cli", "cout_usd": None, "cout_plafond_usd": 1.5})
        + "\n",
        encoding="utf-8",
    )
    journal = JournalCouts(chemin, plafond_usd=2.0)
    assert journal.depense_usd == pytest.approx(1.5)
    assert not journal.plafond_atteint()
    assert journal.plafond_atteint(en_cours_usd=0.5)
    journal.ajouter(ligne(0.25))
    assert journal.depense_usd == pytest.approx(1.75)
    lignes = chemin.read_text(encoding="utf-8").splitlines()
    assert len(lignes) == 3 and json.loads(lignes[-1])["issue"] == "reponse_courte"


def test_journal_in_memory_writes_nothing(tmp_path):
    journal = JournalCouts(None, plafond_usd=1.0)
    journal.ajouter(ligne(1.0))
    assert journal.plafond_atteint() and len(journal.lignes) == 1
    assert list(tmp_path.iterdir()) == []


def test_unreadable_log_line_stops_the_start_with_its_line_number(tmp_path):
    chemin = tmp_path / "couts.jsonl"
    chemin.write_text(
        json.dumps({"cout_plafond_usd": 1.0}) + "\n" + '{"cout_plafond_usd": 0.' + "\n",
        encoding="utf-8",
    )
    with pytest.raises(JournalInvalide, match="ligne 2"):
        JournalCouts(chemin, plafond_usd=20.0)

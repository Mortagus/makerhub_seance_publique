import pytest

from seance_publique.cli import IMPLEMENTED, SUBCOMMANDS, main


def test_help_lists_every_subcommand(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    for name in ("ingerer", "indexer", "demander", "servir", "evaluer"):
        assert name in out
    assert set(SUBCOMMANDS) == {"ingerer", "indexer", "demander", "servir", "evaluer"}


def test_unimplemented_subcommand_fails_clearly(capsys, monkeypatch):
    monkeypatch.delitem(IMPLEMENTED, "servir")  # every subcommand is implemented now
    assert main(["servir"]) == 2
    assert "pas encore implémenté" in capsys.readouterr().err


def test_subcommand_is_required():
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2


# --- demander (fake LLM, fictitious points) ---


def _demander(capsys, script, *argv):
    from agent_fictif import fabriquer

    from seance_publique.cli import build_parser, demander

    agent, client, journal, _ = fabriquer(script)
    code = demander(build_parser().parse_args(["demander", *argv]), agent=agent)
    return code, capsys.readouterr(), client, journal


def test_demander_without_commune_shows_the_commune_choice_without_llm_call(capsys):
    from agent_fictif import QUESTION_SCENARIO

    code, sortie, client, _ = _demander(capsys, [], QUESTION_SCENARIO)
    assert code == 0 and client.requetes == []
    assert "Pour quelle commune ?" in sortie.out
    assert "--commune" in sortie.out and "fictiville" in sortie.out


def test_demander_with_commune_prints_cited_timeline_and_trace(capsys):
    from agent_fictif import QUESTION_SCENARIO
    from test_agent import scenario_hannut

    code, sortie, _, journal = _demander(
        capsys, scenario_hannut(), QUESTION_SCENARIO, "--commune", "fictiville"
    )
    assert code == 0
    assert "1. Le conseil a fixé le tarif des garderies." in sortie.out  # most recent first
    assert "2. Le conseil a octroyé un subside" in sortie.out
    assert "https://www.deliberations.be/fictiville/decisions/" in sortie.out
    assert "outil timeline(topic='écoles communales')" in sortie.out
    assert "Coulisses" in sortie.out and "total : 2 appels LLM" in sortie.out
    assert len(journal.lignes) == 1 and journal.lignes[0].origine == "cli"


def test_demander_unknown_commune_is_an_error(capsys):
    code, sortie, _, _ = _demander(capsys, [], "Les écoles ?", "--commune", "nullepart")
    assert code == 1 and "commune_inconnue" in sortie.err


def test_settings_read_from_environment(monkeypatch):
    from seance_publique.reglages import Reglages

    monkeypatch.setenv("MODELE", "claude-sonnet-5-5")
    monkeypatch.setenv("PLAFOND_DEPENSE_USD", "5")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    reglages = Reglages(_env_file=None)
    assert reglages.modele == "claude-sonnet-5-5" and reglages.plafond_depense_usd == 5.0
    assert reglages.cle_api() is None  # empty key: the SDK finds credentials itself
    assert "sk-" not in repr(Reglages(_env_file=None, anthropic_api_key="sk-secret"))

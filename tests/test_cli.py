import pytest

from seance_publique.cli import SUBCOMMANDS, main


def test_help_lists_every_subcommand(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    out = capsys.readouterr().out
    for name in ("ingerer", "indexer", "demander", "servir", "evaluer"):
        assert name in out
    assert set(SUBCOMMANDS) == {"ingerer", "indexer", "demander", "servir", "evaluer"}


def test_unimplemented_subcommand_fails_clearly(capsys):
    assert main(["demander"]) == 2
    assert "pas encore implémenté" in capsys.readouterr().err


def test_subcommand_is_required():
    with pytest.raises(SystemExit) as exc:
        main([])
    assert exc.value.code == 2

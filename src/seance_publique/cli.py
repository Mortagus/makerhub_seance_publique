"""Command line entry point: `seance-publique <subcommand>`.

Subcommands are declared now (E0) so the interface is fixed early; each one is
implemented in the step named in its help text (docs/Plan_implementation.md).
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

# name -> (help text, implementation step)
SUBCOMMANDS: dict[str, tuple[str, str]] = {
    "ingerer": ("Lire le HTML brut collecté et produire le corpus de points.", "E1"),
    "indexer": ("Découper le corpus en fragments et construire l'index.", "E2"),
    "demander": ("Poser une question en ligne de commande.", "E5"),
    "servir": ("Lancer l'API, l'interface et le serveur MCP.", "E7"),
    "evaluer": ("Passer le jeu de test et écrire les résultats.", "E6"),
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="seance-publique",
        description="Séance publique : réponses citées sur les décisions des conseils communaux.",
    )
    sub = parser.add_subparsers(dest="commande", metavar="COMMANDE", required=True)
    for name, (help_text, step) in SUBCOMMANDS.items():
        sub.add_parser(name, help=f"{help_text} (étape {step})", description=help_text)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    _, step = SUBCOMMANDS[args.commande]
    print(f"« {args.commande} » n'est pas encore implémenté (étape {step}).", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

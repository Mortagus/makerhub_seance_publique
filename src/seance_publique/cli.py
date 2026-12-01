"""Command line entry point: `seance-publique <subcommand>`.

Subcommands are declared now (E0) so the interface is fixed early; each one is
implemented in the step named in its help text (docs/Plan_implementation.md).
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

# name -> (help text, implementation step)
SUBCOMMANDS: dict[str, tuple[str, str]] = {
    "ingerer": ("Lire le HTML brut collecté et produire le corpus de points.", "E1"),
    "indexer": ("Découper le corpus en fragments et construire l'index.", "E2"),
    "demander": ("Poser une question en ligne de commande.", "E5"),
    "servir": ("Lancer l'API, l'interface et le serveur MCP.", "E7"),
    "evaluer": ("Passer le jeu de test et écrire les résultats.", "E6"),
}


def _args_ingerer(p: argparse.ArgumentParser) -> None:
    p.add_argument("--data-dir", type=Path, default=Path("data"), help="défaut : data")
    p.add_argument(
        "--commune",
        action="append",
        help="slug de la commune (à répéter) ; défaut : toutes celles de data/raw/deliberations",
    )


def ingerer(args: argparse.Namespace) -> int:
    from seance_publique.ingestion import IncoherenceSeance, ingerer_commune

    raw_root = args.data_dir / "raw" / "deliberations"
    communes = args.commune or sorted(p.name for p in raw_root.iterdir() if p.is_dir())
    for commune in communes:
        raw_dir = raw_root / commune
        if not raw_dir.is_dir():
            print(f"{commune} : dossier introuvable ({raw_dir})", file=sys.stderr)
            return 1
        try:
            r = ingerer_commune(
                raw_dir, args.data_dir / "processed" / commune, dt.datetime.now(dt.UTC)
            )
        except IncoherenceSeance as e:
            print(f"{commune} : ingestion arrêtée, rien n'est écrit. {e}", file=sys.stderr)
            return 1
        incompletes = [s.id for s in r.seances if not s.complete]
        print(
            f"{commune} : {len(r.seances)} séances, {r.points_acceptes} points acceptés "
            f"sur {r.fichiers_lus} fichiers, {len(r.rejets)} rejetés, "
            f"séances incomplètes : {incompletes or 'aucune'}, "
            f"points à motifs suspects : {len(r.motifs_suspects)}"
        )
        for rejet in r.rejets:
            print(f"  rejeté : {rejet.fichier} ({rejet.motif})")
    return 0


def _args_indexer(p: argparse.ArgumentParser) -> None:
    p.add_argument("--data-dir", type=Path, default=Path("data"), help="défaut : data")
    p.add_argument("--appareil", help="cuda ou cpu ; défaut : cuda s'il est disponible")


def indexer(args: argparse.Namespace) -> int:
    import time

    from seance_publique.corpus import charger_corpus
    from seance_publique.couts import LigneIndexation, ajouter_au_journal
    from seance_publique.recherche import EncodeurQwen, construire_index

    corpus = charger_corpus(args.data_dir / "processed")
    encodeur = EncodeurQwen(args.appareil)
    debut = time.perf_counter()
    appareil = encodeur.appareil  # loads the model
    chargement = time.perf_counter() - debut
    stats = construire_index(corpus, encodeur, args.data_dir / "index")
    ajouter_au_journal(
        args.data_dir / "logs" / "couts.jsonl",
        LigneIndexation(
            horodatage=dt.datetime.now(dt.UTC),
            modele=encodeur.nom,
            appareil=appareil,
            fragments=stats.fragments,
            duree_s=stats.duree_s,
        ),
    )
    print(
        f"Index construit : {len(corpus.points)} points, {stats.fragments} fragments "
        f"({stats.mots_moyen} mots en moyenne, {stats.mots_max} au plus), "
        f"sur {appareil} en {stats.duree_s} s (chargement du modèle : {chargement:.1f} s)."
    )
    return 0


# name -> (argument setup, handler) for implemented subcommands
IMPLEMENTED: dict[
    str, tuple[Callable[[argparse.ArgumentParser], None], Callable[[argparse.Namespace], int]]
] = {
    "ingerer": (_args_ingerer, ingerer),
    "indexer": (_args_indexer, indexer),
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="seance-publique",
        description="Séance publique : réponses citées sur les décisions des conseils communaux.",
    )
    sub = parser.add_subparsers(dest="commande", metavar="COMMANDE", required=True)
    for name, (help_text, step) in SUBCOMMANDS.items():
        p = sub.add_parser(name, help=f"{help_text} (étape {step})", description=help_text)
        if name in IMPLEMENTED:
            IMPLEMENTED[name][0](p)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.commande in IMPLEMENTED:
        return IMPLEMENTED[args.commande][1](args)
    _, step = SUBCOMMANDS[args.commande]
    print(f"« {args.commande} » n'est pas encore implémenté (étape {step}).", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

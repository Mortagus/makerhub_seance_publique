"""Command line entry point: `seance-publique <subcommand>`.

Subcommands are declared now (E0) so the interface is fixed early; each one is
implemented in the step named in its help text (docs/Plan_implementation.md).
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import functools
import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from seance_publique.reglages import Reglages

if TYPE_CHECKING:
    from seance_publique.agent import Agent, ClientLLM
    from seance_publique.couts import JournalCouts
    from seance_publique.evaluation.pieges import RechercheAvecPieges
    from seance_publique.recherche import Recherche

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


def _args_demander(p: argparse.ArgumentParser) -> None:
    p.add_argument("question", help="la question, entre guillemets")
    p.add_argument(
        "--commune", help="slug d'une commune couverte (ex. hannut) ; prime sur la détection"
    )
    p.add_argument("--json", action="store_true", help="afficher la réponse et la trace en JSON")


def demander(args: argparse.Namespace, agent: Agent | None = None) -> int:
    from seance_publique.affichage import texte_reponse, texte_trace
    from seance_publique.agent import ErreurAgent
    from seance_publique.couts import JournalInvalide, TarifsInvalides
    from seance_publique.demarrage import construire_services
    from seance_publique.recherche import IndexIncompatible

    if agent is None:
        try:
            agent = construire_services(Reglages()).agent
        except (TarifsInvalides, JournalInvalide, IndexIncompatible) as e:
            print(f"Démarrage impossible : {e}", file=sys.stderr)
            return 1
    try:
        resultat = agent.repondre(args.question, commune=args.commune, origine="cli")
    except ErreurAgent as e:
        print(f"Erreur ({e.code}) : {e.message}", file=sys.stderr)
        print(e.trace.model_dump_json(indent=2) if args.json else texte_trace(e.trace))
        return 1
    if args.json:
        print(resultat.reponse.model_dump_json(indent=2))
        print(resultat.coulisses.model_dump_json(indent=2))
    else:
        print(texte_reponse(resultat.reponse))
        print()
        print(texte_trace(resultat.coulisses))
    return 0


def _args_servir(p: argparse.ArgumentParser) -> None:
    # 127.0.0.1: reachable from this machine only. The container (E11) binds 0.0.0.0
    # and Docker publishes the port on 127.0.0.1.
    p.add_argument("--hote", default="127.0.0.1", help="défaut : 127.0.0.1")
    p.add_argument("--port", type=int, default=8000, help="défaut : 8000")


def servir(args: argparse.Namespace) -> int:
    import logging

    import uvicorn

    from seance_publique.api import creer_app
    from seance_publique.couts import JournalInvalide, TarifsInvalides
    from seance_publique.demarrage import Services, construire_services
    from seance_publique.recherche import IndexIncompatible

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    def charger() -> Services:
        try:
            return construire_services(Reglages())
        except (TarifsInvalides, JournalInvalide, IndexIncompatible) as e:
            # uvicorn then stops with "Application startup failed".
            logging.getLogger(__name__).error("Démarrage impossible : %s", e)
            raise

    uvicorn.run(creer_app(charger), host=args.hote, port=args.port)
    return 0


def _args_evaluer(p: argparse.ArgumentParser) -> None:
    p.add_argument("--modele", help="modèle à évaluer ; défaut : MODELE des réglages")
    p.add_argument(
        "--cas",
        nargs="+",
        metavar="ID",
        help="sous-ensemble de cas (ex. S01 R03), aussi pour --juger",
    )
    p.add_argument("--repetitions", type=int, default=1, help="passages par cas ; défaut : 1")
    p.add_argument(
        "--plafond-usd",
        type=float,
        default=1.0,
        help="arrêt propre après le cas en cours au-delà de ce coût ; défaut : 1",
    )
    autre = p.add_mutually_exclusive_group()
    autre.add_argument(
        "--juger",
        type=Path,
        metavar="DOSSIER",
        help="juger à la main les réponses de ce dossier de campagne dans le terminal "
        "(lignes pas encore jugées, ou celles des --cas), puis refaire les rapports",
    )
    p.add_argument(
        "--repetition",
        type=int,
        metavar="N",
        help="avec --juger ou --juger-llm : seulement les lignes de la répétition N",
    )
    p.add_argument(
        "--max-par-cas",
        type=int,
        metavar="N",
        help="avec --juger ou --juger-llm : les N premières lignes de chaque cas au plus "
        "(échantillon stable d'une séance à l'autre)",
    )
    autre.add_argument(
        "--juger-llm",
        type=Path,
        nargs="+",
        metavar="DOSSIER",
        help="faire juger par un LLM les lignes de ces dossiers de campagne pas encore "
        "jugées par lui (ou celles des --cas), puis comparer aux jugements à la main ; "
        "payant, arrêt au --plafond-usd",
    )
    p.add_argument(
        "--modele-juge",
        default=None,
        help="avec --juger-llm : modèle juge ; défaut : claude-sonnet-5-5",
    )
    p.add_argument(
        "--calibration",
        action="store_true",
        help="avec --juger-llm : seulement les lignes déjà jugées à la main",
    )
    autre.add_argument(
        "--synthese",
        type=Path,
        metavar="DOSSIER",
        help="refaire les rapports de ce dossier de campagne avec ses jugements",
    )
    p.add_argument("--jeu", type=Path, default=Path("eval/jeu_de_test.toml"))
    p.add_argument("--pieges", type=Path, default=Path("eval/pieges.toml"))
    p.add_argument("--resultats", type=Path, default=Path("eval/resultats"))
    p.add_argument("--resumes", type=Path, default=Path("eval/resumes"))
    p.add_argument(
        "--fiabilite",
        type=Path,
        default=Path("eval/fiabilite_juge.md"),
        help="fiabilité du juge LLM, écrite à la main, recopiée dans le résumé",
    )


def _cout_journalise(journal: Path, campagne: str) -> float | None:
    """Sum of the cost log lines of a campaign: the cost the cap counts.
    None when the log has no line of this campaign."""
    import json

    if not journal.exists():
        return None
    total, trouve = 0.0, False
    with journal.open(encoding="utf-8") as fichier:
        for ligne in fichier:
            donnees = json.loads(ligne) if ligne.strip() else {}
            if donnees.get("campagne") == campagne:
                trouve = True
                total += float(donnees.get("cout_plafond_usd") or 0.0)
    return total if trouve else None


def evaluer(
    args: argparse.Namespace,
    agent: Agent | None = None,
    recherche: RechercheAvecPieges | None = None,
    client_juge: ClientLLM | None = None,
    journal_juge: JournalCouts | None = None,
) -> int:
    """Run a campaign; `--juger` judges it by hand, `--synthese` rebuilds its reports.

    `agent` and `recherche` are injected by the tests (fake LLM); the agent
    must then search through `recherche`. `client_juge` and `journal_juge`
    replace the LLM judge's client and cost log (tests).
    """
    from seance_publique.evaluation import campagne as campagnes
    from seance_publique.evaluation.jeu import (
        JeuInvalide,
        charger_jeu,
        problemes_de_references,
        selectionner,
    )
    from seance_publique.evaluation.juge_llm import FICHIER_JUGEMENTS_LLM
    from seance_publique.evaluation.jugement import (
        FICHIER_JUGEMENTS,
        JugementsInvalides,
        echantillon,
        ecrire_jugements,
        juger,
        lignes_a_juger,
        lire_jugements,
    )
    from seance_publique.evaluation.pieges import RechercheAvecPieges
    from seance_publique.evaluation.rapport import (
        FICHIER_RAPPORT,
        controle_couts,
        couts_concordants,
        ecrire_rapports,
    )

    echantillonner = args.repetition is not None or args.max_par_cas is not None
    if echantillonner and args.juger is None and args.juger_llm is None:
        print(
            "--repetition et --max-par-cas ne servent qu'avec --juger ou --juger-llm.",
            file=sys.stderr,
        )
        return 1
    if any(n is not None and n < 1 for n in (args.repetition, args.max_par_cas)):
        print("--repetition et --max-par-cas : un nombre à partir de 1.", file=sys.stderr)
        return 1
    if args.juger_llm is not None:
        return _juger_llm(args, client_juge, journal_juge)
    dossier_existant = args.juger or args.synthese
    if dossier_existant is not None:
        chemin_jugements = dossier_existant / FICHIER_JUGEMENTS
        try:
            campagne, executions = campagnes.charger(dossier_existant)
            jugements = lire_jugements(chemin_jugements)
            jugements_llm = lire_jugements(dossier_existant / FICHIER_JUGEMENTS_LLM)
        except (OSError, ValueError, JugementsInvalides) as e:
            print(f"Campagne illisible : {e}", file=sys.stderr)
            return 1
        if args.juger is not None:
            lignes = echantillon(lignes_a_juger(executions), args.repetition, args.max_par_cas)
            if args.cas:
                inconnus = sorted(set(args.cas) - {e.cas_id for e in executions})
                if inconnus:
                    print(f"Cas absents de la campagne : {', '.join(inconnus)}.", file=sys.stderr)
                    return 1
                lignes = [ligne for ligne in lignes if ligne.cas in args.cas]
            else:
                deja = {j.cle for j in jugements}
                lignes = [ligne for ligne in lignes if ligne.cle not in deja]
            # Line editing for `input`: erases characters, not bytes (é, è…). Absent
            # on Windows, where `jugement._nettoyer` still guards the answers.
            with contextlib.suppress(ImportError):
                import readline  # noqa: F401
            print(f"{len(lignes)} lignes à juger (o = oui, n = non, Entrée = garder, q = quitter).")
            jugements = juger(
                lignes, jugements, lambda tous: ecrire_jugements(chemin_jugements, tous)
            )
        if campagne.cout_journal_usd is None:  # campaign run before the cross-check
            journal_global = Reglages().data_dir / "logs" / "couts.jsonl"
            campagne.cout_journal_usd = _cout_journalise(journal_global, campagne.id)
            if campagne.cout_journal_usd is not None:
                campagnes.ecrire_campagne(dossier_existant, campagne)
        fiabilite = args.fiabilite.read_text(encoding="utf-8") if args.fiabilite.exists() else None
        resume = ecrire_rapports(
            dossier_existant,
            args.resumes,
            campagne,
            executions,
            jugements,
            jugements_llm,
            fiabilite,
        )
        print(f"{len(jugements)} lignes de jugement. Résumé : {resume}")
        return 0

    try:
        jeu, pieges = charger_jeu(args.jeu, args.pieges)
        cas = selectionner(jeu, args.cas)
    except JeuInvalide as e:
        print(f"Jeu de test inutilisable : {e}", file=sys.stderr)
        return 1
    if args.repetitions < 1:
        print("--repetitions doit valoir au moins 1.", file=sys.stderr)
        return 1

    reglages = Reglages(modele=args.modele) if args.modele else Reglages()
    if agent is None or recherche is None:
        from seance_publique.corpus import charger_corpus
        from seance_publique.couts import JournalInvalide, TarifsInvalides
        from seance_publique.demarrage import construire_services
        from seance_publique.orientation import charger_orientation
        from seance_publique.recherche import IndexIncompatible

        # Checked before loading the model and before any paid call.
        corpus = charger_corpus(reglages.data_dir / "processed")
        problemes = problemes_de_references(
            jeu,
            corpus.points.keys(),
            {s.commune for s in corpus.seances.values()},
            {ligne.id for ligne in charger_orientation(reglages.data_dir / "orientation.json")},
        )
        if problemes:
            print("Jeu de test incohérent avec les données :", file=sys.stderr)
            for probleme in problemes:
                print(f"  {probleme}", file=sys.stderr)
            return 1
        midi = dt.datetime.combine(jeu.date_du_jour, dt.time(12), dt.UTC)
        avec_pieges: list[RechercheAvecPieges] = []

        def envelopper(reelle: Recherche) -> RechercheAvecPieges:
            avec_pieges.append(RechercheAvecPieges(reelle))
            return avec_pieges[0]

        try:
            agent = construire_services(reglages, horloge=lambda: midi, envelopper=envelopper).agent
        except (TarifsInvalides, JournalInvalide, IndexIncompatible) as e:
            print(f"Démarrage impossible : {e}", file=sys.stderr)
            return 1
        recherche = avec_pieges[0]
        journal: Path | None = reglages.data_dir / "logs" / "couts.jsonl"
    else:
        journal = None  # tests: the fake agent keeps its log in memory

    debut = dt.datetime.now(dt.UTC)
    commit, modifie = campagnes.etat_git()
    campagne = campagnes.Campagne(
        id=campagnes.identifiant(debut, reglages.modele),
        modele=reglages.modele,
        debut=debut,
        commit=commit,
        modifications_non_commitees=modifie,
        date_du_jour=jeu.date_du_jour,
        repetitions=args.repetitions,
        plafond_usd=args.plafond_usd,
        cas=[c.id for c in cas],
    )
    dossier = args.resultats / campagne.id
    print(
        f"Campagne {campagne.id} : {len(cas)} cas × {args.repetitions}, "
        f"plafond {args.plafond_usd} $, résultats dans {dossier}"
    )
    campagnes.lancer(agent, recherche, cas, pieges, campagne, dossier)
    if journal is not None:
        campagne.cout_journal_usd = _cout_journalise(journal, campagne.id)
        campagnes.ecrire_campagne(dossier, campagne)
    _, executions = campagnes.charger(dossier)
    resume = ecrire_rapports(dossier, args.resumes, campagne, executions)
    print(
        f"Terminé : {campagne.executions} exécutions, {campagne.cout_usd:.4f} $ "
        f"({controle_couts(campagne)})"
        + (f", arrêt anticipé ({campagne.arret})" if campagne.arret else "")
        + "."
    )
    if couts_concordants(campagne) is False:
        print(f"⚠️ Coûts : {controle_couts(campagne)}.", file=sys.stderr)
    print(f"Rapport : {dossier / FICHIER_RAPPORT}")
    print(f"À juger : seance-publique evaluer --juger {dossier} [--cas …]")
    print(f"Résumé versionné : {resume}")
    return 0


def _juger_llm(
    args: argparse.Namespace, client: ClientLLM | None, journal: JournalCouts | None
) -> int:
    """`evaluer --juger-llm`: the LLM judge on one or more campaigns, then its
    agreement with the hand judgements (see `evaluation/juge_llm.py`)."""
    from seance_publique.agent.client import ErreurClientLLM
    from seance_publique.agent.client_anthropic import ClientAnthropic
    from seance_publique.couts import (
        JournalCouts,
        JournalInvalide,
        TarifsInvalides,
        charger_tarifs,
    )
    from seance_publique.evaluation import campagne as campagnes
    from seance_publique.evaluation.juge_llm import (
        FICHIER_JUGEMENTS_LLM,
        MODELE_JUGE,
        JugeLLM,
        comparer,
        juger_avec_llm,
        texte_comparaison,
    )
    from seance_publique.evaluation.jugement import (
        FICHIER_JUGEMENTS,
        JugementsInvalides,
        echantillon,
        ecrire_jugements,
        lignes_a_juger,
        lire_jugements,
    )
    from seance_publique.reglages import CHEMIN_TARIFS

    reglages = Reglages()
    modele = args.modele_juge or MODELE_JUGE
    try:
        tarifs = charger_tarifs(CHEMIN_TARIFS)
        if journal is None:
            journal = JournalCouts(
                reglages.data_dir / "logs" / "couts.jsonl", reglages.plafond_depense_usd
            )
    except (TarifsInvalides, JournalInvalide) as e:
        print(f"Démarrage impossible : {e}", file=sys.stderr)
        return 1
    if client is None:
        client = ClientAnthropic(modele, api_key=reglages.cle_api())
    juge = JugeLLM(client, modele, tarifs, journal)
    total = None
    for dossier in args.juger_llm:
        chemin_llm = dossier / FICHIER_JUGEMENTS_LLM
        try:
            campagne, executions = campagnes.charger(dossier)
            humains = lire_jugements(dossier / FICHIER_JUGEMENTS)
            deja = lire_jugements(chemin_llm)
        except (OSError, ValueError, JugementsInvalides) as e:
            print(f"Campagne illisible : {e}", file=sys.stderr)
            return 1
        lignes = echantillon(lignes_a_juger(executions), args.repetition, args.max_par_cas)
        if args.calibration:
            jugees = {j.cle for j in humains}
            lignes = [ligne for ligne in lignes if ligne.cle in jugees]
        if args.cas:
            lignes = [ligne for ligne in lignes if ligne.cas in args.cas]
        else:
            faites = {j.cle for j in deja}
            lignes = [ligne for ligne in lignes if ligne.cle not in faites]
        print(f"{campagne.id} : {len(lignes)} lignes à faire juger par {modele}.")
        try:
            tous = juger_avec_llm(
                lignes,
                deja,
                juge,
                campagne.id,
                functools.partial(ecrire_jugements, chemin_llm),
                args.plafond_usd,
            )
        except ErreurClientLLM as e:
            print(f"Juge indisponible : {e}", file=sys.stderr)
            return 1
        total = comparer(humains, tous, f"{dossier.name[:17]} ", total)
    print(f"Coût du jugement : {juge.cout_usd:.4f} $ (indicatif).")
    if total is not None:
        print("Accord avec les jugements à la main :")
        print(texte_comparaison(total))
    return 0


# name -> (argument setup, handler) for implemented subcommands
IMPLEMENTED: dict[
    str, tuple[Callable[[argparse.ArgumentParser], None], Callable[[argparse.Namespace], int]]
] = {
    "ingerer": (_args_ingerer, ingerer),
    "indexer": (_args_indexer, indexer),
    "demander": (_args_demander, demander),
    "servir": (_args_servir, servir),
    "evaluer": (_args_evaluer, evaluer),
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

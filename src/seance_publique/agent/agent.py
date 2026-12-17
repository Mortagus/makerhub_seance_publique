"""`Agent.repondre`: one question in, one verified response out (ADR 0003).

Order of the work, all of it in code except the LLM calls:
1. question cleaned (`nettoyer_question`), limits on the cleaned question,
   commune of the question (§5 bis: `ChoixCommune`
   without any LLM call when none is found);
2. the loop: at most 4 turns with tools, then one call without tools;
3. reading the final JSON (one reformulation call if it is invalid);
4. checks: every source found word for word in its point (`trouver_extrait`),
   limits per element, ids and free text; one correction call if a source
   was removed; `citation_non_verifiee` if nothing survives;
5. `Citation`s built from the corpus, chronology sorted, messages composed
   from the templates, coverage line added;
6. one line in the cost log, whatever the outcome, unexpected errors
   included (they are also written to the application log, then raised again).

The spending cap is checked before every LLM call.
"""

from __future__ import annotations

import datetime as dt
import logging
import re
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Literal

from pydantic import ValidationError

from seance_publique.agent.client import (
    AppelOutil,
    ClientLLM,
    ConfigurationInvalide,
    ErreurClientLLM,
    LimiteFournisseurAtteinte,
    Message,
    MessageUtilisateur,
    ReponseClient,
    RequeteLLM,
    ResultatOutil,
    ResultatsOutils,
)
from seance_publique.agent.commune import detecter_communes
from seance_publique.agent.outils import MAX_TOURS_OUTILS, Outils, Rechercheur, definitions_outils
from seance_publique.agent.prompt import (
    MESSAGE_COMPLEMENT,
    MESSAGE_CORRECTION,
    MESSAGE_REFORMULATION,
    PROMPT_SYSTEME,
)
from seance_publique.agent.question import nettoyer_question
from seance_publique.agent.trace import (
    Etape,
    EtapeCommune,
    EtapeLLM,
    EtapeOutil,
    EtapeRetrait,
    EtapeSecours,
    EtapeVerification,
    RaisonRetrait,
    RoleLLM,
    SourceRetiree,
    Trace,
)
from seance_publique.corpus import (
    Corpus,
    Couverture,
    Point,
    institution,
    matieres_par_frequence,
)
from seance_publique.couts import AppelJournal, JournalCouts, LigneQuestion, Origine, Tarifs
from seance_publique.orientation import LigneOrientation
from seance_publique.recherche import Fragment
from seance_publique.recherche.expansion import sans_accents
from seance_publique.reponses import (
    ADAPTATEUR_LLM,
    AVIS_LANGUE,
    MAX_CARACTERES_AFFIRMATION,
    MAX_CARACTERES_QUESTION,
    MAX_CARACTERES_SUJET,
    MAX_CARACTERES_TITRE,
    MAX_POINTS_CONSULTES,
    MESSAGES_ERREUR,
    MOTIFS_AVEC_ORIENTATION,
    Affirmation,
    AffirmationLLM,
    AideReformuler,
    AideReformulerLLM,
    ChoixCommune,
    Chronologie,
    ChronologieLLM,
    Citation,
    CodeErreur,
    EntreeLLM,
    PointConsulte,
    Refus,
    RefusLLM,
    ReponseAPI,
    ReponseCourte,
    ReponseCourteLLM,
    ReponseLLM,
    SourceLLM,
    TypeReponse,
    aide_reformuler,
    ligne_couverture,
    message_choix_commune,
    message_chronologie,
    message_reponse_courte,
    refus,
    resume_couverture,
    schema_reponse_llm,
    texte_entree_secours,
)
from seance_publique.verification import (
    MAX_MOTS,
    Extrait,
    compter_mots,
    extrait_de_secours,
    trouver_extrait,
)

logger = logging.getLogger(__name__)

# Raised from 16 000 on 5 Dec. 2026: complete chronologies reached it (P01,
# 16 000 output tokens, truncated answer). Below 21 333, the threshold above
# which the SDK requires streaming.
MAX_TOKENS = 20_000
MOTS_PARTAGES_MAX = 8  # a run of 8 words shared with the system prompt is removed
MAX_THEMES = 8
OUTILS_DE_RECHERCHE = frozenset({"search_passages", "timeline"})

ObservateurEtape = Callable[[Etape], None]
ReponseFinale = ReponseCourte | Chronologie | Refus | AideReformuler


@dataclass(frozen=True)
class Resultat:
    reponse: ReponseAPI
    coulisses: Trace


class ErreurAgent(Exception):
    """Technical failure, never a refusal: API 422, 502 or 503 (E7)."""

    code: CodeErreur
    message: str
    trace: Trace

    def __init__(self, code: CodeErreur, trace: Trace) -> None:
        """
        Args:
            code: error code; the message for the citizen comes from `MESSAGES_ERREUR`.
            trace: what happened up to the failure (shown in the « coulisses »).
        """
        super().__init__(MESSAGES_ERREUR[code])
        self.code = code
        self.message = MESSAGES_ERREUR[code]
        self.trace = trace


class _Interruption(Exception):
    """Internal: stops the work on a question; `repondre` turns it into `ErreurAgent`."""

    code: CodeErreur

    def __init__(self, code: CodeErreur):
        super().__init__(code)
        self.code = code


@dataclass
class _Echange:
    """State of one question while the agent works on it."""

    trace: Trace
    on_etape: ObservateurEtape | None
    communes: list[str] = field(default_factory=list)
    messages: list[Message] = field(default_factory=list)
    # Points marked on_topic by timeline, with their best fragment: each one
    # gets a chronology entry (option C, `.scratch/rappel-s01/spec.md`).
    marques: dict[str, Fragment] = field(default_factory=dict)

    def ajouter(self, etape: Etape) -> None:
        self.trace.etapes.append(etape)
        if self.on_etape is not None:
            self.on_etape(etape)

    def retirer(self, champ: str, raison: str) -> None:
        self.ajouter(EtapeRetrait(champ=champ, raison=raison))


def _maintenant() -> dt.datetime:
    return dt.datetime.now(dt.UTC)


def _mots(texte: str) -> list[str]:
    return re.findall(r"\w+", sans_accents(texte))


def sequences_de_mots(texte: str) -> set[tuple[str, ...]]:
    """Every run of `MOTS_PARTAGES_MAX` consecutive words (sliding window).

    "a b c d e f g h i j" gives 3 runs: words 1 to 8, 2 to 9 and 3 to 10.
    """
    mots = _mots(texte)
    n = MOTS_PARTAGES_MAX
    return {tuple(mots[i : i + n]) for i in range(len(mots) - n + 1)}


class Agent:
    def __init__(
        self,
        *,
        client: ClientLLM,
        corpus: Corpus,
        couverture: Couverture,
        recherche: Rechercheur,
        orientation: list[LigneOrientation],
        journal: JournalCouts,
        tarifs: Tarifs,
        modele: str,
        horloge: Callable[[], dt.datetime] | None = None,
        systeme: str = PROMPT_SYSTEME,
    ):
        """Every dependency is injected (`*`: they must be passed by name).

        Args:
            client: the LLM client (Anthropic adapter, or `FauxClientLLM` in tests).
            corpus: sessions and points; citations are built from it.
            couverture: covered communes and periods.
            recherche: the semantic search used by the tools.
            orientation: rows of the orientation table.
            journal: the cost log, which also holds the spending cap.
            tarifs: prices, to compute the cost of each call.
            modele: model id sent to the API and written in the trace.
            horloge: current time; the real clock when omitted (fixed in tests
                and in the evaluation).
            systeme: system prompt.
        """
        self._client = client
        self._corpus = corpus
        self._couverture = couverture
        self._orientation = {ligne.id: ligne for ligne in orientation}
        self._journal = journal
        self._tarifs = tarifs
        self._modele = modele
        self._horloge = horloge or _maintenant
        self._systeme = systeme
        self._sequences_prompt = sequences_de_mots(systeme)
        # Short aliases between the code and the LLM (D8); canonical ids everywhere else.
        self._alias = corpus.alias_des_points()
        self._point_par_alias = {nom: point_id for point_id, nom in self._alias.items()}
        self._outils = Outils(
            recherche, couverture, corpus.matieres_par_commune(), orientation, self._alias
        )
        self._definitions = definitions_outils()
        self._format = schema_reponse_llm()

    def repondre(
        self,
        question: str,
        *,
        commune: str | None = None,
        on_etape: ObservateurEtape | None = None,
        origine: Origine = "cli",
        campagne: str | None = None,
    ) -> Resultat:
        """Answer one citizen question.

        The parameters after `*` must be passed by name
        (`agent.repondre("…", commune="hannut")`).

        Args:
            question: the citizen's question, as typed; cleaned here.
            commune: slug of the commune chosen by the citizen; takes
                precedence over the detection in the question.
            on_etape: called with each step as it enters the trace (live
                « coulisses », SSE in E9).
            origine: who asks (API, command line, evaluation), for the cost log.
            campagne: evaluation campaign name, for the cost log.

        Returns:
            The response for the citizen and the trace of the work.

        Raises:
            ErreurAgent: a technical failure (never a refusal); its trace is attached.
            Exception: any unexpected error (a bug), after it has been written
                to the application log and to the cost log.
        """
        debut = time.perf_counter()
        maintenant = self._horloge()
        ech = _Echange(self._nouvelle_trace(maintenant), on_etape)
        try:
            reponse = self._repondre(ech, nettoyer_question(question), commune)
        except _Interruption as e:
            ech.trace.erreur = e.code
            self._journaliser(ech.trace, maintenant, debut, origine, campagne, issue=e.code)
            # PyCharm widens the Literal to str here; mypy checks this line.
            # noinspection PyTypeChecker
            raise ErreurAgent(e.code, ech.trace) from e
        except Exception:
            # A bug: the LLM calls already made must still count against the cap.
            # The log never holds the question (personal data, §10).
            ech.trace.erreur = "erreur_interne"
            logger.exception(
                "Unexpected error in Agent.repondre (communes=%s, LLM calls=%d)",
                ech.communes,
                len(ech.trace.appels_llm),
            )
            self._journaliser(
                ech.trace, maintenant, debut, origine, campagne, issue="erreur_interne"
            )
            raise
        ech.trace.type_reponse = reponse.type
        ech.trace.motif = reponse.motif if isinstance(reponse, Refus) else None
        self._journaliser(ech.trace, maintenant, debut, origine, campagne, issue=reponse.type)
        return Resultat(reponse=reponse, coulisses=ech.trace)

    def controler(
        self,
        question: str,
        *,
        commune: str | None = None,
        origine: Origine = "api",
        campagne: str | None = None,
    ) -> None:
        """Check the question and the commune, without any LLM call.

        The same checks open `repondre`. The API calls this method first for
        the live stream (E9): its errors become a real 422 before the stream
        opens. A failure is written to the cost log, as in `repondre`.

        Args:
            question: the citizen's question, as typed; cleaned here.
            commune: slug of the commune chosen by the citizen, if any.
            origine: who asks, for the cost log.
            campagne: evaluation campaign name, for the cost log.

        Raises:
            ErreurAgent: `question_vide`, `question_trop_longue` or `commune_inconnue`.
        """
        debut = time.perf_counter()
        try:
            self._controler(nettoyer_question(question), commune)
        except _Interruption as e:
            maintenant = self._horloge()
            trace = self._nouvelle_trace(maintenant)
            trace.erreur = e.code
            self._journaliser(trace, maintenant, debut, origine, campagne, issue=e.code)
            # noinspection PyTypeChecker
            raise ErreurAgent(e.code, trace) from e

    def _nouvelle_trace(self, maintenant: dt.datetime) -> Trace:
        return Trace(
            modele=self._modele,
            date_du_jour=maintenant.date(),
            tarifs_releves_le=self._tarifs.date_releve,
        )

    # --- 1. Question and commune ---

    def _controler(self, question: str, commune: str | None) -> None:
        """Raise `_Interruption` if the cleaned question or the commune is refused."""
        if not question:
            raise _Interruption("question_vide")
        if len(question) > MAX_CARACTERES_QUESTION:
            raise _Interruption("question_trop_longue")
        if commune is not None and commune not in (c.commune for c in self._couverture.communes):
            raise _Interruption("commune_inconnue")

    def _repondre(
        self, ech: _Echange, question: str, commune: str | None
    ) -> ReponseFinale | ChoixCommune:
        self._controler(question, commune)
        if commune is not None:
            ech.communes, origine = [commune], "champ"
        else:
            ech.communes = detecter_communes(question, self._couverture)
            origine = "detection" if ech.communes else "aucune"
        ech.trace.communes = ech.communes
        ech.ajouter(EtapeCommune(communes=ech.communes, origine=origine))
        if not ech.communes:
            return message_choix_commune(self._couverture)
        ech.messages.append(MessageUtilisateur(self._message_utilisateur(ech, question)))
        return self._traiter(ech, self._boucle(ech), correction_faite=False)

    def _message_utilisateur(self, ech: _Echange, question: str) -> str:
        noms = ", ".join(
            f"{c.nom} ({c.commune})" for c in self._couverture.communes if c.commune in ech.communes
        )
        # The commune is data chosen by the application, not an instruction.
        return (
            f"Today's date: {ech.trace.date_du_jour.isoformat()}.\n"
            f"Commune selected by the application (the tools search it only): {noms}.\n"
            f"<question>\n{question}\n</question>"
        )

    # --- 2. Loop and 3. final JSON ---

    def _appeler(self, ech: _Echange, role: RoleLLM, outils_permis: bool) -> ReponseClient:
        """Make one LLM call with the whole history, and record it.

        The spending cap is checked first, with what this question has already
        spent: one call may go over the cap, but no call starts above it. The
        response is appended to the history (the next call sends it back) and
        an `EtapeLLM` with tokens, cost and duration enters the trace.

        Args:
            ech: state of the current question; its history is sent.
            role: why this call is made (`tour`, `dernier_tour`,
                `reformulation`, `correction`), for the trace.
            outils_permis: False forbids tool calls (`tool_choice` "none").

        Raises:
            _Interruption: `plafond_atteint`, or `llm_indisponible` when the
                provider fails.
        """
        if self._journal.plafond_atteint(ech.trace.cout_plafond_usd):
            raise _Interruption("plafond_atteint")
        debut = time.perf_counter()
        try:
            r = self._client.creer(
                RequeteLLM(
                    systeme=self._systeme,
                    messages=list(ech.messages),
                    outils=self._definitions,
                    outils_permis=outils_permis,
                    format_reponse=self._format,
                    max_tokens=MAX_TOKENS,
                )
            )
        except LimiteFournisseurAtteinte as e:
            raise _Interruption("plafond_atteint") from e
        except ConfigurationInvalide as e:
            raise _Interruption("configuration_invalide") from e
        except ErreurClientLLM as e:
            raise _Interruption("llm_indisponible") from e
        ech.messages.append(r)
        ech.ajouter(
            EtapeLLM(
                role=role,
                modele=self._modele,
                entree=r.usage.entree,
                sortie=r.usage.sortie,
                lecture_cache=r.usage.lecture_cache,
                ecriture_cache=r.usage.ecriture_cache,
                cout_usd=self._tarifs.cout(self._modele, r.usage),
                cout_plafond_usd=self._tarifs.cout_plafond(self._modele, r.usage),
                outils_demandes=[a.nom for a in r.appels_outils],
                arret=r.arret,
                duree_s=round(time.perf_counter() - debut, 3),
            )
        )
        return r

    def _boucle(self, ech: _Echange) -> ReponseLLM:
        """The agent loop: let the LLM search, then read its final answer.

        A **turn** is one LLM call. In one turn, the LLM may ask for several
        tools at once: they all run, their results go back in a single
        message, and it counts as one turn. At most `MAX_TOURS_OUTILS` turns
        with tools, then one last call with tools forbidden, so the LLM must
        answer with what it has found. The loop is therefore bounded: at most
        4 + 1 calls, plus one reformulation if the final JSON is invalid.

        Raises:
            _Interruption: `sortie_invalide` when the final JSON is still
                invalid after the reformulation, or when tools are asked for
                on the last turn.
        """
        tours = 0
        while True:
            permis = tours < MAX_TOURS_OUTILS
            if not permis:
                # Same rules on the forced turn: answer with what is citable.
                ech.trace.budget_epuise = True
            r = self._appeler(ech, "tour" if permis else "dernier_tour", permis)
            if not r.appels_outils:
                break
            if not permis:
                # Defensive: the API should make this impossible (tool_choice
                # "none"), but if the prohibition is ever ignored (adapter bug,
                # API change, fallback of §11), stopping here prevents an
                # endless, costly loop. No reformulation: the history would end
                # with a tool call without result, which the API rejects.
                raise _Interruption("sortie_invalide")
            tours += 1
            ech.messages.append(ResultatsOutils([self._executer(ech, a) for a in r.appels_outils]))
        reponse, erreur = self._lire(r)
        if reponse is not None:
            return reponse
        ech.messages.append(MessageUtilisateur(MESSAGE_REFORMULATION.format(erreur=erreur)))
        reponse, _ = self._lire(self._appeler(ech, "reformulation", False))
        if reponse is None:
            raise _Interruption("sortie_invalide")
        return reponse

    def _executer(self, ech: _Echange, appel: AppelOutil) -> ResultatOutil:
        debut = time.perf_counter()
        res = self._outils.executer(appel, ech.communes, ech.trace.date_du_jour)
        for f in res.points_marques:
            ech.marques.setdefault(f.point_id, f)
        ech.ajouter(
            EtapeOutil(
                nom=appel.nom,
                arguments=appel.arguments,
                nb_resultats=res.nb_resultats,
                point_ids=res.point_ids,
                points_marques=[f.point_id for f in res.points_marques],
                familles=res.familles,
                erreur=res.erreur,
                duree_s=round(time.perf_counter() - debut, 3),
            )
        )
        return ResultatOutil(appel_id=appel.id, contenu=res.contenu, erreur=res.erreur is not None)

    # --- 4. and 5. Checks and response ---

    def _traiter(self, ech: _Echange, llm: ReponseLLM, correction_faite: bool) -> ReponseFinale:
        reponse: ReponseFinale
        match llm:
            case RefusLLM():
                reponse = self._refus(ech, llm)
            case AideReformulerLLM():
                reponse = self._aide(ech, llm)
            case ReponseCourteLLM() | ChronologieLLM():
                reponse = self._citee(ech, llm, correction_faite)
        if llm.question_pas_en_francais:
            reponse.avis_langue = AVIS_LANGUE
        return reponse

    def _refus(self, ech: _Echange, llm: RefusLLM) -> Refus:
        orientation = None
        if llm.orientation_id is not None:
            if llm.motif not in MOTIFS_AVEC_ORIENTATION:
                ech.retirer("orientation_id", f"interdit pour le motif {llm.motif}")
            elif llm.orientation_id not in self._orientation:
                ech.retirer("orientation_id", f"identifiant inconnu : {llm.orientation_id[:80]}")
            else:
                orientation = self._orientation[llm.orientation_id]
        sujet = llm.sujet
        if sujet is not None:
            raison = None
            if llm.motif != "opinion":
                raison = f"sujet ignoré pour le motif {llm.motif}"
            elif len(sujet) > MAX_CARACTERES_SUJET:
                raison = f"plus de {MAX_CARACTERES_SUJET} caractères"
            elif self._extrait_du_prompt(sujet):
                raison = "extrait du prompt système"
            if raison:
                ech.retirer("sujet", raison)
                sujet = None
        if llm.motif == "rien_de_pertinent" and not self._a_cherche(ech):
            ech.trace.refus_sans_recherche = True
        # Not covered: show everything that is covered.
        communes = None if llm.motif == "non_couvert" else ech.communes
        return refus(
            llm.motif,
            couverture=resume_couverture(self._couverture, communes),
            orientation=orientation,
            sujet=sujet,
        )

    def _aide(self, ech: _Echange, llm: AideReformulerLLM) -> AideReformuler:
        """Help to rephrase a vague question, with themes taken from the corpus only.

        Applies the "never invent" principle to the suggested themes: the citizen
        only sees subjects that the chosen commune has really dealt with. The
        subjects ("matières") are the classification published by the communes
        on Délibérations.be, not something the LLM can make up.

        Args:
            ech: state of the current question (communes, trace).
            llm: the LLM's answer, with its suggested themes.

        Returns:
            The help message, with up to `MAX_THEMES` themes.
        """
        # Most frequent first: the fallback below offers the most useful subjects.
        presentes = matieres_par_frequence(
            p for p in self._corpus.points.values() if self._commune_de(p) in ech.communes
        )
        # Matching ignores case, accents and surrounding spaces only: a theme
        # that is not exactly a subject of the commune is an invention.
        par_cle = {sans_accents(m): m for m in presentes}
        themes: list[str] = []
        for theme in llm.themes_proposes:
            matiere = par_cle.get(sans_accents(theme.strip()))
            if matiere is None:
                ech.retirer("themes_proposes", f"absent des matières : {theme[:80]}")
            elif matiere not in themes:
                themes.append(matiere)
        # No theme survived: fall back on the commune's most frequent subjects.
        return aide_reformuler(
            resume_couverture(self._couverture, ech.communes), (themes or presentes)[:MAX_THEMES]
        )

    def _citee(
        self, ech: _Echange, llm: ReponseCourteLLM | ChronologieLLM, correction_faite: bool
    ) -> ReponseFinale:
        if isinstance(llm, ChronologieLLM) and ech.marques and not correction_faite:
            return self._chronologie_imposee(ech, llm)
        elements = llm.affirmations if isinstance(llm, ReponseCourteLLM) else llm.entrees
        gardees, a_corriger = self._verifier(ech, elements, essai=2 if correction_faite else 1)
        if a_corriger and not correction_faite:
            ech.trace.essai_correctif = True
            ech.messages.append(
                MessageUtilisateur(MESSAGE_CORRECTION.format(problemes="\n".join(a_corriger)))
            )
            corrigee, _ = self._lire(self._appeler(ech, "correction", False))
            if corrigee is not None and not gardees:
                return self._traiter(ech, corrigee, correction_faite=True)
            # From here on, a verified statement is worth more than a refusal,
            # a help message or a correction where nothing could be verified.
            if isinstance(corrigee, ReponseCourteLLM | ChronologieLLM):
                reponse = self._traiter(ech, corrigee, correction_faite=True)
                if not isinstance(reponse, Refus):
                    return reponse
                ech.retirer("correction", "aucune affirmation vérifiée dans la correction")
            elif corrigee is not None:
                ech.retirer("correction", f"réponse de type {corrigee.type} ignorée")
            # Otherwise the survivors of the first answer stand.
        if not gardees:
            return self._citation_non_verifiee(ech, elements)
        couverture = ligne_couverture(self._couverture, ech.communes, self._corpus)
        if isinstance(llm, ReponseCourteLLM):
            return ReponseCourte(
                message=message_reponse_courte(), affirmations=gardees, couverture=couverture
            )
        return self._chronologie(ech, gardees)

    def _chronologie(self, ech: _Echange, entrees: list[Affirmation]) -> Chronologie:
        entrees.sort(key=lambda a: max((c.date, c.numero) for c in a.citations), reverse=True)
        return Chronologie(
            message=message_chronologie(entrees, self._couverture, ech.communes),
            entrees=entrees,
            couverture=ligne_couverture(self._couverture, ech.communes, self._corpus),
        )

    def _chronologie_imposee(self, ech: _Echange, llm: ChronologieLLM) -> ReponseFinale:
        """A chronology where every marked point has an entry (option C).

        The LLM's entries are verified as usual; a marked point without a
        verified entry is asked for in one complement call (with the problems
        of the removed unmarked entries, so there is one extra call at most);
        what is still missing gets an entry built by the code. Entries the LLM
        chose outside the marked points are kept.
        """
        gardees, a_corriger = self._verifier(ech, llm.entrees, essai=1)
        entrees: dict[str, Affirmation] = {}
        self._ajouter_entrees(ech, entrees, gardees)
        manquants = [pid for pid in ech.marques if pid not in entrees]
        if manquants:
            # Unmarked entries removed by the check may come back corrected.
            demandes = {*manquants, *(e.point_id for e in llm.entrees)} - entrees.keys()
            complement = self._complement(ech, manquants, a_corriger)
            if complement is not None:
                retenues: list[EntreeLLM] = []
                for entree in complement.entrees:
                    if entree.point_id in demandes:
                        retenues.append(entree)
                    else:
                        ech.retirer("complement", f"point non demandé : {entree.point_id[:80]}")
                gardees, _ = self._verifier(ech, retenues, essai=2)
                self._ajouter_entrees(ech, entrees, gardees)
            secours = [pid for pid in manquants if pid not in entrees]
            if secours:
                for pid in secours:
                    entree_secours = self._entree_secours(ech.marques[pid])
                    if entree_secours is not None:
                        entrees[pid] = entree_secours
                ech.ajouter(EtapeSecours(point_ids=secours))
        if not entrees:
            return self._citation_non_verifiee(ech, llm.entrees)
        return self._chronologie(ech, list(entrees.values()))

    @staticmethod
    def _ajouter_entrees(
        ech: _Echange, entrees: dict[str, Affirmation], gardees: list[Affirmation]
    ) -> None:
        """One entry per point: the first one stays, a later one is removed."""
        for affirmation in gardees:
            pid = affirmation.citations[0].point_id
            if pid in entrees:
                ech.retirer("entree", f"deuxième entrée pour le point {pid[:80]}")
            else:
                entrees[pid] = affirmation

    def _complement(
        self, ech: _Echange, manquants: list[str], a_corriger: list[str]
    ) -> ChronologieLLM | None:
        """The complement call; None when it cannot be made or read.

        A provider failure or the spending cap does not stop the answer here:
        the safety net builds the missing entries without the LLM.
        """
        ech.messages.append(
            MessageUtilisateur(
                MESSAGE_COMPLEMENT.format(
                    points="\n".join(f"- {self._vers_alias(pid)}" for pid in manquants),
                    problemes="\n".join(a_corriger) or "- none",
                )
            )
        )
        try:
            r = self._appeler(ech, "complement", False)
        except _Interruption as e:
            ech.retirer("complement", f"appel impossible : {e.code}")
            return None
        complement, erreur = self._lire(r)
        if not isinstance(complement, ChronologieLLM):
            raison = erreur or f"réponse de type {complement.type if complement else '?'}"
            ech.retirer("complement", raison[:200])
            return None
        return complement

    def _entree_secours(self, fragment: Fragment) -> Affirmation | None:
        """Entry built by the code: official title, official passage, no summary."""
        point = self._corpus.points.get(fragment.point_id)
        extrait = extrait_de_secours(point, fragment.texte) if point else None
        if point is None or extrait is None:
            return None
        return Affirmation(
            texte=texte_entree_secours(point.intitule),
            citations=[self._citation(point, extrait)],
            redigee=False,
        )

    def _verifier(
        self, ech: _Echange, elements: Sequence[AffirmationLLM], essai: Literal[1, 2]
    ) -> tuple[list[Affirmation], list[str]]:
        """Kept statements, and what to tell the LLM in the correction call."""
        recuperes = set(ech.trace.points_recuperes)
        gardees: list[Affirmation] = []
        a_corriger: list[str] = []
        retirees: list[SourceRetiree] = []
        affirmations_retirees: list[RaisonRetrait] = []
        verifiees = courts = 0
        sans_recuperation: list[str] = []
        for element in elements:
            if self._extrait_du_prompt(element.texte):
                affirmations_retirees.append("extrait_du_prompt")  # never asked again
                continue
            if len(element.texte) > MAX_CARACTERES_AFFIRMATION:
                affirmations_retirees.append("affirmation_trop_longue")
                a_corriger.append(
                    f"- statement longer than {MAX_CARACTERES_AFFIRMATION} characters: "
                    f"{element.texte[:80]!r}…"
                )
                continue
            citations: list[Citation] = []
            for source in element.sources:
                if isinstance(element, EntreeLLM) and source.point_id != element.point_id:
                    retirees.append(
                        SourceRetiree(
                            point_id=source.point_id, passage=source.passage, raison="autre_point"
                        )
                    )
                    a_corriger.append(
                        f"- autre_point: source point_id={self._vers_alias(source.point_id)!r} "
                        f"in the entry of point_id={self._vers_alias(element.point_id)!r}"
                    )
                    continue
                point = self._corpus.points.get(source.point_id)
                extrait = trouver_extrait(point, source.passage) if point else None
                if point is None or extrait is None:
                    raison: RaisonRetrait = (
                        "point_inconnu"
                        if point is None
                        else "passage_trop_long"
                        if compter_mots(source.passage) > MAX_MOTS
                        else "passage_introuvable"
                    )
                    retirees.append(
                        SourceRetiree(
                            point_id=source.point_id, passage=source.passage, raison=raison
                        )
                    )
                    a_corriger.append(
                        f"- {raison}: point_id={self._vers_alias(source.point_id)!r}, "
                        f"passage={source.passage[:300]!r}"
                    )
                    continue
                verifiees += 1
                courts += extrait.court
                if point.id not in recuperes:
                    sans_recuperation.append(point.id)
                citations.append(self._citation(point, extrait))
            if not citations:
                affirmations_retirees.append("affirmation_sans_source")
                if not element.sources:
                    a_corriger.append(f"- statement without source: {element.texte[:80]!r}")
                continue
            titre = self._titre(ech, element) if isinstance(element, EntreeLLM) else None
            gardees.append(Affirmation(texte=element.texte, citations=citations, titre=titre))
        ech.ajouter(
            EtapeVerification(
                essai=essai,
                sources_verifiees=verifiees,
                sources_retirees=retirees,
                affirmations_gardees=len(gardees),
                affirmations_retirees=affirmations_retirees,
                passages_courts=courts,
                cites_sans_recuperation=sans_recuperation,
            )
        )
        return gardees, a_corriger

    def _citation(self, point: Point, extrait: Extrait) -> Citation:
        seance = self._corpus.seance_de(point)
        return Citation(
            point_id=point.id,
            institution=institution(seance.commune),
            commune=seance.commune,
            seance_id=seance.id,
            date=seance.date,
            numero=point.numero,
            intitule=point.intitule,
            statut=seance.statut,
            url=point.url,
            extrait=extrait.texte,
            paragraphe=extrait.paragraphe,
            debut=extrait.debut,
            fin=extrait.fin,
            court=extrait.court,
        )

    def _titre(self, ech: _Echange, entree: EntreeLLM) -> str | None:
        """The short label of a chronology entry; removed alone, the entry stays."""
        titre = entree.titre.strip()
        raison = None
        if not titre:
            raison = "vide"
        elif len(titre) > MAX_CARACTERES_TITRE:
            raison = f"plus de {MAX_CARACTERES_TITRE} caractères"
        elif self._extrait_du_prompt(titre):
            raison = "extrait du prompt système"
        if raison:
            ech.retirer("titre", raison)
            return None
        return titre

    def _citation_non_verifiee(self, ech: _Echange, elements: Sequence[AffirmationLLM]) -> Refus:
        """Links to the points the LLM tried to cite, then to the retrieved ones."""
        cites = [s.point_id for e in elements for s in e.sources]
        candidats = dict.fromkeys([*cites, *ech.trace.points_recuperes])
        points = [self._corpus.points[i] for i in candidats if i in self._corpus.points]
        return refus(
            "citation_non_verifiee",
            couverture=resume_couverture(self._couverture, ech.communes),
            points=[
                PointConsulte(
                    point_id=p.id,
                    intitule=p.intitule,
                    date=self._corpus.seance_de(p).date,
                    url=p.url,
                )
                for p in points[:MAX_POINTS_CONSULTES]
            ],
        )

    # --- Helpers ---

    def _lire(self, r: ReponseClient) -> tuple[ReponseLLM | None, str]:
        """The final answer with canonical point ids, or why it cannot be read."""
        reponse, erreur = _lire(r)
        return (self._traduire(reponse) if reponse is not None else None), erreur

    def _traduire(self, llm: ReponseLLM) -> ReponseLLM:
        """Aliases written by the LLM -> canonical point ids (D8).

        An unknown alias is kept as written: the check then removes it as
        `point_inconnu`, like an invented id.
        """

        def sources(element: AffirmationLLM) -> list[SourceLLM]:
            return [
                SourceLLM(point_id=self._vers_point(s.point_id), passage=s.passage)
                for s in element.sources
            ]

        match llm:
            case ReponseCourteLLM():
                return llm.model_copy(
                    update={
                        "affirmations": [
                            a.model_copy(update={"sources": sources(a)}) for a in llm.affirmations
                        ]
                    }
                )
            case ChronologieLLM():
                return llm.model_copy(
                    update={
                        "entrees": [
                            e.model_copy(
                                update={
                                    "point_id": self._vers_point(e.point_id),
                                    "sources": sources(e),
                                }
                            )
                            for e in llm.entrees
                        ]
                    }
                )
        return llm

    def _vers_point(self, identifiant: str) -> str:
        return self._point_par_alias.get(identifiant, identifiant)

    def _vers_alias(self, point_id: str) -> str:
        return self._alias.get(point_id, point_id)

    def _commune_de(self, point: Point) -> str:
        return self._corpus.seance_de(point).commune

    def _extrait_du_prompt(self, texte: str) -> bool:
        """True when the text repeats 8 consecutive words of the system prompt.

        Protection against a leak of the prompt. Both texts are cut into runs
        of 8 words (`sequences_de_mots`, accents and case ignored); the runs of the
        prompt are computed once, in `__init__`. One run in common is enough.
        """
        return not self._sequences_prompt.isdisjoint(sequences_de_mots(texte))

    @staticmethod
    def _a_cherche(ech: _Echange) -> bool:
        return any(
            isinstance(e, EtapeOutil) and e.nom in OUTILS_DE_RECHERCHE and e.erreur is None
            for e in ech.trace.etapes
        )

    # --- 6. Cost log ---

    def _journaliser(
        self,
        trace: Trace,
        maintenant: dt.datetime,
        debut: float,
        origine: Origine,
        campagne: str | None,
        issue: TypeReponse | CodeErreur,
    ) -> None:
        """Write the cost log line of the question (counts only, never content).

        Args:
            trace: the trace; its LLM steps give the calls and their costs.
            maintenant: when the question arrived.
            debut: `time.perf_counter()` at the start, for the duration.
            origine: who asked (API, command line, evaluation).
            campagne: evaluation campaign name, if any.
            issue: response type, or error code.
        """
        trace.duree_s = round(time.perf_counter() - debut, 3)
        self._journal.ajouter(
            LigneQuestion(
                horodatage=maintenant,
                origine=origine,
                campagne=campagne,
                modele=self._modele,
                appels=[
                    AppelJournal(
                        modele=e.modele,
                        entree=e.entree,
                        sortie=e.sortie,
                        lecture_cache=e.lecture_cache,
                        ecriture_cache=e.ecriture_cache,
                        cout_usd=e.cout_usd,
                        cout_plafond_usd=e.cout_plafond_usd,
                    )
                    for e in trace.appels_llm
                ],
                cout_usd=trace.cout_usd,
                cout_plafond_usd=trace.cout_plafond_usd,
                duree_s=trace.duree_s,
                issue=issue,
                motif=trace.motif,
            )
        )


def _lire(r: ReponseClient) -> tuple[ReponseLLM | None, str]:
    """The final answer, or why it cannot be read."""
    if r.arret != "end_turn":
        return None, f"stop_reason {r.arret}"
    try:
        return ADAPTATEUR_LLM.validate_json(r.texte), ""
    except ValidationError as e:
        return None, f"{e.error_count()} validation error(s): {str(e)[:500]}"

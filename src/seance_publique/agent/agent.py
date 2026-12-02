"""`Agent.repondre`: one question in, one verified response out (ADR 0003).

Order of the work, all of it in code except the LLM calls:
1. limits on the question, commune of the question (§5 bis: `ChoixCommune`
   without any LLM call when none is found);
2. the loop: at most 4 turns with tools, then one call without tools;
3. reading the final JSON (one reformulation call if it is invalid);
4. checks: every source found word for word in its point (`trouver_extrait`),
   limits per element, ids and free text; one correction call if a source
   was removed; `citation_non_verifiee` if nothing survives;
5. `Citation`s built from the corpus, chronology sorted, messages composed
   from the templates, coverage line added;
6. one line in the cost log, whatever the outcome.

The spending cap is checked before every LLM call.
"""

from __future__ import annotations

import datetime as dt
import re
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from pydantic import ValidationError

from seance_publique.agent.client import (
    AppelOutil,
    ClientLLM,
    ErreurClientLLM,
    Message,
    MessageUtilisateur,
    ReponseClient,
    RequeteLLM,
    ResultatOutil,
    ResultatsOutils,
)
from seance_publique.agent.commune import detecter_communes
from seance_publique.agent.outils import Outils, Rechercheur, definitions_outils
from seance_publique.agent.prompt import MESSAGE_CORRECTION, MESSAGE_REFORMULATION, PROMPT_SYSTEME
from seance_publique.agent.trace import (
    Etape,
    EtapeCommune,
    EtapeLLM,
    EtapeOutil,
    EtapeRetrait,
    EtapeVerification,
    RaisonRetrait,
    RoleLLM,
    SourceRetiree,
    Trace,
)
from seance_publique.corpus import Corpus, Couverture, Point, institution, matieres_presentes
from seance_publique.couts import AppelJournal, JournalCouts, LigneQuestion, Origine, Tarifs
from seance_publique.orientation import LigneOrientation
from seance_publique.recherche.expansion import sans_accents
from seance_publique.reponses import (
    ADAPTATEUR_LLM,
    AVIS_LANGUE,
    MAX_CARACTERES_AFFIRMATION,
    MAX_CARACTERES_QUESTION,
    MAX_CARACTERES_SUJET,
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
    PointConsulte,
    Refus,
    RefusLLM,
    ReponseAPI,
    ReponseCourte,
    ReponseCourteLLM,
    ReponseLLM,
    aide_reformuler,
    ligne_couverture,
    message_choix_commune,
    refus,
    resume_couverture,
    schema_reponse_llm,
)
from seance_publique.verification import MAX_MOTS, Extrait, compter_mots, trouver_extrait

MAX_TOURS_OUTILS = 4
MAX_TOKENS = 16_000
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

    def __init__(self, code: CodeErreur, trace: Trace):
        super().__init__(MESSAGES_ERREUR[code])
        self.code = code
        self.message = MESSAGES_ERREUR[code]
        self.trace = trace


class _Interruption(Exception):
    def __init__(self, code: CodeErreur):
        super().__init__(code)
        self.code: CodeErreur = code


@dataclass
class _Echange:
    """State of one question while the agent works on it."""

    trace: Trace
    on_etape: ObservateurEtape | None
    communes: list[str] = field(default_factory=list)
    messages: list[Message] = field(default_factory=list)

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


def _sequences(texte: str) -> set[tuple[str, ...]]:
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
        horloge: Callable[[], dt.datetime] = _maintenant,
        systeme: str = PROMPT_SYSTEME,
    ):
        self._client = client
        self._corpus = corpus
        self._couverture = couverture
        self._orientation = {ligne.id: ligne for ligne in orientation}
        self._journal = journal
        self._tarifs = tarifs
        self._modele = modele
        self._horloge = horloge
        self._systeme = systeme
        self._sequences_prompt = _sequences(systeme)
        self._outils = Outils(recherche, couverture, corpus.matieres(), orientation)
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
        """`commune` (slug) takes precedence over detection in the question.

        Raises `ErreurAgent` on a technical failure; its trace is attached.
        """
        debut = time.perf_counter()
        maintenant = self._horloge()
        ech = _Echange(Trace(modele=self._modele, date_du_jour=maintenant.date()), on_etape)
        try:
            reponse = self._repondre(ech, question.strip(), commune)
        except _Interruption as e:
            ech.trace.erreur = e.code
            self._journaliser(ech.trace, maintenant, debut, origine, campagne, issue=e.code)
            raise ErreurAgent(e.code, ech.trace) from e
        ech.trace.type_reponse = reponse.type
        ech.trace.motif = reponse.motif if isinstance(reponse, Refus) else None
        self._journaliser(ech.trace, maintenant, debut, origine, campagne, issue=reponse.type)
        return Resultat(reponse=reponse, coulisses=ech.trace)

    # --- 1. Question and commune ---

    def _repondre(
        self, ech: _Echange, question: str, commune: str | None
    ) -> ReponseFinale | ChoixCommune:
        if not question:
            raise _Interruption("question_vide")
        if len(question) > MAX_CARACTERES_QUESTION:
            raise _Interruption("question_trop_longue")
        couvertes = [c.commune for c in self._couverture.communes]
        if commune is not None:
            if commune not in couvertes:
                raise _Interruption("commune_inconnue")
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
                raise _Interruption("sortie_invalide")  # tool calls although forbidden
            tours += 1
            ech.messages.append(ResultatsOutils([self._executer(ech, a) for a in r.appels_outils]))
        reponse, erreur = _lire(r)
        if reponse is not None:
            return reponse
        ech.messages.append(MessageUtilisateur(MESSAGE_REFORMULATION.format(erreur=erreur)))
        reponse, _ = _lire(self._appeler(ech, "reformulation", False))
        if reponse is None:
            raise _Interruption("sortie_invalide")
        return reponse

    def _executer(self, ech: _Echange, appel: AppelOutil) -> ResultatOutil:
        debut = time.perf_counter()
        res = self._outils.executer(appel, ech.communes, ech.trace.date_du_jour)
        ech.ajouter(
            EtapeOutil(
                nom=appel.nom,
                arguments=appel.arguments,
                nb_resultats=res.nb_resultats,
                point_ids=res.point_ids,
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
        presentes = matieres_presentes(
            p for p in self._corpus.points.values() if self._commune_de(p) in ech.communes
        )
        par_cle = {sans_accents(m): m for m in presentes}
        themes: list[str] = []
        for theme in llm.themes_proposes:
            matiere = par_cle.get(sans_accents(theme.strip()))
            if matiere is None:
                ech.retirer("themes_proposes", f"absent des matières : {theme[:80]}")
            elif matiere not in themes:
                themes.append(matiere)
        return aide_reformuler(
            resume_couverture(self._couverture, ech.communes), (themes or presentes)[:MAX_THEMES]
        )

    def _citee(
        self, ech: _Echange, llm: ReponseCourteLLM | ChronologieLLM, correction_faite: bool
    ) -> ReponseFinale:
        elements = llm.affirmations if isinstance(llm, ReponseCourteLLM) else llm.entrees
        gardees, a_corriger = self._verifier(ech, elements, essai=2 if correction_faite else 1)
        if a_corriger and not correction_faite:
            ech.trace.essai_correctif = True
            ech.messages.append(
                MessageUtilisateur(MESSAGE_CORRECTION.format(problemes="\n".join(a_corriger)))
            )
            corrigee, _ = _lire(self._appeler(ech, "correction", False))
            if corrigee is not None:
                return self._traiter(ech, corrigee, correction_faite=True)
            # Invalid correction: the survivors of the first answer stand.
        if not gardees:
            return self._citation_non_verifiee(ech, elements)
        couverture = ligne_couverture(self._couverture, ech.communes, self._corpus)
        if isinstance(llm, ReponseCourteLLM):
            return ReponseCourte(affirmations=gardees, couverture=couverture)
        gardees.sort(key=lambda a: max((c.date, c.numero) for c in a.citations), reverse=True)
        return Chronologie(entrees=gardees, couverture=couverture)

    def _verifier(
        self, ech: _Echange, elements: Sequence[AffirmationLLM], essai: int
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
                        f"- {raison}: point_id={source.point_id!r}, "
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
            gardees.append(Affirmation(texte=element.texte, citations=citations))
        ech.ajouter(
            EtapeVerification(
                essai=2 if essai == 2 else 1,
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

    def _commune_de(self, point: Point) -> str:
        return self._corpus.seance_de(point).commune

    def _extrait_du_prompt(self, texte: str) -> bool:
        return not self._sequences_prompt.isdisjoint(_sequences(texte))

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
        issue: str,
    ) -> None:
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

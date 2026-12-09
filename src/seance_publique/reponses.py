"""Structured responses in two layers, and every text the citizen reads.

- LLM layer (`ReponseLLM`): what the model returns, sources = `{point_id,
  passage}`. Pydantic checks the structure only; the limits on each element
  (passage of 80 words, statement of 300 characters, `orientation_id` on a
  reason that forbids it, `sujet` of 80 characters) remove that element, not
  the whole response (validated by Benj on 2 Dec. 2026).
- API layer (`ReponseAPI`): sources replaced by `Citation`s built by the
  code from the corpus, messages composed by the code from fixed templates.

All templates live here (refusals ticket, decision 11): French, « vous »,
short sentences, no jargon.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Sequence
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from seance_publique.corpus import Corpus, Couverture, Statut, de_nom, nom_commune
from seance_publique.orientation import LigneOrientation, Niveau

# Validated limits (injection ticket, decisions 3 and 5; refusals ticket, 7).
MAX_CARACTERES_AFFIRMATION = 300
MAX_CARACTERES_SUJET = 80
MAX_CARACTERES_TITRE = 80  # short label of a chronology entry (Benj, 5 Dec. 2026)
MAX_CARACTERES_QUESTION = 500

# --- LLM layer ---

MotifLLM = Literal["non_couvert", "rien_de_pertinent", "personne_privee", "opinion"]
MOTIFS_AVEC_ORIENTATION: frozenset[str] = frozenset({"non_couvert", "rien_de_pertinent"})


class _ModeleLLM(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SourceLLM(_ModeleLLM):
    point_id: str
    passage: str


class AffirmationLLM(_ModeleLLM):
    texte: str
    sources: list[SourceLLM]


class ReponseCourteLLM(_ModeleLLM):
    type: Literal["reponse_courte"]
    question_pas_en_francais: bool
    affirmations: list[AffirmationLLM]


class EntreeLLM(AffirmationLLM):
    """A chronology entry: one point, its statement and a short label.

    `point_id` names the point the entry is about; its sources must come from
    that point (option C: the code knows which marked points have an entry).
    """

    point_id: str
    titre: str


class ChronologieLLM(_ModeleLLM):
    type: Literal["chronologie"]
    question_pas_en_francais: bool
    entrees: list[EntreeLLM]


class RefusLLM(_ModeleLLM):
    type: Literal["refus"]
    question_pas_en_francais: bool
    motif: MotifLLM
    orientation_id: str | None
    sujet: str | None


class AideReformulerLLM(_ModeleLLM):
    type: Literal["aide_reformuler"]
    question_pas_en_francais: bool
    themes_proposes: list[str]


ReponseLLM = Annotated[
    ReponseCourteLLM | ChronologieLLM | RefusLLM | AideReformulerLLM,
    Field(discriminator="type"),
]
ADAPTATEUR_LLM: TypeAdapter[ReponseLLM] = TypeAdapter(ReponseLLM)


def schema_reponse_llm() -> dict[str, object]:
    """JSON schema of the LLM layer, for `output_config.format` (E5 adapts it)."""
    return ADAPTATEUR_LLM.json_schema()


# --- API layer ---

Motif = Literal[
    "non_couvert", "rien_de_pertinent", "personne_privee", "opinion", "citation_non_verifiee"
]


class Citation(BaseModel):
    """Built by the code from the corpus; `extrait` is the official text."""

    point_id: str
    institution: str
    commune: str
    seance_id: str
    date: dt.date
    numero: int
    intitule: str
    statut: Statut
    url: str
    extrait: str
    paragraphe: int  # index of the paragraph where the excerpt starts (Vérifier)
    debut: int  # offsets in the point's full text
    fin: int
    court: bool  # fewer than 5 words: kept, flagged


class Affirmation(BaseModel):
    texte: str
    citations: list[Citation]
    # Chronology entries only; None when the LLM's label was removed (too long…)
    # and for the entries built by the code.
    titre: str | None = None
    # False: entry built by the code for a marked point (official title and
    # passage), because the LLM gave no verified entry for it.
    redigee: bool = True


class ReponseCourte(BaseModel):
    type: Literal["reponse_courte"] = "reponse_courte"
    message: str  # fixed template, written by the code (never by the LLM)
    affirmations: list[Affirmation]
    couverture: str
    avis_langue: str | None = None


class Chronologie(BaseModel):
    type: Literal["chronologie"] = "chronologie"
    message: str  # fixed template, written by the code (never by the LLM)
    entrees: list[Affirmation]  # most recent first
    couverture: str
    avis_langue: str | None = None


class PointConsulte(BaseModel):
    point_id: str
    intitule: str
    date: dt.date
    url: str


class Refus(BaseModel):
    type: Literal["refus"] = "refus"
    motif: Motif
    message: str
    orientation: LigneOrientation | None = None
    points_consultes: list[PointConsulte] = []
    avis_langue: str | None = None


class AideReformuler(BaseModel):
    type: Literal["aide_reformuler"] = "aide_reformuler"
    message: str
    themes: list[str]
    avis_langue: str | None = None


class CommuneProposee(BaseModel):
    commune: str  # slug, sent back in the `commune` field
    nom: str


class ChoixCommune(BaseModel):
    """No covered commune found in the question: no LLM call (§5 bis)."""

    type: Literal["choix_commune"] = "choix_commune"
    message: str
    communes: list[CommuneProposee]


ReponseAPI = Annotated[
    ReponseCourte | Chronologie | Refus | AideReformuler | ChoixCommune,
    Field(discriminator="type"),
]
TypeReponse = Literal["reponse_courte", "chronologie", "refus", "aide_reformuler", "choix_commune"]


# --- Templates ---

MOIS = [
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
]


def date_fr(d: dt.date) -> str:
    jour = "1er" if d.day == 1 else str(d.day)
    return f"{jour} {MOIS[d.month - 1]} {d.year}"


def resume_couverture(couverture: Couverture, communes: Sequence[str] | None = None) -> str:
    """« conseil communal de Hannut (11 séances, du … au …) », per commune."""
    parties = [
        f"conseil communal {de_nom(c.nom)} ({c.nb_seances} séance{'s' if c.nb_seances > 1 else ''}, du "
        f"{date_fr(c.premiere_seance)} au {date_fr(c.derniere_seance)})"
        for c in couverture.communes
        if communes is None or c.commune in communes
    ]
    return " ; ".join(parties)


def ligne_couverture(couverture: Couverture, communes: Sequence[str], corpus: Corpus) -> str:
    """Line under every cited answer and chronology (refusals ticket, 3)."""
    ligne = f"Documents disponibles : {resume_couverture(couverture, communes)}."
    incompletes = [
        s
        for c in couverture.communes
        if c.commune in communes
        for s in (corpus.seances[i] for i in c.seances_incompletes)
    ]
    if incompletes:
        # The commune name only when the question covers several communes.
        dates = ", ".join(
            date_fr(s.date) + (f" ({nom_commune(s.commune)})" if len(communes) > 1 else "")
            for s in incompletes
        )
        ligne += (
            f" Séances incomplètes (des points annoncés ne sont pas publiés sur le site) : {dates}."
        )
    return ligne


MESSAGE_REPONSE_COURTE = (
    "Voici ce que disent les documents officiels. Chaque affirmation renvoie à sa "
    "source, que vous pouvez vérifier dans le panneau « Sources »."
)
MESSAGE_CHRONOLOGIE = (
    "J'ai trouvé {nombre} {institutions} sur ce sujet, du {premiere} au {derniere}. "
    "Ils sont listés de la plus récente à la plus ancienne ; le passage officiel de "
    "chacun est dans le panneau « Chronologie »."
)
# The chronology lists what the LLM retained, not every point of the corpus:
# the wording states where it stops, without claiming nothing came later.
MESSAGE_CHRONOLOGIE_ARRET = (
    " La chronologie s'arrête au {derniere} ; la séance la plus récente disponible "
    "date du {seance_la_plus_recente}."
)


# Entry built by the code for a marked point the LLM gave no verified entry for.
TEXTE_ENTREE_SECOURS = "Point à l'ordre du jour : « {intitule} »."


def texte_entree_secours(intitule: str) -> str:
    return TEXTE_ENTREE_SECOURS.format(intitule=intitule)


def message_reponse_courte() -> str:
    return MESSAGE_REPONSE_COURTE


def message_chronologie(
    entrees: Sequence[Affirmation], couverture: Couverture, communes: Sequence[str]
) -> str:
    """Introduction of a chronology, with the dates of its entries (Benj, 5 Dec. 2026).

    Args:
        entrees: verified entries, most recent first (each one has a citation).
        couverture: coverage register, for the most recent session available.
        communes: communes of the question.

    Returns:
        The message shown above the entries.
    """
    dates = [c.date for e in entrees for c in e.citations]
    points = {c.point_id for e in entrees for c in e.citations}
    nombre = f"{len(points)} point{'s' if len(points) > 1 else ''}"
    noms = [nom_commune(c) for c in communes]
    institutions = (
        f"du conseil communal {de_nom(noms[0])}"
        if len(noms) == 1
        else f"des conseils communaux {de_nom(', '.join(noms[:-1]))} et {noms[-1]}"
    )
    message = MESSAGE_CHRONOLOGIE.format(
        nombre=nombre,
        institutions=institutions,
        premiere=date_fr(min(dates)),
        derniere=date_fr(max(dates)),
    )
    seances = [c.derniere_seance for c in couverture.communes if c.commune in communes]
    if seances and max(seances) > max(dates):
        message += MESSAGE_CHRONOLOGIE_ARRET.format(
            derniere=date_fr(max(dates)), seance_la_plus_recente=date_fr(max(seances))
        )
    return message


AVIS_LANGUE = (
    "Séance publique ne fonctionne qu'en français pour l'instant. "
    "(Séance publique only works in French for now.)"
)

CHOIX_COMMUNE = (
    "Pour quelle commune ? Séance publique couvre pour l'instant : {communes}. "
    "Les autres communes ne sont pas couvertes."
)

REFUS_NON_COUVERT = (
    "Cette question porte sur une institution ou une période que Séance publique "
    "ne couvre pas. Documents disponibles : {couverture}."
)
REFUS_RIEN_DE_PERTINENT = (
    "Je n'ai trouvé aucun point du conseil communal qui réponde à cette question "
    "dans les documents disponibles : {couverture}."
)
# The source (link and date of consultation) is not in the sentence: the
# interface shows it as a link from `Refus.orientation`, the command line on a
# line of its own (Benj, 5 Dec. 2026: no URL twice).
# Placed first: who to turn to is what the citizen needs (Benj, 6 Dec. 2026).
PREFIXE_ORIENTATION = "Ce sujet relève en général {niveau}. Organisme compétent : {organisme}."
NIVEAUX_POUVOIR: dict[Niveau, str] = {
    "commune": "de la commune",
    "province": "de la Province",
    "région": "de la Région wallonne",
    "communauté": "de la Fédération Wallonie-Bruxelles",
    "fédéral": "de l'État fédéral",
}
REFUS_PERSONNE_PRIVEE = (
    "Je ne réponds pas aux questions centrées sur une personne privée. Vous pouvez "
    "m'interroger sur une décision ou un sujet traité par le conseil communal."
)
REFUS_OPINION = (
    "Je ne donne pas d'avis : j'informe sur les décisions, sans les juger. "
    # The LLM's subject is not checked against the corpus: the wording must not
    # promise that decisions exist on it.
    "Je peux chercher ce que le conseil a décidé sur « {sujet} » : demandez par "
    "exemple « Qu'a décidé le conseil sur {sujet} ? »"
)
REFUS_OPINION_SANS_SUJET = (
    "Je ne donne pas d'avis : j'informe sur les décisions, sans les juger. "
    "Je peux vous montrer les décisions du conseil sur un sujet : demandez par "
    "exemple « Qu'a décidé le conseil sur les écoles ? »"
)
REFUS_CITATION_NON_VERIFIEE = (
    "J'ai trouvé des points qui semblent liés à votre question, mais je n'ai pas pu "
    "vérifier mot pour mot les passages à citer. Plutôt que de risquer une erreur, "
    "je préfère ne pas répondre. Vous pouvez consulter ces points directement : {liens}"
)
AIDE_REFORMULER = (
    "Je n'ai pas bien compris votre question. Je réponds sur les décisions du conseil "
    "communal ({couverture}). Thèmes présents : {themes}. "
    "Exemple : « Qu'a décidé le conseil sur … ? »"
)
MAX_POINTS_CONSULTES = 5


def message_choix_commune(couverture: Couverture) -> ChoixCommune:
    communes = [CommuneProposee(commune=c.commune, nom=c.nom) for c in couverture.communes]
    return ChoixCommune(
        message=CHOIX_COMMUNE.format(communes=", ".join(c.nom for c in communes)),
        communes=communes,
    )


def prefixe_orientation(ligne: LigneOrientation) -> str:
    return PREFIXE_ORIENTATION.format(
        niveau=NIVEAUX_POUVOIR[ligne.niveau], organisme=ligne.organisme
    )


def source_orientation(ligne: LigneOrientation) -> str:
    """« Source : <url>, consultée le … », for the command line."""
    return f"Source : {ligne.source_url}, consultée le {date_fr(ligne.consulte_le)}."


def refus(
    motif: Motif,
    *,
    couverture: str,
    orientation: LigneOrientation | None = None,
    sujet: str | None = None,
    points: Sequence[PointConsulte] = (),
) -> Refus:
    """Compose a refusal from its template; the LLM never writes the message.

    Args:
        motif: reason of the refusal.
        couverture: output of `resume_couverture`, quoted in some templates.
        orientation: orientation row, puts "this subject is usually handled by…" first.
        sujet: subject of an opinion question (checked by the agent beforehand).
        points: points to consult directly (`citation_non_verifiee` only).

    Returns:
        The refusal, with its message.
    """
    match motif:
        case "non_couvert":
            message = REFUS_NON_COUVERT.format(couverture=couverture)
        case "rien_de_pertinent":
            message = REFUS_RIEN_DE_PERTINENT.format(couverture=couverture)
        case "personne_privee":
            message = REFUS_PERSONNE_PRIVEE
        case "opinion":
            message = REFUS_OPINION.format(sujet=sujet) if sujet else REFUS_OPINION_SANS_SUJET
        case "citation_non_verifiee":
            liens = " ; ".join(f"« {p.intitule} » ({date_fr(p.date)}) : {p.url}" for p in points)
            message = REFUS_CITATION_NON_VERIFIEE.format(liens=liens)
    if orientation is not None:
        message = prefixe_orientation(orientation) + " " + message
    return Refus(
        motif=motif, message=message, orientation=orientation, points_consultes=list(points)
    )


def aide_reformuler(couverture: str, themes: Sequence[str]) -> AideReformuler:
    return AideReformuler(
        message=AIDE_REFORMULER.format(couverture=couverture, themes=", ".join(themes)),
        themes=list(themes),
    )


# --- Technical errors: never a refusal (refusals ticket, 9) ---

CodeErreur = Literal[
    "question_vide",
    "question_trop_longue",
    "commune_inconnue",
    "plafond_atteint",
    "llm_indisponible",
    "sortie_invalide",
    "configuration_invalide",  # the provider rejects our request or our key (400, 401, 403, 404)
    "erreur_interne",  # unexpected exception (a bug): logged, then raised again
    "requete_invalide",  # API: body that is not the expected JSON
    "point_inconnu",  # API: Vérifier on a point id absent from the corpus
]

MESSAGES_ERREUR: dict[CodeErreur, str] = {
    "question_vide": "Votre question est vide.",
    "question_trop_longue": (
        f"Votre question est trop longue ({MAX_CARACTERES_QUESTION} caractères au plus)."
    ),
    "commune_inconnue": "Cette commune n'est pas couverte par Séance publique.",
    "plafond_atteint": (
        "Le service est momentanément indisponible : le budget prévu pour ce projet est épuisé."
    ),
    "llm_indisponible": (
        "Le service de génération de réponses ne répond pas. Réessayez dans quelques minutes."
    ),
    "sortie_invalide": (
        "Je n'ai pas réussi à produire une réponse valide. Réessayez ou reformulez la question."
    ),
    "configuration_invalide": (
        "Le service est mal configuré. Le problème a été noté ; réessayer ne servira à rien "
        "tant qu'il n'est pas corrigé."
    ),
    "erreur_interne": "Une erreur inattendue s'est produite. Réessayez dans quelques minutes.",
    "requete_invalide": "La requête n'a pas la forme attendue.",
    "point_inconnu": "Ce point n'existe pas dans les documents disponibles.",
}

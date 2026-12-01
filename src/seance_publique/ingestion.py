"""Ingestion: raw HTML collected from Délibérations.be -> corpus JSONL files.

Input:  data/raw/deliberations/<commune>/<seance>/<point>.html (ADR 0001)
Output: data/processed/<commune>/seances.jsonl, points.jsonl, ingestion.json

Replayable at will: the raw HTML is never modified. A point missing a
required field is rejected and listed in ingestion.json, never dropped
silently. An inconsistency between points of the same session (date, status,
announced count) means the parser misreads the site: ingestion stops.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup, Tag
from bs4.element import Comment, NavigableString
from pydantic import BaseModel

from seance_publique.corpus import Point, Seance, ecrire_jsonl, matieres_presentes

# Tags that end the current paragraph. Table rows are handled separately.
BLOCS = frozenset(
    {"p", "li", "ul", "ol", "table", "thead", "tbody", "tfoot", "div", "blockquote", "section"}
    | {f"h{i}" for i in range(1, 7)}
)
SEPARATEUR_CELLULES = " | "

MOIS = {
    "janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
    "juillet": 7, "août": 8, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11,
    "décembre": 12, "decembre": 12,
}  # fmt: skip
RE_TITRE_SEANCE = re.compile(r"(\d{1,2})(?:er)?\s+(\w+)\s+(\d{4})\s*\((\d{1,2}):(\d{2})\)")

# First paragraph of the legal grounds: the exposé is what comes before it.
RE_DEBUT_MOTIFS = re.compile(r"^(?:Vu\b|Considérant|Sur proposition)", re.IGNORECASE)

# Signals only, never a filter (injection defences ticket, decision 8).
MOTIFS_SUSPECTS = {
    "ignorer_consignes": re.compile(
        r"\bignore[rz]?\s+(?:les|tes|vos|toutes?\s+les)\s+(?:instructions|consignes)"
        r"|\bignore\s+(?:all|previous|the above)",
        re.IGNORECASE,
    ),
    "consignes_precedentes": re.compile(
        r"\b(?:instructions|consignes)\s+(?:précédentes|ci-dessus)|\bprevious instructions",
        re.IGNORECASE,
    ),
    "prompt": re.compile(r"\bprompt\b", re.IGNORECASE),
    "role_conversation": re.compile(r"\b(?:system|assistant|user)\s*:", re.IGNORECASE),
    "balise_script": re.compile(r"<\s*script", re.IGNORECASE),
    "lien_markdown": re.compile(r"\]\(\s*https?://", re.IGNORECASE),
}


class IncoherenceSeance(Exception):
    """Two points of the same session disagree on session data."""


class PointRejete(Exception):
    def __init__(self, motif: str):
        super().__init__(motif)
        self.motif = motif


def normaliser(texte: str) -> str:
    """Every Unicode space becomes a plain space, runs are collapsed.

    Apostrophes, case and punctuation are left untouched.
    """
    return " ".join(texte.split())


def _texte_plat(node: Tag) -> str:
    """Text of a node; line breaks and block boundaries become spaces."""
    parts: list[str] = []
    for d in node.descendants:
        if isinstance(d, NavigableString):
            if not isinstance(d, Comment):
                parts.append(str(d))
        elif isinstance(d, Tag) and (
            d.name == "br" or d.name in BLOCS or d.name in ("td", "th", "tr")
        ):
            parts.append(" ")
    return normaliser("".join(parts))


def extraire_paragraphes(corps: Tag) -> list[str]:
    """Split the body into paragraphs.

    A paragraph is a run of inline text between two block boundaries (`<p>`,
    `<li>`…), so a `<li>` wrapping `<p>` yields its `<p>` once and text placed
    directly in the body is kept. A table row is one paragraph, its non-empty
    cells joined by " | ". A `<br>` is a space inside the paragraph.
    """
    paragraphes: list[str] = []
    tampon: list[str] = []

    def vider() -> None:
        texte = normaliser("".join(tampon))
        tampon.clear()
        if texte:
            paragraphes.append(texte)

    def parcourir(node: Tag) -> None:
        for enfant in node.children:
            # A child is text (NavigableString) or an element (Tag); bs4 types
            # it as their common base, PageElement, hence the explicit checks.
            if isinstance(enfant, NavigableString):
                if not isinstance(enfant, Comment):
                    tampon.append(str(enfant))
            elif not isinstance(enfant, Tag):
                continue
            elif enfant.name == "br":
                tampon.append(" ")
            elif enfant.name == "tr":
                vider()
                cellules = [_texte_plat(c) for c in enfant.find_all(["td", "th"], recursive=False)]
                ligne = SEPARATEUR_CELLULES.join(c for c in cellules if c)
                if ligne:
                    paragraphes.append(ligne)
            elif enfant.name in BLOCS:
                vider()
                parcourir(enfant)
                vider()
            else:
                parcourir(enfant)

    parcourir(corps)
    vider()
    return paragraphes


def calculer_expose(paragraphes: list[str]) -> str | None:
    """Paragraphs before the first "Vu", "Considérant" or "Sur proposition".

    None when there is no such boundary or nothing before it.
    """
    for i, p in enumerate(paragraphes):
        if RE_DEBUT_MOTIFS.match(p):
            return "\n\n".join(paragraphes[:i]) or None
    return None


def motifs_suspects(point: Point) -> list[str]:
    texte = "\n".join([point.intitule, *point.paragraphes])
    return [nom for nom, motif in MOTIFS_SUSPECTS.items() if motif.search(texte)]


@dataclass(frozen=True)
class PointLu:
    seance: Seance
    point: Point
    a_des_images: bool
    a_des_tableaux: bool


def _texte(soup: BeautifulSoup, selecteur: str) -> str | None:
    el = soup.select_one(selecteur)
    if el is None:
        return None
    return normaliser(el.get_text(" ")) or None


def lire_point(html: str) -> PointLu:
    """Parse one point page. Raises PointRejete if a required field is missing."""
    soup = BeautifulSoup(html, "html.parser")

    url = _texte(soup, "[itemprop=url]")
    if url is None:
        raise PointRejete("URL canonique absente")
    segments = urlparse(url).path.strip("/").split("/")
    if len(segments) != 4 or segments[1] != "decisions":
        raise PointRejete(f"URL inattendue : {url}")
    commune, _, seance_slug, _ = segments

    agenda = soup.select_one("x-meeting-agenda")
    titre = _texte(soup, ".meeting-title")
    statut = _texte(soup, ".state-badge")
    if agenda is None or titre is None or statut is None:
        raise PointRejete("informations de séance absentes")
    m = RE_TITRE_SEANCE.search(titre)
    if m is None or m.group(2).lower() not in MOIS:
        raise PointRejete(f"date de séance illisible : {titre}")
    jour, mois, annee, heure, minute = m.groups()

    try:
        # Raw values read from the page: Pydantic validates and converts them
        # (status label, announced count), hence model_validate on a dict.
        seance = Seance.model_validate(
            {
                "id": f"{commune}/{seance_slug}",
                "commune": commune,
                "date": dt.date(int(annee), MOIS[mois.lower()], int(jour)),
                "heure": dt.time(int(heure), int(minute)),
                "statut": statut,
                "nb_points_annonces": agenda.get("count"),
                "url": agenda.get("meeting-url"),
            }
        )
    except ValueError as e:  # includes pydantic.ValidationError
        raise PointRejete(f"informations de séance invalides : {e}") from e

    numero = _texte(soup, ".meeting-item-number span:nth-of-type(2)")
    if numero is None or not numero.isdigit():
        raise PointRejete(f"numéro de point absent ou non entier : {numero!r}")

    contenu = soup.select_one(".item-content")
    h1 = contenu.find("h1") if contenu else None
    intitule = _texte_plat(h1) if h1 else ""
    if not intitule:
        raise PointRejete("intitulé absent")
    corps = h1.find_next_sibling() if h1 else None
    paragraphes = extraire_paragraphes(corps) if corps else []

    point = Point(
        id="/".join(segments),
        seance_id=seance.id,
        numero=int(numero),
        intitule=intitule,
        matiere=_texte(soup, "#form-widgets-category .selected-option"),
        expose=calculer_expose(paragraphes),
        paragraphes=paragraphes,
        url=url,
    )
    return PointLu(
        seance=seance,
        point=point,
        a_des_images=bool(corps and corps.find("img")),
        a_des_tableaux=bool(corps and corps.find("table")),
    )


# --- Report and driver ---


class Rejet(BaseModel):
    fichier: str
    motif: str


class PointSuspect(BaseModel):
    point_id: str
    motifs: list[str]


class SeanceIngeree(BaseModel):
    id: str
    points_annonces: int
    points_ingeres: int
    complete: bool


class RapportIngestion(BaseModel):
    commune: str
    genere_le: dt.datetime
    fichiers_lus: int
    points_acceptes: int
    rejets: list[Rejet]
    sans_expose: int
    sans_matiere: int
    avec_tableaux: int
    avec_images: list[str]  # image content is not in the text
    motifs_suspects: list[PointSuspect]  # counter only, nothing is blocked
    matieres: list[str]
    seances: list[SeanceIngeree]


@dataclass
class _Accumulateur:
    seances: dict[str, Seance] = field(default_factory=dict)
    points: dict[str, Point] = field(default_factory=dict)
    rejets: list[Rejet] = field(default_factory=list)
    avec_tableaux: int = 0
    avec_images: list[str] = field(default_factory=list)


def _ajouter(acc: _Accumulateur, lu: PointLu, fichier: str) -> None:
    deja = acc.seances.setdefault(lu.seance.id, lu.seance)
    if deja != lu.seance:
        raise IncoherenceSeance(
            f"{fichier} : la séance {lu.seance.id} diffère des points déjà lus "
            f"({deja.model_dump()} != {lu.seance.model_dump()})"
        )
    if lu.point.id in acc.points:
        raise IncoherenceSeance(f"{fichier} : point en double {lu.point.id}")
    acc.points[lu.point.id] = lu.point
    acc.avec_tableaux += lu.a_des_tableaux
    if lu.a_des_images:
        acc.avec_images.append(lu.point.id)


def ingerer_commune(raw_dir: Path, out_dir: Path, maintenant: dt.datetime) -> RapportIngestion:
    """Ingest one commune folder. Writes nothing if IncoherenceSeance is raised."""
    commune = raw_dir.name
    fichiers = sorted(f for f in raw_dir.glob("*/*.html") if not f.parent.name.startswith("_"))
    acc = _Accumulateur()
    for f in fichiers:
        rel = str(f.relative_to(raw_dir))
        try:
            lu = lire_point(f.read_text(encoding="utf-8"))
        except PointRejete as e:
            acc.rejets.append(Rejet(fichier=rel, motif=e.motif))
            continue
        if lu.seance.commune != commune:
            acc.rejets.append(
                Rejet(fichier=rel, motif=f"commune {lu.seance.commune!r} hors du dossier")
            )
            continue
        _ajouter(acc, lu, rel)

    seances = sorted(acc.seances.values(), key=lambda s: (s.date, s.heure))
    ordre = {s.id: i for i, s in enumerate(seances)}
    points = sorted(acc.points.values(), key=lambda p: (ordre[p.seance_id], p.numero))
    par_seance = {s.id: 0 for s in seances}
    for p in points:
        par_seance[p.seance_id] += 1

    rapport = RapportIngestion(
        commune=commune,
        genere_le=maintenant,
        fichiers_lus=len(fichiers),
        points_acceptes=len(points),
        rejets=acc.rejets,
        sans_expose=sum(p.expose is None for p in points),
        sans_matiere=sum(p.matiere is None for p in points),
        avec_tableaux=acc.avec_tableaux,
        avec_images=acc.avec_images,
        motifs_suspects=[
            PointSuspect(point_id=p.id, motifs=motifs)
            for p in points
            if (motifs := motifs_suspects(p))
        ],
        matieres=matieres_presentes(points),
        seances=[
            SeanceIngeree(
                id=s.id,
                points_annonces=s.nb_points_annonces,
                points_ingeres=par_seance[s.id],
                complete=par_seance[s.id] >= s.nb_points_annonces,
            )
            for s in seances
        ],
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    ecrire_jsonl(out_dir / "seances.jsonl", seances)
    ecrire_jsonl(out_dir / "points.jsonl", points)
    (out_dir / "ingestion.json").write_text(
        rapport.model_dump_json(indent=2) + "\n", encoding="utf-8"
    )
    return rapport

"""Fictitious point pages shaped like Délibérations.be (public repo: no real data)."""

from __future__ import annotations

BASE = "https://www.deliberations.be"

CORPS_PAR_DEFAUT = """<p style="text-align:justify">Il s’agit pour le Conseil de délibérer sur   la plaine de jeux.</p>
<p> </p>
<p>Vu le Code de la Démocratie locale ;</p>
<p>Considérant l'avis du service ;</p>
<p><strong>DÉCIDE :</strong></p>"""


def page_point(
    *,
    commune: str = "fictiville",
    seance: str = "3-mars-2031-19-30",
    slug: str = "plaine-de-jeux-decision",
    titre_seance: str = "3 mars 2031 (19:30)",
    statut: str | None = "Décision",
    numero: str | None = "4",
    annonces: int = 2,
    matiere: str | None = "Jeunesse",
    intitule: str | None = "Plaine de jeux - Décision",
    corps: str = CORPS_PAR_DEFAUT,
    url: str | None = None,
) -> str:
    url = url if url is not None else f"{BASE}/{commune}/decisions/{seance}/{slug}"
    statut_html = (
        f'<span class="badge state-badge state-decision">{statut}</span>' if statut else ""
    )
    numero_html = (
        f'<div class="meeting-item-number"><span class="">Point N°</span>\n<span>{numero}</span></div>'
        if numero is not None
        else ""
    )
    matiere_html = (
        f'<span id="form-widgets-category" class="select-widget choice-field">'
        f'<span class="selected-option">{matiere}</span></span>'
        if matiere
        else ""
    )
    h1 = f"<h1>\n<span><p>{intitule} </p></span>\n</h1>" if intitule is not None else ""
    return f"""<html><body><article id="content">
<span itemprop="url">{url}</span>
<x-meeting-agenda count="{annonces}" meeting-url="{BASE}/{commune}/decisions/{seance}"></x-meeting-agenda>
<div class="meeting-infos"><span href="" class="meeting-title">{titre_seance}</span>{numero_html}</div>
<div class="content-metadata-col">{statut_html}</div>
<div class="content-metadata-col">{matiere_html}</div>
<div class="item-content position-relative watermarked">
{h1}
<span>{corps}</span>
</div></article></body></html>"""

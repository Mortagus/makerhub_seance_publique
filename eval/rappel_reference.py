"""Recall of the reference list (jury scenario) through rechercher().

Usage: uv run python eval/rappel_reference.py eval/reference_ecoles.json [data_dir]

The reference list is Hannut's, and the jury scenario searches Hannut only
(commune filter, Conception_technique.md §5 bis): the ranking is restricted to
Hannut points here, until rechercher() takes the commune filter itself (E4).
"""

import json
import sys
from pathlib import Path

from seance_publique.corpus import charger_corpus
from seance_publique.recherche import EncodeurQwen, Recherche

ref = json.loads(Path(sys.argv[1]).read_text())
oblig, bonus = set(ref["obligatoire"]), set(ref["bonus"])
data = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("data")
corpus = charger_corpus(data / "processed")
r = Recherche(corpus, EncodeurQwen(), data / "index")
COMMUNE = "hannut"
TOUT = 10**9  # rechercher() caps k at the number of fragments in the index
for q in [
    "écoles communales",
    "Qu'a décidé le conseil récemment sur les écoles communales ?",
    "accueil temps libre",
]:
    frags = r.rechercher(q, k=TOUT)
    points = [p for p in dict.fromkeys(f.point_id for f in frags) if p.startswith(f"{COMMUNE}/")]
    rang = {p: i + 1 for i, p in enumerate(points)}
    n40 = len(oblig & set(points[:40]))
    print(
        f"{q[:45]:45} oblig@20/30/40 {len(oblig & set(points[:20]))}/{len(oblig & set(points[:30]))}/{n40} "
        f"rang100 {max(rang[p] for p in oblig)} bonus@40 {len(bonus & set(points[:40]))}"
    )
top = [f for f in r.rechercher("écoles communales", k=TOUT) if f.point_id.startswith(f"{COMMUNE}/")]
print("top5:", [f.point_id.rsplit("/", 1)[1][:50] for f in top[:5]])

# Relecture d'E2 — Recherche et index

**Relecture terminée le 1er déc. 2026 : E2 validée par Benj** (filtre chromadb gardé, pas de barre de progression ; `index.py` refactoré sans changement de comportement, voir la fiche E2 du plan). Préparée le 30 nov. 2026 (soir). Commit `4d6f6ea` plus les corrections du 30 nov. au soir (non commitées au moment de la rédaction). Environ 620 lignes, dont 220 de tests.

## Déjà tranché par Benj (30 nov. 2026, soir)

- **Expansion : « écologie » ne déclenche plus les termes scolaires.** Le motif est maintenant `\becol[ei]` (école, écolier, écolière ; ni écologie ni Écolo). Tests ajoutés : « projets écologiques », « Écolo », « les écoliers ».
- **« transport scolaire » est encore étendu en termes scolaires** : on le garde pour E4 (refus hors compétence, jeu de test).
- **Index incomplet** : l'empreinte du corpus est écrite **en dernier**, après l'ajout de tous les fragments et le contrôle `count() == nombre de fragments`. Une indexation interrompue laisse un index sans empreinte, que `Recherche` refuse avec un message « incomplet ». Test : un ajout qui plante au 2e lot. Vérifié d'un processus à l'autre (écriture, puis ouverture par un autre processus). L'ancien index est supprimé avant la reconstruction : après un plantage, il faut relancer `indexer`, mais on ne sert jamais un index partiel.
- **Liste de référence versionnée** dans `eval/` (`reference_ecoles.json` et son script de mesure `rappel_reference.py`) : elle ne sert pas au fonctionnement de l'application mais à refaire la mesure du critère 3 (E6, jury). Identifiants de points seulement, aucun extrait (Q37).
- **Choix 1 à 6 approuvés** (voir plus bas), avec une réserve sur le filtre d'avertissement (point ouvert ci-dessous).

## Points ouverts

1. **Avertissement de dépréciation filtré dans pytest.** Il vient du code de chromadb (`chromadb/telemetry/opentelemetry/__init__.py` appelle `asyncio.iscoroutinefunction`, déprécié en Python 3.14 et supprimé en 3.16), pas du nôtre. On ne peut pas le corriger nous-mêmes. Le filtre ne vise que les modules `chromadb.*` : nos propres dépréciations restent visibles. Le projet est bloqué sur Python 3.14 (`requires-python = ">=3.14,<3.15"`), donc pas de risque tant qu'on ne monte pas en 3.16. Commentaire ajouté dans `pyproject.toml`. Options : garder le filtre ciblé (recommandé) ou le retirer, et la ligne s'affiche alors à chaque `pytest`.

## Ordre de lecture

### 1. `src/seance_publique/recherche/index.py` (le cœur)

- `construire_index` : encoder **d'abord** (la partie longue, l'ancien index reste en place pendant ce temps), puis supprimer, créer sans empreinte, ajouter par lots de 500, contrôler le nombre, écrire l'empreinte.
- `empreinte` : SHA-256 de chaque point et de sa séance (texte, intitulé, métadonnées) ; tout changement du corpus invalide l'index.
- `Recherche.__init__` : index absent, incomplet, d'un autre modèle, d'une autre taille de fragment ou d'un autre corpus : `IndexIncompatible` avec le motif.
- `rechercher` : dates converties en entiers `AAAAMMJJ` (ChromaDB ne compare que des nombres), bornes incluses ; `k` plafonné à la taille de l'index ; `score = 1 - distance` (cosinus).
- ⚠️ À garder en tête pour E4 : `rechercher` renvoie des **fragments**, pas des points. Les « 40 points » de `timeline` demanderont de dédoublonner par `point_id` (comme `eval/rappel_reference.py`).

### 2. `src/seance_publique/recherche/expansion.py`

- Table écrite à la main, deux entrées (écoles ; accueil temps libre). Comparaison sans accents ni casse.
- ⚠️ Réglée en connaissant la liste de référence : risque de surapprentissage, surveillé par le jeu de test (au moins 3 sujets hors écoles).

### 3. `src/seance_publique/recherche/decoupage.py`

- Paragraphes regroupés jusqu'à 300 mots, **jamais coupés** (un fragment peut dépasser 300 mots si un paragraphe est long ; maximum réel : 345).
- L'intitulé est encodé devant chaque fragment, mais pas stocké dans `texte`.

### 4. `src/seance_publique/recherche/encodeur.py`

- Protocole `Encodeur` (contrat structurel, proche d'une interface PHP mais sans `implements` : tout objet qui a les bonnes méthodes convient, comme `FauxEncodeur` dans les tests).
- Chargement paresseux du modèle, **float32 forcé** (les poids publiés sont en bfloat16, émulé très lentement sur processeur).
- `prompt_name="query"` pour la requête seulement (recommandation de Qwen3).
- `show_progress_bar=False` : aucune progression visible pendant `indexer`. Proposition : l'afficher pour la commande `indexer` (utile sur processeur, plusieurs minutes).

### 5. `src/seance_publique/couts.py` et `cli.py` (`indexer`, l. 63-96)

- Ligne `indexation` du journal des coûts : coût nul, durée, appareil, nombre de fragments, aucun contenu du corpus.

### 6. `tests/test_recherche.py`

- 19 tests (dont 2 paramétrés), tous sur des points fictifs : découpage, expansion, recherche et métadonnées de citation, dates, reconstruction, refus (index absent, autre modèle, autre corpus, index incomplet), journal, CLI.
- Encodeur factice : sac de mots haché sur 256 dimensions (mêmes mots, vecteurs proches), sans charger Qwen3.

## Choix faits seul (approuvés le 30 nov. 2026)

1. Texte du fragment stocké sans l'intitulé : tout passage cité vient des paragraphes.
2. Un point sans texte garde un fragment (son intitulé).
3. Motifs de l'expansion sans accents ni casse.
4. Télémétrie de chromadb coupée ; avertissement de dépréciation de chromadb filtré dans pytest (voir point ouvert 1).
5. `numpy` déclaré dans le groupe `app`.
6. Service `app` de `compose.yaml` laissé pour E11 ; vérification du conteneur par `docker run`.

## Mesures du conteneur (float32, 30 nov. 2026 au soir)

- Image `app` reconstruite ; float32 vérifié dans l'image.
- Requête « écoles communales », k = 8, sur l'index construit sur le poste : **mêmes 8 fragments** sur le poste et dans le conteneur.
- Requête une fois le modèle chargé : **0,2 à 0,5 s** (contre 1,6 s en bfloat16). Première requête avec chargement : environ 12 s.
- RAM : **2,9 Go en régime stable, 3,9 Go au pic** (chargement). La machine cible doit prévoir au moins 4 Go pour ce seul processus.
- Indexation sur processeur : voir la fiche E2 de `docs/Plan_implementation.md`.

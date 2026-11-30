# Modèle de données : Séance, Point, Passage, Citation, réponse structurée

Type: grilling
Status: resolved
Blocked by: 

## Question

Quels modèles Pydantic représentent Séance, Point (numéro, intitulé, matière, statut, exposé, texte, URL), Passage, Citation et la réponse structurée (réponse courte citée, chronologie, refus explicite, aide à reformuler) ? Quels champs viennent du HTML, lesquels sont calculés ? Quelles métadonnées vont dans ChromaDB ? Statut « En projet » / « Décision » porté par la séance ou par le point ?

Contexte apporté par « ChromaDB en local : recherche hybride possible ? » : les filtres de comparaison n'acceptent que des nombres, donc la date de séance va dans les métadonnées sous forme d'entier (ex. 20250312).

Contexte apporté par « Conception de la collecte » : la page d'un point contient seule numéro, « N sur M », statut, matière, séance et date, exposé et texte ; pas d'UID de point, l'identifiant est le chemin canonique `hannut/decisions/<séance>/<slug>`.
- 30 nov. 2026, depuis « Refus » : couche LLM, `Refus.orientation_id` permis seulement pour `non_couvert` et `rien_de_pertinent` (validateur) ; nouveau champ `Refus.sujet` facultatif (≤ 80 caractères, texte brut, motif `opinion` seulement) ; booléen `question_pas_en_francais` commun aux 4 variantes. Couche API : ligne de couverture calculée sous chaque réponse courte et chronologie. Échecs techniques = erreur distincte, jamais un `Refus`.

## Answer

Tranché avec Benj le 23 nov. 2026 (grilling), tout validé.

**Faits constatés** (page de point de l'essai du 22 janv. 2026) : métadonnées dans des blocs distincts (séance et date « 22 janvier 2026 (19:45) », « Point N° », `State`, `Matière`) ; corps = un `<h1>` (intitulé) puis un seul `<span>` de `<p>`, `<ol>`, `<ul>`, **sans frontière HTML entre exposé, visas et dispositif** ; espaces insécables, apostrophes `’` et `'` mêlées ; 1 000 à 27 000 caractères par page ; le point « Information(s) » n'a ni « Vu » ni « Considérant ».

**Décisions** :
1. **Statut** porté par `Seance.statut` (« En projet » / « Décision ») ; l'ingestion vérifie que chaque point affiche le même et échoue bruyamment sinon ; recopié dans les métadonnées ChromaDB.
2. **Exposé** : champ calculé et facultatif (paragraphes avant le premier commençant par « Vu », « Considérant » ou « Sur proposition »), `None` sans frontière. Corps stocké en entier. Découpage du dispositif (« DÉCIDE ») : question laissée au ticket « Recherche : découpage pour l'index ».
3. **Texte** : `paragraphes: list[str]` (chaque `<p>` non vide et chaque `<li>`). Normalisation minimale : espace insécable → espace, espaces multiples réduites, paragraphes vides retirés. Apostrophes et casse intactes. Ce texte est la référence de la vérification mot pour mot et n'est jamais retouché davantage ; texte complet = `"\n\n".join(paragraphes)`.
4. **Stockage** : `data/processed/hannut/seances.jsonl` et `points.jsonl` (dumps Pydantic), source de vérité chargée en mémoire (~3 Mo) ; ChromaDB n'est qu'un index dérivé. SQLite possible plus tard, l'ingestion étant rejouable (ADR 0001).
5. **Séance** : `id` (`hannut/<slug>`, ex. `hannut/22-janvier-2026-19-45`), `commune` (slug), `date`, `heure`, `statut`, `nb_points_annonces`, `url`. Pas d'entité Institution en V0 : nom affiché par un dictionnaire `commune → nom` dans le code. **Point** : `id` (chemin canonique `hannut/decisions/<séance>/<slug>`, décision de « Conception de la collecte »), `seance_id`, `numero`, `intitule`, `matiere`, `exposé`, `paragraphes`, `url`.
6. **Citation** : le LLM ne renvoie que `point_id` + `passage` (mot pour mot) ; l'application construit la `Citation` depuis le corpus (institution, séance, date, numéro, URL, **statut**). Le Passage n'est pas stocké ; il existe dans la réponse et est vérifié contre le texte du point.
7. **Réponse structurée** : union discriminée sur `type`, en deux couches.
   - Sortie du LLM : `ReponseCourte` (`affirmations: list[{texte, sources: list[{point_id, passage}] min 1}]`), `Chronologie` (`entrees: list[{texte, sources min 1}]`), `Refus` (`motif` ∈ `non_couvert`, `rien_de_pertinent`, `personne_privee`, `opinion` ; `message` ; `niveau_competent` facultatif), `AideReformuler` (`message`, `themes_proposes: list[str]`).
   - Réponse de l'API : mêmes formes, `sources` remplacées par des `Citation` complètes ; chronologie triée par l'application selon la date de séance ; thèmes proposés filtrés sur les matières présentes. Champs exacts du refus affinés par le ticket « Refus ».
8. **Métadonnées ChromaDB** par fragment : `point_id`, `seance_id`, `commune`, `date` (entier `20260122`), `numero` (entier), `matiere`, `statut` ; id du fragment `<point_id>#<n>`. Le découpage relève du ticket 07.
9. **Matière** : `str` libre, telle que lue (libellé officiel) ; liste des matières présentes calculée à l'ingestion (Aide à reformuler, indice de recherche).
10. **Champs obligatoires** : `id`, `seance_id`, `numero`, `intitule`, `url`, `paragraphes` (peut être vide) ; facultatifs : `matiere`, `exposé`. Champ obligatoire manquant → le point est rejeté et signalé, jamais ignoré en silence. Rapport `ingestion.json` (points lus, rejetés, sans exposé, sans matière), qui alimente aussi le registre de couverture.

Glossaire : la Citation précise désormais si le texte est une décision ou un projet de décision. Pas d'ADR : rien ici n'est difficile à défaire (ingestion rejouable).

## Comments

- 23 nov. 2026, depuis « Vérification des citations mot pour mot » : la normalisation minimale de `paragraphes` (décision 3) doit convertir **toutes** les espaces Unicode en espace, pas seulement ` ` (` ` constatée 14 fois dans le corpus).
- 30 nov. 2026, depuis « Défenses contre l'injection » : dans la couche LLM, `Refus.message` et `AideReformuler.message` disparaissent (messages composés par le code depuis un gabarit par motif) ; `niveau_competent` (texte libre) devient `orientation_id` (identifiant d'une ligne de la table d'orientation, qui reçoit un champ `id`) ; `texte` d'une affirmation ou d'une entrée de chronologie limité à 300 caractères.
- 30 nov. 2026, depuis l'étape E1 (implémentation) : statut lu sur le site = « Décision » / « Projet de décision » (215 / 102 points) ; 73 points sur 317 contiennent des tableaux : **une ligne de tableau = un paragraphe**, cellules non vides jointes par « | » (validé par Benj) ; un `<li>` contenant des `<p>` donne ses `<p>` une seule fois ; texte hors `<p>` gardé ; `<br>` = espace. Exposé trouvé dans 299 points sur 317 (souvent « Il s’agit pour le Conseil… »).

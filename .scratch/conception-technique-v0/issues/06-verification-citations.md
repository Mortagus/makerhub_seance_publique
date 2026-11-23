# Vérification des citations mot pour mot

Type: grilling
Status: resolved
Blocked by: 03

## Question

Comment garantir qu'un passage cité existe mot pour mot dans le point référencé (cœur du « zéro invention ») ? À trancher : ce que le LLM renvoie (identifiant du point + texte du passage, ou positions), normalisation tolérée (espaces, apostrophes, coquilles citées telles quelles), conduite en cas d'échec (nouvel essai, retrait de l'affirmation, refus), où se fait le contrôle (code, jamais le LLM), comment le jeu de test le mesure.

Contexte apporté par « Modèle de données » : le LLM renvoie `point_id` + texte du passage (pas de positions) ; les métadonnées de la Citation sont construites par l'application. Le texte de référence est `paragraphes` (espaces normalisées, apostrophes et casse intactes) : la tolérance sur les apostrophes, la casse ou un passage à cheval sur deux paragraphes reste à trancher ici.

## Answer

Tranché avec Benj le 23 nov. 2026 (grilling), tout validé.

**Faits constatés** (63 pages des 3 premières séances collectées) : apostrophes mêlées (`'` 2 844, `’` 1 131, `‘` 3) ; guillemets `« »` (~125 paires) et `“ ”` (6) ; tirets `–` (253) et `—` (71) ; `…` (24) ; espaces insécables ` ` (5 273) et fines ` ` (14). Un LLM réécrit volontiers cette typographie.

**Décisions** :
1. **Comparaison tolérante sur la typographie, stricte sur les mots** : forme de comparaison calculée à la volée (jamais stockée) pour le texte du point (`"\n\n".join(paragraphes)`) et pour le passage proposé : toute espace Unicode et tout saut de ligne → une espace ; `’ ‘ '` → `'` ; `« » “ ” "` → `"` avec espaces autour retirées ; `– —` → `-` ; `…` → `...` ; `str.lower()` (pas `casefold()`, qui change les longueurs). Recherche de **sous-chaîne exacte**, pas de similarité approximative.
2. **Extrait affiché = texte du corpus** : une table de correspondance des positions ramène la sous-chaîne trouvée à l'extrait original ; la Citation montre toujours le texte officiel, jamais la version du LLM.
3. **Forme du passage** : un seul extrait continu (pas de `[…]` ; deux morceaux = deux sources) ; chevauchement de paragraphes autorisé ; le passage doit se trouver **dans le point désigné par `point_id`**.
4. **Longueur** : maximum strict de 80 mots (validateur Pydantic de la sortie du LLM, dépassement = échec). Pas de minimum strict (faux échecs sur des dispositifs courts, et le soutien n'est pas garanti par une longueur) : un passage de moins de 5 mots est accepté mais signalé (coulisses, évaluation). Valeurs à ajuster après prototype et évaluation.
5. **Échec** : source introuvable → retirée ; affirmation (ou entrée de chronologie) sans source → retirée ; s'il y a eu un retrait, **un seul essai correctif** (le LLM reçoit la liste exacte des passages introuvables) ; ensuite on garde les survivants ; si rien ne survit → `Refus` de motif **`citation_non_verifiee`** (5e motif, message honnête et liens vers les points consultés). Retraits journalisés et visibles dans les coulisses ; le citoyen ne voit jamais d'affirmation non vérifiée.
6. **Origine du `point_id`** : aucune restriction aux points renvoyés par les outils (un passage mot pour mot est sourcé quelle que soit l'origine de l'id ; une injection ne peut pas fabriquer de citation, le contrôle porte sur le corpus). Signal journalisé « cité sans avoir été récupéré ».
7. **Ce qui est garanti / mesuré** : le code garantit l'**existence** du passage, pas son **soutien** à l'affirmation. Mesures automatiques pour l'évaluation : (a) taux de sources vérifiées au 1er essai (discipline du LLM, comparaison des modèles), (b) taux après l'essai correctif, (c) affirmations retirées par question. (d) Soutien jugé à la main par Benj sur le jeu de test. Juge LLM éventuel : ticket « Évaluation ».
8. **Lien « Vérifier »** : `url#:~:text=<début>,<fin>` (Text Fragments) pour surligner le passage sur la page officielle ; option de la V0, abandonnée sans regret si coûteuse.
9. **Emplacement** : fonction pure du domaine `trouver_extrait(point, passage) -> Extrait | None` (extrait original et positions), sans dépendance au LLM, à FastAPI ni à ChromaDB ; testée en TDD sur de vrais paragraphes du corpus. Appelée par l'orchestrateur après validation Pydantic et avant la construction des `Citation` ; retrait et essai correctif dans l'orchestrateur.

Glossaire : règle ajoutée à **Citation** (montrée seulement si le passage est retrouvé mot pour mot ; texte affiché = document officiel). Pas d'ADR : décision facile à défaire (une fonction et ses tests).

Correctif pour « Modèle de données » : la normalisation minimale de `paragraphes` doit traiter **toutes** les espaces Unicode (` ` constatée), pas seulement ` `.

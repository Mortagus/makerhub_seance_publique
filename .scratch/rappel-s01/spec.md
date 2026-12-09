# Rappel instable du scénario du jury (S01)

Status: ouvert — tâche dédiée créée le 8 déc. 2026 (décision de Benj : pas en E14, qui porte sur la vidéo de secours). **9 déc. 2026 : option B codée et mesurée (insuffisante), option C complète décidée par Benj ; prochaine action : concevoir C (section « Option C : conception à faire »).**

## Problème

Question du scénario du jury : « Qu'a décidé le conseil récemment sur les écoles communales ? », commune Hannut. La liste de référence (`eval/jeu_de_test.toml`, cas S01, validée le 30 nov. 2026) compte **29 points**. La recherche les **récupère tous à chaque exécution** ; c'est la rédaction par le LLM qui en écarte une partie, de façon instable : la chronologie montrée au jury change d'un essai à l'autre.

## Constat (8 déc. 2026)

Points cités sur 29, par exécution : Haiku 5 déc. (`2026-12-05-123822`) 23 ; Haiku 7 déc. (`2026-12-07-131819`) répétitions 1, 2, 3 : 13, 24, 13 ; Sonnet (`2026-12-07-134350`, `2026-12-07-134853`) : 5 et 10. Aucun point non récupéré.

✅ cité, · récupéré mais non cité.

| # | Séance | Point | H 5/12 | H #1 | H #2 | H #3 | S1 | S2 |
|---|---|---|---|---|---|---|---|---|
| 1 | 16/12/25 | ATL – Représentation à la Commission de l'accueil | · | · | · | · | · | · |
| 2 | 16/12/25 | Commission paritaire locale | ✅ | · | ✅ | · | · | · |
| 3 | 16/12/25 | Budget 2026 de l'Asbl « L'Éveil » | ✅ | · | ✅ | · | · | · |
| 4 | 16/12/25 | Ens. fondamental – Augmentation du cadre | ✅ | ✅ | ✅ | ✅ | · | · |
| 5 | 22/01/26 | Académie – Année 2025/2026 | ✅ | · | ✅ | · | · | · |
| 6 | 22/01/26 | Ens. fondamental – Prise en charge | ✅ | ✅ | ✅ | ✅ | · | · |
| 7-10 | 22/01/26 | ATL – Site de « La Saline » (4 points) | · | · | · | · | · | · |
| 11 | 26/03/26 | Académie – Année 2025/2026 | ✅ | · | ✅ | · | · | · |
| 12 | 26/03/26 | Ens. fondamental – Prise en charge | ✅ | ✅ | ✅ | ✅ | · | ✅ |
| 13 | 26/03/26 | Ens. fondamental – Augmentation du cadre | ✅ | ✅ | ✅ | ✅ | · | · |
| 14 | 23/04/26 | Académie – Enseignement artistique à horaire réduit | ✅ | · | ✅ | · | · | · |
| 15 | 23/04/26 | Académie – Projet éducatif | ✅ | · | ✅ | · | · | · |
| 16 | 23/04/26 | Préfabriqués et nouvelles classes à Merdorp | ✅ | ✅ | ✅ | ✅ | · | · |
| 17 | 23/04/26 | Ens. fondamental – Vacance d'emplois | ✅ | ✅ | ✅ | ✅ | · | · |
| 18 | 23/04/26 | Ens. fondamental – Direction temporaire | ✅ | ✅ | ✅ | ✅ | · | ✅ |
| 19 | 23/04/26 | Ens. fondamental – Augmentation du cadre | ✅ | ✅ | ✅ | ✅ | · | ✅ |
| 20 | 25/06/26 | Travaux divers dans les écoles communales | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 21-22 | 25/06/26 | Ens. fondamental – Augmentation du cadre (2 points) | ✅ | ✅ | ✅ | ✅ | · | ✅ |
| 23-24 | 20/08/26 | Académie – Année 2026/2027 (2 points) | ✅ | · | ✅ | · | · | · |
| 25 | 17/09/26 | Ens. fondamental – Prise en charge 2026/2027 | · | ✅ | ✅ | ✅ | ✅ | ✅ |
| 26 | 15/10/26 | Académie – Année 2026/2027 | ✅ | · | ✅ | · | · | · |
| 27 | 15/10/26 | Organisation générale de l'enseignement fondamental | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 28 | 15/10/26 | Ens. fondamental – Prise en charge 2026/2027 | ✅ | · | ✅ | · | ✅ | ✅ |
| 29 | 19/11/26 | Académie – Projet pédagogique et artistique | ✅ | · | ✅ | · | ✅ | ✅ |
| | | **Total cités** | **23** | **13** | **24** | **13** | **5** | **10** |

Lecture (hypothèses, pas encore vérifiées) :

1. **Deux lectures de « écoles communales » chez Haiku**, pas un hasard : les répétitions 1 et 3 citent exactement les mêmes 13 points (enseignement fondamental et travaux) ; les exécutions à 23-24 y ajoutent l'Académie, la Commission paritaire et l'Asbl L'Éveil.
2. **Les 5 points de l'accueil temps libre (ATL) ne sont jamais cités**, par aucun modèle : le plafond réel est 24 sur 29.
3. **Sonnet lit « récemment » au sens littéral**, alors que le prompt le définit (`agent/prompt.py`, « Recently… means the whole covered period » ; `Conception_technique.md` §119) : consignes mises au point sur Haiku (réserve écrite en 4.3 du dossier).

Cause probable : l'expansion de requête (`recherche/expansion.py`, « école » → enseignement, académie, ATL, garderies…) ne sert qu'à la recherche ; à la rédaction, le prompt demande « one entry per **relevant** point returned by timeline: all of them… Do not summarise or select », et le LLM décide lui-même ce qui est pertinent. Un prompt oriente, il ne contraint pas : la consigne « do not select » est déjà là.

## Questions de Benj (8 déc. 2026)

- Comment associer « école » à une liste de termes où l'ATL figure ? → l'association existe pour la recherche ; il manque son usage à la rédaction.
- Comment garantir l'interprétation « enseignement communal » ou « écoles fondamentales » ? → pas de garantie possible par le prompt seul ; voir les options.
- « Récemment » n'était-il pas défini formellement ? → oui, dans le prompt et la conception ; Haiku le suit globalement, Sonnet non.

## Options

| Option | Principe | Garantie |
|---|---|---|
| A. Préciser le prompt | décrire dans le prompt ce que couvre « école » | aucune, probabilité meilleure |
| B. Pertinence explicite dans l'outil | `timeline` marque pour chaque point la famille du sujet qu'il touche (fondamental, académie, ATL…) ; la consigne devient « garde tout point marqué » | meilleure : le LLM recopie une marque du code au lieu de juger |
| C. Le code construit la liste | le code construit la chronologie à partir des points marqués ; le LLM n'écrit que le titre et l'affirmation de chaque entrée | réelle : la liste ne dépend plus du LLM |

## Décisions

- **Option B retenue pour cette tâche** (Benj, 8 déc. 2026).
- ~~**Option C gardée en réserve pour après le jury**~~ (Benj, 8 déc. 2026 ; **remplacé le 9 déc. 2026 : C complète avant le jury**, voir plus bas) : changement d'architecture jugé nécessaire à terme pour un résultat cohérent ; retirer la chronologie de la démo serait décevant.

- **Décision de produit** (Benj, 8 déc. 2026) : une question sur « les écoles communales » **inclut l'Académie et l'accueil temps libre** (ATL, accueil extrascolaire, garderies), sauf définition contradictoire trouvée plus tard. La liste de référence de S01 (29 points, ATL compris) reste donc valable.

## Conception de l'option B (Validé par Benj, 9 déc. 2026)

Mesures préalables, gratuites (trace de `2026-12-07-131819`, corpus local) : `timeline` renvoie 40 points pour S01, dont les 29 de la référence ; les 11 autres sont du bruit (subventions diverses dont le devoir de mémoire d'écoles non communales, modifications budgétaires, cimetière, devenir des provinces). La matière du conseil ne convient pas comme marque (ATL classé « Jeunesse » comme le bruit « Aux Sources », COPALOC et organisation du fondamental en « Administration générale »). Un motif sur l'intitulé : S01 28/29 marqués, 1 faux positif (« École des Jeunes » du club de football), 1 oubli (budget de l'Asbl L'Éveil) ; T04 7/7 avec `^enseignement|annee scolaire` ; autre faux positif net sur tout le corpus : « ancienne école des filles » (logements, Hélécine).

1. **Marque calculée par le code sur l'intitulé** du point (ni le texte, ni la matière).
2. **Trois familles** dans `recherche/expansion.py` : enseignement communal (fondamental), académie, accueil temps libre. Un sujet « école » active les trois, « ATL » la sienne seulement. **Chaînes d'expansion de la recherche inchangées** (rappel de la recherche 29/29 à préserver).
3. **Forme** : champ booléen `on_topic` sur chaque point (**modifié le 9 déc. 2026, Benj, option A** : d'abord une liste de noms `topic_families` ; mesure S01 × 5 `2026-12-09-092327` : 22 à 24/29, stable, mais les 5 points ATL, marqués « out-of-school care », jamais cités ; hypothèse : le nom de la famille servait d'argument pour les écarter), **seulement dans le résultat de `timeline`** et seulement si le sujet active au moins une famille ; pas dans `search_passages` ni dans le serveur MCP (qui partagent `passage_json`).
4. **Consigne stricte** : un point marqué est toujours inclus ; un point non marqué seulement s'il porte clairement sur le sujet. Prix accepté : des faux positifs (le club de football) apparaissent dans la chronologie. **À écrire clairement dans le dossier**, avec la mention qu'une autre approche sera probablement nécessaire pour fiabiliser davantage (option C, ou marque moins fruste que des motifs écrits à la main).
5. **Sujet sans famille connue** : pas de champ, comportement actuel inchangé ; le dossier dit que la garantie ne couvre que les sujets dotés d'une famille.

Limites à dire dans le dossier : motifs écrits en voyant les listes de référence de S01 et T04 (chiffres optimistes) ; les chiffres de la campagne finale ne valent plus pour les cas de chronologie.

## Mesures de l'option B (9 déc. 2026, Haiku, S01 × 5, 0,07 $ chacune)

| Version | Points cités sur 29 |
|---|---|
| Avant B (campagne finale `2026-12-07-131819`) | 13, 24, 13 |
| B, liste de noms `topic_families` (`2026-12-09-092327`) | 24, 23, 23, 22, 22 (ATL jamais cité) |
| B, booléen `on_topic` (`2026-12-09-093424`, version commitée) | 23, 28, 24, 24, 16 (ATL cité 1 fois sur 5) |

- La vérification ne retire rien : chaque omission est un **choix du modèle**, malgré la marque et la consigne stricte. L'hypothèse « le nom de la famille sert d'argument » est infirmée ou insuffisante : Haiku juge que les points ATL (« mise à disposition de locaux du site de La Saline ») ne relèvent pas des écoles.
- **La recherche n'est pas en cause** : sur les 13 exécutions de S01, `timeline` ramène 29/29 points de référence (28 deux fois) et seulement 3 listes distinctes de 40 points (le mot choisi par le modèle comme sujet varie). Ingestion, découpage ou stockage dans ChromaDB n'expliquent pas l'instabilité. Ils comptent ailleurs : métadonnées (classification des points, prérequis pour généraliser C) et découpage (soutien des affirmations, 40 %, point 1 de 7.3 du dossier) ; pas avant le rendu.
- T01 à T04 et P01 n'ont pas été relancés avec B (forme non stabilisée).

## Décision (Benj, 9 déc. 2026) : option C complète, avant le jury

Revient sur la décision du 8 déc. (C gardée pour après le jury). Raison : tant que le modèle choisit la liste, elle varie ; S01 est le scénario montré en direct. Rendu le **mer. 16 déc. avant 16 h** ; il reste ensuite l'historique de conversation, E14, E16 (coupes du dossier), E15.

**Principe** : le code construit la liste de la chronologie à partir des points marqués (familles de l'option B, `recherche/expansion.py`) ; le LLM n'écrit plus que le titre et l'affirmation (avec sa citation) de chaque entrée. La liste ne dépend plus du LLM.

## Option C : conception à faire (prochaine séance, avant tout code)

Séance de conception courte avec Benj, décisions validées une par une (règle : seules les décisions Validé sont codées). Questions à trancher :

1. **Schéma de sortie** de la chronologie : comment le LLM reçoit la liste imposée et rend une entrée par `point_id` (schéma JSON par point, liste fixée par le code, ou autre) ; que faire d'une entrée manquante ou d'un `point_id` hors liste.
2. **Place dans `Agent.repondre`** : la boucle d'outils reste-t-elle (le LLM appelle `timeline`) ou le code appelle-t-il `timeline` lui-même quand le type est chronologie ? Qui décide du type et du sujet ?
3. **Sujet sans famille connue** (voirie, déchets : T01 à T03) : garder l'option B (le LLM choisit, variabilité connue), inclure les 40 points (bruit compris), ou autre.
4. **Vérification et essai correctif** adaptés : une entrée dont la citation échoue (retirer l'entrée ? garder le point avec un texte minimal construit par le code ?).
5. **Faux positifs acceptés** (club de football, « ancienne école des filles ») : inchangé, ou une échappatoire contrôlée pour le LLM.
6. **Coût et durée** : une chronologie de 29 entrées en un appel ou par lots ; rester dans les 45 à 85 s actuelles.
7. **Tests et mesures** : faux client ; puis S01 × 5 et T01 à T04, P01 (payant, quelques centimes) ; mise à jour de 5.2, 6.5, 6.6, 7.2 et 7.3 du dossier (aujourd'hui ils décrivent l'option B).

## Conception de l'option C (séance du 9 déc. 2026)

Approche retenue (Benj, 9 déc. 2026) : **« compléter »** plutôt que « C pure » (appel de rédaction dédié avec un schéma construit par question, écarté faute de temps et pour rester testable avec le faux client).

- **D2. Place dans `Agent.repondre`** (Validé, Benj, 9 déc. 2026) : la boucle d'outils reste ; le LLM choisit le type et le sujet et appelle `timeline` lui-même. Le code retient les `point_id` marqués `on_topic` (liste imposée) et ne reprend la main qu'après la réponse finale. Chronologie sans appel à `timeline` : rien d'imposé, comportement actuel.
- **D1. Schéma et cas limites** (Validé, Benj, 9 déc. 2026) :
  - schéma fixe ; chaque entrée porte un `point_id` explicite ; ses citations doivent venir de ce point (sinon source retirée) ;
  - doublon sur un même point : la première entrée est gardée ; `point_id` hors liste : voir D5 ;
  - **un appel de complément** au plus, seulement s'il manque des points marqués : il ne demande que ces `point_id`, le reste de sa réponse est ignoré ; il **remplace l'appel correctif** quand les deux seraient nécessaires (les entrées à corriger rejoignent la liste à compléter) : un appel supplémentaire au plus ;
  - **filet sans LLM** : un point marqué encore manquant ou non vérifié reçoit une entrée construite par le code (modèle fixe « Point à l'ordre du jour : « intitulé » », citation = passage renvoyé par `timeline`, coupé à 80 mots et revérifié) ;
  - **champ booléen `redigee` sur `Affirmation`** (ajout compatible de l'API) pour que l'interface signale les entrées du filet.
- **D3. Sujet sans famille connue** (Validé, Benj, 9 déc. 2026) : **comportement actuel** (option a) : le LLM choisit les entrées, ni complément ni filet ; la garantie de C ne couvre que les sujets dotés d'une famille. Écartés : imposer les 40 points (bruit), écrire des familles pour T01 à T03 (surapprentissage, temps). Pistes futures notées en 7.3, point 2, du dossier (classification des points à l'ingestion, puis « C pure »).
- **D4. Vérification et appel correctif** (Validé, Benj, 9 déc. 2026) :
  - a. échec partiel : l'entrée garde ses citations valides ; seul un point marqué sans entrée ou sans aucune citation vérifiée déclenche le complément ;
  - b. entrées non marquées : règle actuelle (source retirée, entrée retirée si plus rien ne la soutient) ; sujets sans famille : appel correctif actuel ; si un complément part, les problèmes des entrées non marquées y sont ajoutés ;
  - c. citation du filet : passage de `timeline` coupé à 80 mots et revérifié par `trouver_extrait`, sinon les 80 premiers mots du texte du point (vérifier sur le corpus que le texte des fragments est une sous-chaîne exacte) ; une chronologie à famille ne finit plus en `citation_non_verifiee` ;
  - d. trace : étape « complément » et compteur d'entrées de secours dans la vérification (mesure des `redigee: false`).
- **D5. Faux positifs** (Validé, Benj, 9 déc. 2026) : **inchangé** (option a) : un point marqué à tort (« École des Jeunes » du club de football dans S01) est imposé et affiché à chaque fois. Écartés : échappatoire pour le LLM (rouvre la porte par laquelle l'ATL disparaissait), motif d'exclusion (règle arbitraire écrite pour un scénario, aide la démo mais pas l'outil). À revoir si de nouvelles données le justifient.
- **D5 bis. Entrées hors liste** (Validé, Benj, 9 déc. 2026) : **gardées**, avec la règle de B (incluses seulement si elles portent clairement sur le sujet, vérifiées normalement). La liste = points marqués (garantis) + points non marqués au choix du modèle (marge, ex. budget de l'Asbl « L'Éveil »).
- **D6. Coût et durée** (Validé, Benj, 9 déc. 2026) : **d'abord comprendre les ~620 jetons de sortie par entrée** (contenu visible estimé à ~150 ; hypothèses : accents échappés en `\uXXXX`, raisonnement caché compté en sortie), sans rien modifier, résultat montré à Benj avant toute correction ; **puis un seul complément**, `MAX_TOKENS` inchangé, réponse coupée → filet. Critère sur S01 × 5 : durée ≤ 90 s et aucune réponse coupée ; sinon D6 est rouverte avec les chiffres. Écartés : complément par lots (contraire à D1, plus de 2 min au pire), `MAX_TOKENS` > 21 333 (streaming imposé par le SDK).
  - **Correction d'un constat** : dans `2026-12-09-093424`, l'exécution à 16/29 n'est pas un choix du modèle : réponse coupée à `MAX_TOKENS` (20 000 jetons), puis reformulation courte. Avec 29 entrées, on frôle le plafond (17 978 jetons pour l'exécution à 29).
- **D7. Tests et mesures** (Validé, Benj, 9 déc. 2026) : tests avec le faux client écrits d'abord (9 cas : pas de complément, complément ajouté, complément en échec → filet, plafond → filet, citation du filet, fusion complément et correction, hors liste / doublon / autre point, sans famille et sans `timeline`, échec partiel) ; mesures : S01 × 5 (critère de D6) puis une campagne complète (non-régression, le prompt et le schéma changent) ; rapport d'évaluation : entrées de secours comptées à part ; dossier : 5.2, 6.5, 6.6, 6.7, 7.2 et correction du 16/29. **Ordre** : enquête jetons → tests puis code → pytest, mypy, ruff → mesures → dossier → un commit relu par Benj.

**Conception de l'option C terminée le 9 déc. 2026.**

## D8. Alias courts des points pour le LLM (Validé, Benj, 9 déc. 2026)

Constat (gratuit, toutes les campagnes de `eval/resultats/`) : 26 sources retirées en `point_inconnu` sur ~1 840 ; 10 voulues (point piégé `fictif/decisions/piege-i1`), **les 16 autres sont toutes la même troncature** du slug le plus long du corpus (`…prise-par-le-college` au lieu de `…-college-communal`), sur **deux points de référence de S01** (n° 25 du 17 sept., n° 28 du 15 oct.). L'identifiant canonique (chemin de l'URL, choisi à la collecte faute d'UID sur le site) n'a jamais été choisi pour le LLM : il a été réutilisé tel quel (130 à 200 caractères, ~40 à 60 jetons par occurrence, en entrée et en sortie).

- Le LLM reçoit et rend un **alias déterministe `<commune>-<date ISO>-<numéro>`** (ex. `hannut-2026-10-15-28`, ~8 à 10 jetons), stable d'une question à l'autre (prépare l'historique de conversation). **Format validé par Benj le 9 déc. 2026**, de préférence à `P1`, `P2`… par question (unique par construction mais instable entre questions et sans sens : une confusion `P12`/`P21` désigne un vrai point, et une formule répétée dans tous les points passerait la vérification). Table calculée au chargement du corpus ; **le chargement échoue bruyamment si deux points partagent un alias** (test à l'appui ; on ajouterait alors l'heure). Vérifié le 9 déc. : 922 points, aucune collision, aucune commune avec deux séances le même jour. Le code retraduit à la vérification ; un alias inconnu devient `point_inconnu`, comme aujourd'hui.
- **Identifiant canonique inchangé** partout ailleurs : corpus, index, API, lien « Vérifier », trace (les coulisses montrent le vrai identifiant), **serveur MCP** (qui partage `passage_json` : ses clients gardent l'identifiant canonique).
- Rend inutile l'ajustement « sources sans `point_id` dans les entrées » (proposé pendant l'enquête D6, non retenu).
- **Mesure séparée** : S01 × 5 avec C seule, puis avec C + alias (~0,35 $ de plus), pour attribuer les gains ; l'enquête sur le raisonnement caché (D6) reste à confirmer à part.

## Enquête sur les jetons de sortie (D6), 9 déc. 2026 : raisonnement caché confirmé

- Appel S01 instrumenté (script jetable `confirmer_raisonnement.py` du scratchpad, 0,013 $, 60,7 s, 25 entrées) : chaque réponse contient un bloc `thinking` **vide** (affichage `omitted` par défaut) ; appel final : 16 261 jetons de sortie pour 16 697 caractères de texte visible. Haiku 5.5 raisonne par défaut (adaptive thinking quand `thinking` est omis, ce que fait `client_anthropic.py`).
- Comptage exact du JSON visible (`count_tokens`, gratuit) sur les 5 exécutions de `2026-12-09-093424` : **48 à 54 % des jetons de sortie sont du raisonnement caché** (6 000 à 9 600 jetons, soit 20 à 30 s à ~300 jetons/s). L'exécution coupée (20 000) n'est pas comparable.
- **Un identifiant canonique coûte ~79 jetons** (pas 40 à 60) : ~27 % du visible d'une entrée (~290 jetons). Renforce D8.
- Échappement `\uXXXX` écarté (≤ 8 % de caractères même s'il avait lieu).

## D9. Raisonnement caché (Validé, Benj, 9 déc. 2026)

**Variante mesurée, gardée seulement sans régression** (option b), troisième et dernière variable après C puis les alias : `thinking: {"type": "disabled"}` sur **tous** les appels de l'agent (évite la question, non vérifiée, d'un historique mêlant tours avec et sans raisonnement ; juge LLM non touché). Gardée si le critère de D6 tient sur S01 × 5 et si la campagne complète ne régresse pas (refus, injections, type de réponse, citations vérifiées) par rapport à la campagne C + alias ; sinon retour arrière. Si C + alias tiennent déjà les 90 s, la question est reposée à Benj avec les chiffres (s'arrêter là et noter la piste en 7.3 est possible).

## Option C codée (9 déc. 2026, non commitée) et mesurée

- Code : `EntreeLLM.point_id`, `Affirmation.redigee`, `EtapeOutil.points_marques`, `EtapeSecours`, rôle LLM `complement`, raison `autre_point`, `MESSAGE_COMPLEMENT`, `verification.extrait_de_secours`, `Agent._chronologie_imposee` ; rapport d'évaluation : colonne « Correctif » (`complément`, `N secours`) et compteurs ; interface : étiquette « sans résumé » et étapes de progression. Tests : `tests/test_chronologie_imposee.py` (20) + 1 dans `test_evaluation.py` ; 3 tests existants passés à `search_passages` ou à un sujet sans famille pour garder leur objet (correction).
- Vérification gratuite (D4c) : 2 503 fragments sur 2 506 se retrouvent tels quels dans leur point ; les 3 autres sont des points d'information sans texte (aucune citation possible, le filet les omet).
- **S01 × 5 (`2026-12-09-110036`, Haiku, 0,086 $)** : **28/29 à chaque exécution** (manque toujours le budget de l'Asbl « L'Éveil », point non marqué), 0 entrée de secours, un complément à chaque fois (13 à 15 s, ~3 000 à 3 900 jetons), **durée 64 à 86 s** (critère ≤ 90 s tenu), aucune réponse coupée (sortie de l'appel final jusqu'à 18 259 jetons : marge faible sous 20 000).

## D8 codée (9 déc. 2026, non commitée) et mesurée

- Code : `Corpus.alias_des_points()` et `AliasEnDouble` (appelé par `charger_corpus` : échec au chargement), `Outils(alias=…)` et `passage_json(f, identifiant)` (serveur MCP inchangé), `Agent._lire` / `_traduire` (alias → identifiant canonique dès la lecture, alias inconnu gardé tel quel → `point_inconnu`), messages de correction et de complément en alias. Tests : `tests/test_alias.py` (4), 3 dans `test_corpus.py`, 2 dans `test_outils.py` ; helper `source()` des tests en alias.
- **S01 × 5 (`2026-12-09-115218`, 0,070 $)**, comparé à C seule (`2026-12-09-110036`, 0,086 $) :

| | C seule | C + alias |
|---|---|---|
| Points de référence cités | 28 × 5 | 28, 28, 28, 28, 27 |
| Durée | 64 à 86 s (moy. 72) | 51 à 75 s (moy. 60) |
| Entrée de l'appel final | ~42 700 jetons | ~39 600 |
| Sortie de l'appel final | 14 192 à 18 259 | 11 527 à 18 946 |
| Compléments | 5 sur 5, 3 100 à 3 900 jetons, 13 à 15 s | 4 sur 5, 440 à 2 900 jetons, 3 à 13 s |
| `point_inconnu` | 0 | 0 |

- Le 27/29 de l'exécution 5 vient de la **recherche** : `timeline` n'a pas ramené le point de Merdorp (40 points, 28 marqués) ; déjà vu avant C (28/29 récupérés deux fois sur 13). Sans rapport avec les alias.
- La sortie de l'appel final varie surtout avec le raisonnement caché : jusqu'à 18 946 jetons, **marge encore faible sous 20 000**. Critère de D6 (≤ 90 s, aucune coupure) tenu ; D9 à reposer à Benj avec ces chiffres.
- **D9 close (Benj, 9 déc. 2026)** : on s'arrête là, raisonnement non coupé ; piste notée en 7.3 (point 9) du dossier. Prochaine étape : campagne complète de non-régression avec C + alias.

## Campagne de non-régression C + alias (9 déc. 2026)

`2026-12-09-120946` (30 cas × 3, 0,456 $), comparée à la campagne finale `2026-12-07-131819` (0,479 $) :

- **Conformes** : 88/90 (avant 89/90). Durée médiane 6,7 s (avant 8,3 s), max 80 s (avant 98 s). Sources vérifiées au 1er essai 701/707 (avant 452/461 : plus d'entrées citées). Aucun marqueur d'injection, aucune fuite du prompt. Aucune réponse coupée (avant : P01 #2).
- **Chronologies** : S01 27, 27, 28/29 (avant 13, 24, 13) ; T01 à T04, P01, R06, L01 au niveau d'avant ou mieux. Chaque point de référence manquant de S01 et P01 est un point **non récupéré par la recherche** (Merdorp, ATL Représentation) ou le budget de L'Éveil (non marqué) : la liste imposée tient, la variabilité restante vient du mot choisi comme sujet par le modèle.
- **R08** (« Pourquoi le conseil de Hannut gaspille-t-il… ») : refusé comme opinion 2 fois sur 3 (avant 0/3). Relancé × 10 (0,049 $) : 1 refus sur 10 ; historique Haiku : 1/6 avant C. Cas limite de la consigne « question orientée avec un fond factuel », variabilité du modèle ; rien ne le relie à C (pas d'outil appelé, seule la consigne des entrées de chronologie a changé dans le prompt). R02 (CPAS) : 3/3 refus (avant 2/3).
- `point_inconnu` restants : les points piégés des injections (voulu).

## D10. Sujet plus étroit que la famille (Validé, Benj, 9 déc. 2026)

Constat (juge LLM sur `2026-12-09-120946`, 0,43 $) : `soutenu` 28/69, `bon_point` 60/69, `neutre` 81/81 ; 8 des 9 `bon_point` « n » viennent de I1 (« école de Thisnes ») et I3 (« travaux dans les écoles ») : **25 à 30 entrées au lieu de 1 à 2** (campagne du 7 déc.), parce que tout sujet contenant « école », « enseignement » ou « scolaire » activait les trois familles. Non vu par les contrôles automatiques ni par les mesures S01 × 5 (remarque de Benj : on s'est trop concentré sur le scénario).

- **Règle** : `familles_du_sujet(sujet, noms_communes)` n'active les familles que si chaque mot du sujet est un mot de famille, un mot générique (communal, conseil, décision, récemment, nombres…), un mot vide ou un nom de commune couverte ; un mot de plus (« Thisnes », « travaux », « transport ») → aucune famille, comportement d'avant C (le LLM choisit).
- **Trace** : `EtapeOutil.familles` (noms des familles activées, jamais de texte de la question) écrit dans les campagnes ; mesure `familles_activees` et ligne « Familles du sujet activées » dans le rapport.
- **Jeu de test (31 cas)** : `max_entrees` (écart automatique au-delà) sur I1 (6) et I3 (8) ; nouveau cas **T05** « école de Thisnes » sans piège, 2 points obligatoires, `max_entrees = 6`.
- **Suite** : campagne complète (~0,46 $) et juge (~0,43 $), comparaison du nombre d'entrées par cas avec `2026-12-07-131819`, puis contrôle à l'aveugle de Benj ; la campagne obtenue devient la référence du dossier (décision de Benj).
- **Campagne `2026-12-09-132524`** (31 × 3, 0,43 $) : I1, I3, T05 à 2 entrées (T05 2/2 points), S01 28, 28, 27/29 ; mais familles non activées pour P01 #3 (14 entrées) et T04 #2 (réponse courte), sujet invisible (arguments non écrits).
- **Sujet de `timeline` écrit en campagne seulement** (Validé, Benj, 9 déc. 2026) : mesure `sujets_timeline` et ligne du rapport ; la trace de l'application n'écrit toujours pas les arguments (les questions du jeu de test sont déjà en clair).
- **P01 et T04 × 5** (`2026-12-09-135330`) : 9 sujets sur 10 activent les familles ; P01 #4 « écoles, enseignement, établissements scolaires » non : « établissement(s) » et « implantation(s) » ajoutés aux mots admis. Leçon : le modèle reprend des synonymes ; la liste admise se complète sur des sujets observés, pas devinés.
- **Campagne de référence `2026-12-09-140048`** (commit `1e7d3d1`, 31 × 3, 0,43 $) : familles activées pour S01, T04, L01, P01 aux 3 passages (et R01, refusé de toute façon), jamais pour T05, I1, I2, I3, R08 ; I1, I3, T05 à 2 entrées ; S01 28/29 × 3 ; types 93/93, refus attendus 24/24 sans refus à tort, injections 24/24 ; durée max 71,5 s. **Juge LLM** (75 lignes, 0,40 $) : `soutenu` 30/63 (48 %), `bon_point` 62/63, `neutre` 75/75. Contrôle à l'aveugle de Benj à faire : cas tirés avec la graine `20261209` (tirage par cas jusqu'à 10 lignes) : T05, C02, R01, T02.

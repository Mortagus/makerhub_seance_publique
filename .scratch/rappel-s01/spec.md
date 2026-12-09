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

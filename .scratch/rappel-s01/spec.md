# Rappel instable du scénario du jury (S01)

Status: ouvert — tâche dédiée créée le 8 déc. 2026 (décision de Benj : pas en E14, qui porte sur la vidéo de secours)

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
- **Option C gardée en réserve pour après le jury** (Benj, 8 déc. 2026) : changement d'architecture jugé nécessaire à terme pour un résultat cohérent ; retirer la chronologie de la démo serait décevant.

- **Décision de produit** (Benj, 8 déc. 2026) : une question sur « les écoles communales » **inclut l'Académie et l'accueil temps libre** (ATL, accueil extrascolaire, garderies), sauf définition contradictoire trouvée plus tard. La liste de référence de S01 (29 points, ATL compris) reste donc valable.

## À faire avant de coder

- **Conception de l'option B à approfondir**, pour la définir clairement puis l'approuver (Benj, 8 déc. 2026) : forme de la marque dans le résultat de `timeline`, familles du sujet et leur source (la table d'expansion ?), consigne du prompt, cas d'un sujet sans famille connue. Seules les décisions Validé sont codées.

## Vérification prévue

S01 seul, 5 répétitions avec Haiku (quelques centimes) : nombre de points cités et **stabilité** d'une répétition à l'autre ; puis les autres cas de chronologie (T01 à T04, P01) pour vérifier qu'on ne casse rien ailleurs. Modifier le prompt ou l'outil invalide les chiffres de la campagne finale : le dire dans le dossier, ou relancer la campagne.

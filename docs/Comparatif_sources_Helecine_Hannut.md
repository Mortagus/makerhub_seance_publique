# Comparatif des sources : Hélécine et Hannut (site communal et Délibérations.be)

> Test réalisé le 23 octobre 2026 avec la règle des 5 minutes et la méthode « tracer une décision » (voir `Methode_selection_commune.md` et `Cas_test_Helecine.md`). Objectif : vérifier si **Délibérations.be** met plus de documents à disposition que les sites communaux (hypothèse H8). Les chiffres viennent de lectures de pages web et de quelques téléchargements ; ils sont **à confirmer à la main** pour tout ce qui est marqué ⚠️.

## 1. Résultat en une ligne

**H8 n'est pas confirmée telle quelle.** À Hannut, le site communal offre **plus** de séances que Délibérations.be. À Hélécine, les deux sources sont **complémentaires** : les procès-verbaux du site s'arrêtent fin 2023, Délibérations.be commence en octobre 2023. Et surtout : **le contenu des décisions sur Délibérations.be n'a pas pu être vérifié** (voir section 4).

## 2. Hélécine

| | Site communal (helecine.be) | Délibérations.be |
|---|---|---|
| **Ordres du jour** | 35 documents, du 13 déc. 2022 au 20 août 2026 | Non applicable (le portail présente les décisions) |
| **Procès-verbaux** | 10 documents, du 24 nov. 2022 au 9 nov. 2023 ⚠️ | Non applicable |
| **Séances listées** | ~36 (ordres du jour) | **28**, du 18 oct. 2023 au 20 août 2026 (2 en « projet de décision ») |
| **Format** | PDF avec texte extractible (testé sur 3 documents) | Pages web ; **contenu des décisions non vérifié** ⚠️ |
| **Classement par thème** | Non | Oui : 30 « matières », dont *Enseignement*, *Bâtiments communaux*, *Petite enfance* |
| **Début de publication** | 2022 | Oct. 2023, ce qui correspond au calendrier du décret pour les communes de moins de 12 000 habitants |

**Lecture** : pour les **écoles communales**, on dispose d'un côté des PV détaillés (2022 à 2023), de l'autre des décisions publiées depuis octobre 2023 sur le portail. Si le portail contient bien le texte des décisions, **les deux sources mises bout à bout couvriraient environ 3 ans et 9 mois**, avec un recouvrement en automne 2023 qui permettrait de **comparer** les deux sources.

**Attention** : sur le site communal, aucun procès-verbal après novembre 2023 n'est apparu dans la lecture. Soit ils ne sont pas publiés, soit la page n'a pas été lue en entier. À vérifier à la main.

## 3. Hannut

| | Site communal (hannut.be) | Délibérations.be |
|---|---|---|
| **Séances** | **19** : 11 en 2025 (30 janv. → 16 déc.) + 8 en 2026 (22 janv. → 15 oct.) | **10**, du 20 nov. 2025 au 15 oct. 2026 (3 en « projet de décision ») |
| **Documents** | Ordre du jour et procès-verbal par séance (PDF) | Décisions par séance ⚠️ |
| **Texte exploitable** | ✅ testé : PV du 16 déc. 2025 (65 pages, environ 27 800 mots) et ordre du jour du 15 oct. 2026 (2 pages) | Non vérifié |
| **Profondeur** | 2025 et 2026 sur la page lue ; archives antérieures non vues ⚠️ | ~11 mois |
| **Classement par thème** | Non | Oui : 29 « matières » |
| **Lien entre les deux** | La page du conseil communal renvoie vers le portail | — |

**Lecture** : à Hannut, **le site communal est plus complet** (19 séances contre 10), et ses documents sont immédiatement exploitables. Le portail commence en novembre 2025, probablement parce que la commune a commencé à y publier plus tard que le calendrier du décret.

### Les écoles à Hannut : une matière beaucoup plus riche

L'ordre du jour du 15 octobre 2026 contient **plus d'une dizaine de points sur l'enseignement fondamental** (organisation générale pour 2026/2027, encadrement pédagogique complémentaire, désignations et ratifications concernant le personnel enseignant, commission paritaire locale…). Le PV du 16 décembre 2025 comprend aussi une rubrique « Enseignement » et un point sur la représentation communale à la commission paritaire locale.

Deux conséquences importantes :
1. **Volume** : Hannut offre beaucoup plus de matière sur le thème qu'Hélécine.
2. **Données personnelles** : les points sur le « personnel enseignant » suggèrent que des **désignations nominatives** figurent dans les documents (non vérifié dans le détail). Cela touche directement les compétences du Masterbadge sur le RGPD : il faudra décider de filtrer ou d'anonymiser.

**Nuance sur le cadrage institutionnel** : les désignations du personnel enseignant sont des décisions du **pouvoir organisateur** (la commune) : elles apparaissent dans les documents. Ce qui relève de la Communauté française, c'est le **statut** (règles, conditions) et non chaque nomination. La ligne « conditions de travail des enseignants » du tableau de `Cadrage_institutionnel.md` reste valable pour le statut, mais une question sur « qui a été désigné dans l'école X » pourrait trouver une réponse communale.

## 4. Limites rencontrées avec Délibérations.be

| Constat | Conséquence |
|---|---|
| Les pages de séance renvoient la **liste des séances** et des filtres, **sans les points** de décision, lorsqu'elles sont lues sans navigateur ⚠️ | Le contenu des décisions est probablement chargé dynamiquement : **à vérifier dans un navigateur** |
| Le flux RSS ne donne que les **titres de séances** (15 dernières), sans description | Pas de moyen simple d'obtenir le contenu |
| L'**API** du portail refuse l'accès sans autorisation | Pas d'accès programmatique officiel |
| `robots.txt` : **délai de 120 secondes** entre requêtes et interdiction des chemins de recherche | Une collecte automatisée serait lente et doit respecter ces règles ; elle n'est pas adaptée à un MVP de 6 jours |
| Aucune licence de réutilisation lue | À clarifier (E5) |

**Conséquence pour le projet** : même si le portail contient tout, **l'ingestion serait plus difficile qu'avec les PDF des sites communaux**. Pour la V0, les **PDF des sites communaux** sont la voie la plus sûre. Le portail devient une **source complémentaire** ou une **piste de généralisation** (même format pour toutes les communes), pas la base du MVP.

## 5. Évaluation provisoire avec la méthode

Notes **indicatives** (0 à 3), fondées sur un échantillon minuscule ; elles servent surtout à tester la grille.

| Critère (poids) | Hélécine (site) | Hannut (site) |
|---|---|---|
| Accessibilité (25) | 3 : URLs prévisibles, PDF directs | 3 : URLs de téléchargement, PDF directs |
| Qualité du texte (25) | 3 : texte extrait sans problème | 3 : texte extrait sans problème |
| Pertinence pour le thème (20) *(critère remplacé depuis par « Exhaustivité et diversité des documents » ; notes à refaire)* | 2 : une chaîne de décisions claire, mais peu de matière | 3 : nombreux points sur l'enseignement |
| Volume et profondeur (15) | 1 : PV seulement 2022-2023 sur le site ⚠️ | 2 : 19 séances, mais 2 ans seulement ⚠️ |
| Vérifiabilité (10) | 3 : documents lisibles, points bien titrés | 2 : PV très longs (65 pages) |
| Homogénéité des formats (5) | 3 : même modèle d'une séance à l'autre | 3 : numérotation régulière |
| **Score /100** (approx.) | **≈ 83** | **≈ 92** |

Calcul : somme des (note × poids) divisée par 3. Écart d'environ **8 points**, au-dessus du seuil de départage de 5 points, mais calculé sur un échantillon minuscule et avec des notes en partie estimées : il ne suffit pas à trancher seul. Les **indicateurs d'intérêt** (récurrence d'un sujet, questions non triviales) départageraient : Hannut offre plus de variété, Hélécine une chaîne de décisions déjà lisible.

## 6. Ce qu'on peut dire à ce stade

- ✅ Les **deux communes** ont des documents **en ligne, en texte exploitable, bien structurés**.
- ✅ **Hannut** a nettement **plus de matière sur les écoles**, mais aussi un **volume de texte** bien supérieur (un PV de 65 pages) et des **données nominatives** possibles.
- ⚠️ **Hélécine** a un historique **plus long mais plus mince** et un trou de publication des PV après 2023 (à confirmer).
- ❌ L'hypothèse « Délibérations.be offre le plus de documents » n'est **pas confirmée**.
- ⚠️ Le contenu du portail reste **à vérifier à la main**.

## 7. À faire, par ordre de priorité

1. **Vérification manuelle (5 minutes, dans ton navigateur)** : ouvrir `https://www.deliberations.be/helecine/decisions`, choisir une séance (par exemple 20 août 2026), puis filtrer sur la matière « Enseignement ». Noter : voit-on le **texte** des décisions ? y a-t-il des **pièces à télécharger** ? Faire de même pour Hannut.
2. Vérifier l'existence de **PV d'Hélécine après novembre 2023** (page des procès-verbaux du site).
3. Vérifier les **archives de Hannut** avant 2025.
4. Lire les **conditions de réutilisation** des deux sites communaux.
5. Compter, sur 5 séances de chaque commune, les **points relatifs aux écoles**.
6. Décider si une **seconde commune** est nécessaire (par exemple une troisième pour départager).

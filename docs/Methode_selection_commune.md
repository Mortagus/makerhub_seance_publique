# Méthode de sélection de la commune

> Document de méthode du projet « application citoyenne » (voir `Brainstorm_app_citoyenne.md`). Statut : **brouillon à valider**. Objectif : choisir la commune **de façon reproductible et justifiable**, plutôt qu'au feeling. La méthode pourra être expliquée dans le projet ; elle ne sera pas forcément présentée au jury.

## 1. Pourquoi une méthode ?

- Le choix du corpus est le plus gros levier de faisabilité du projet : mauvais corpus = jours perdus.
- On ne connaît pas à l'avance les communes candidates. Il faut donc une façon **systématique de les trouver, les filtrer et les comparer**.
- Une décision tracée est **défendable** (« pourquoi cette commune ? ») et la méthode **se réutilise** pour une autre commune ou un autre niveau de pouvoir. C'est aussi un argument de généralisation du projet.

## 2. Principes

1. **Limitée dans le temps** : la sélection fait partie des 6 jours du projet, donc elle est **raccourcie** : maximum **une demi-journée au total**, et **règle des 5 minutes** à l'étape 2. Tester coûte moins cher que débattre.
2. **Éliminer avant de comparer** : les critères bloquants passent avant les critères de confort.
3. **Mesurer sur pièces** : chaque score vient d'une observation (documents réellement ouverts), pas d'une impression.
4. **Tracer la décision** : une fiche par commune, un tableau de synthèse, une justification écrite.
5. **Deux questions distinctes** : la commune est-elle **faisable** (on peut exploiter ses documents) et est-elle **intéressante** (elle offre assez de matière pour une démonstration) ? On répond à la première avant la seconde (voir « Faisabilité et intérêt »).
6. **Pas de thème imposé** : l'application ingère **tous les ordres du jour et procès-verbaux** des communes retenues, classés par thème dans une **liste fixe** (celle de Délibérations.be). Les « écoles communales » ne sont qu'un **exemple de démonstration**. La commune se juge donc sur l'**exhaustivité et la diversité** de ses documents, pas sur un thème particulier.

## 3. Les étapes

### Piste à tester en premier : Délibérations.be

Une recherche a fait apparaître le portail **Délibérations.be** (développé par IMIO), qui publie les décisions des conseils communaux wallonnes en vertu d'un **décret du 18 mai 2022**. Selon la page du site (lecture rapide, **à vérifier**) :
- la publication est obligatoire, avec un calendrier selon la taille : communes de **50 000 habitants et plus** depuis septembre 2022, de **12 000 à 49 999** depuis avril 2023, **moins de 12 000** depuis octobre 2023 ;
- les décisions sont consultables par séance, avec filtres (date, matière, mandataire, année) ;
- les documents sont publiés avec des archives signées (ASiC), ce qui suggère une **structure homogène d'une commune à l'autre**.

Si cela se confirme, c'est une source **commune à toutes les communes wallonnes**, potentiellement plus structurée que des PDF de sites communaux disparates. Le **test à faire en premier** : est-ce exploitable (format, export, conditions de réutilisation) ? Les conditions de réutilisation ne sont **pas indiquées** sur la page lue. Conséquences si c'est exploitable :
- le choix de la commune devient moins critique (même format partout) ;
- la **profondeur historique est limitée** (au mieux depuis 2022 ou 2023, donc 2 à 3 ans) ;
- le projet gagne en généralisation : changer de commune = changer un paramètre.

### Étape 1 : constituer la longue liste (10 à 15 communes)

Comme aucune liste n'existe encore, on la construit par **règles de sélection** plutôt que par intuition :

| Règle | Raison |
|---|---|
| Communes de taille **intermédiaire** (ordre de grandeur indicatif : 10 000 à 50 000 habitants, à ajuster) | Ni trop peu de matière (Hélécine), ni trop de services et de documents (Liège) |
| Communes **wallonnes francophones** | Documents en français (décision prise pour V0) |
| Si possible **proches de toi ou connues de toi** | Permet de juger la qualité des réponses |
| Hélécine et Liège ajoutées comme **bornes de référence** | Servent à calibrer la grille : « petit » et « grand » |

**Périmètre : Région wallonne uniquement** (décision pour la V0).

**Longue liste proposée** (populations issues du fichier Statbel « structure de la population » 2026, agrégées par commune ; la liste est une **proposition non vérifiée** quant aux publications de documents) :

| Commune | Province | Population (Statbel 2026) | Pourquoi elle est sur la liste |
|---|---|---|---|
| **Hélécine** *(borne basse)* | Brabant wallon | 3 926 | Ta commune ; premier test réussi (voir `Cas_test_Helecine.md`) ; volume à mesurer |
| **Liège** *(borne haute)* | Liège | 198 102 | Référence « grande ville » |
| Jodoigne | Brabant wallon | 15 030 | Voisine d'Hélécine |
| Hannut | Liège | 17 295 | Voisine d'Hélécine |
| Waremme | Liège | 15 427 | Proche d'Hélécine |
| Éghezée | Namur | 16 970 | Proche d'Hélécine |
| Grez-Doiceau | Brabant wallon | 14 049 | Proche ; des PV en PDF y sont apparus dans une recherche |
| Gembloux | Namur | 26 573 | Taille intermédiaire, ville universitaire |
| Wavre | Brabant wallon | 35 735 | Taille intermédiaire, chef-lieu de province |
| Ottignies-Louvain-la-Neuve | Brabant wallon | 31 823 | Ville universitaire, beaucoup d'écoles |
| Nivelles | Brabant wallon | 29 830 | Taille intermédiaire |
| Huy | Liège | 21 913 | Taille intermédiaire, province de Liège |
| Andenne | Namur | 28 239 | Taille intermédiaire |
| Malmedy | Liège | 12 973 | Des PV en PDF y sont apparus dans une recherche |
| Manage | Hainaut | 24 249 | Des PV en PDF y sont apparus dans une recherche |

Choix de la liste : communes de **12 000 à 50 000 habitants** (bande « moyenne », qui correspond aussi à la deuxième vague de publication du décret, avril 2023). Dans le fichier Statbel, cette bande contient **81 communes wallonnes** sur 261 (171 de moins de 12 000 habitants, 9 de 50 000 et plus) : la liste ci-dessus n'en est donc qu'un échantillon. Elle est composée principalement de communes **proches d'Hélécine** pour faciliter la vérification, plus quelques communes d'autres provinces pour la diversité. Elle n'est **ni exhaustive ni validée** : n'importe quelle autre commune de la région peut y être ajoutée.

### Étape 2 : règle des 5 minutes (go / no-go)

C'est le filtre principal, volontairement simple :

> **En 5 minutes, si on ne trouve pas de sources de données fiables et structurées pour la commune, on passe à la suivante.**

« Fiables et structurées » se vérifie en trois contrôles rapides, dans cet ordre :

| Contrôle | Test rapide | Échec = on passe |
|---|---|---|
| **E1. Documents en ligne** (ordres du jour, procès-verbaux ou délibérations) | Trouver la page de publication (ou la commune sur Délibérations.be) | Introuvable en quelques minutes |
| **E2. Texte exploitable** | Ouvrir 2 ou 3 documents, copier du texte (pas des images de pages) | Scans ou texte inutilisable |
| **E3. Structure régulière** | Les documents suivent le même schéma d'une séance à l'autre | Chaque document est différent |

Les deux autres éliminatoires, **réutilisation autorisée** (conditions lues) et **profondeur d'au moins 2 ans**, se vérifient **seulement sur la commune pressentie**, pas sur toutes (gain de temps).

### Étape 3 : test approfondi (environ 30 minutes, uniquement pour les 2 ou 3 meilleures communes)

Pour chaque commune qui passe le filtre, un protocole identique :

1. **Compter** les documents disponibles sur la période (par séance et par année).
2. **Ouvrir 5 documents** pris au hasard et noter : format, structure, qualité du texte.
3. **Relever la diversité des thèmes** : sur 5 documents, combien de thèmes de la liste fixe apparaissent, et certains reviennent-ils sur plusieurs séances (utile pour « dernières décisions sur le sujet Y ») ?
4. **Tenter 3 questions** dont tu devines la réponse en lisant les documents (test de faisabilité du jeu de test).
5. **Noter** les difficultés (liens cassés, scans, formats mixtes, nommage incohérent).

Tout est consigné dans une **fiche de test** (modèle en section 6).

### Étape 3 bis : tracer une décision (départage)

Pour les 2 ou 3 communes restantes, on retrace **une décision réelle sur un thème au choix** (les écoles communales servent d'exemple) de bout en bout (qui a décidé, quand, dans quel organe, quel document, lisible ou non). Procédure détaillée dans `Cadrage_institutionnel.md`, section 5. Les résultats alimentent les critères *accessibilité*, *qualité du texte* et *intérêt*.

### Étape 4 : notation pondérée

Chaque critère est noté de 0 à 3, multiplié par son poids.

| Critère | Poids | 0 | 3 |
|---|---|---|---|
| **Accessibilité** (téléchargement simple, structure de publication stable) | 25 | Page introuvable ou fragile | Liens directs, structure régulière |
| **Qualité du texte** | 25 | Scans, texte brouillé | Texte propre, structure cohérente |
| **Exhaustivité et diversité des documents** | 20 | Documents manquants (par exemple ordres du jour sans procès-verbaux, trous dans les séances) et peu de thèmes différents | Ordres du jour **et** procès-verbaux pour toutes les séances de la période, couvrant de nombreux thèmes |
| **Volume et profondeur** | 15 | Quasi rien, ou volume ingérable | Quelques dizaines à centaines de documents sur 2 à 3 ans |
| **Vérifiabilité** (on peut contrôler une réponse en relisant le document) | 10 | Documents trop longs, confus ou sans repères pour contrôler | Documents lisibles, points bien titrés, passages faciles à retrouver |
| **Homogénéité des formats** | 5 | Chaque séance est différente | Structure identique d'un document à l'autre |

**Score total** sur 300 points (3 × somme des poids), à ramener sur 100. Les poids sont **un choix de ma part** : ils reflètent que, pour ce projet, l'exploitabilité du texte compte plus que la taille. Ils sont à discuter avec toi, mais **à figer avant de noter** pour éviter de les ajuster en fonction du résultat souhaité.

### D'où viennent les poids ?

Soyons clairs : **ce ne sont pas des valeurs scientifiques**. C'est un jugement que j'ai formulé, selon un raisonnement simple en trois idées :

1. **Pondérer selon ce qui peut faire échouer le projet.** Si le texte est illisible ou inaccessible, on ne peut rien indexer : le projet s'arrête. Ces deux critères (accessibilité, qualité du texte) reçoivent donc les plus gros poids, 25 chacun, soit la moitié du total.
2. **Puis selon ce qui rend le projet convaincant.** Un corpus qui parle du thème (20) et qui a assez de matière (15) permet de faire une vraie démonstration, mais ce sont des problèmes qu'on peut contourner (changer de thème, ajouter des documents).
3. **Enfin selon ce qui facilite le travail sans le bloquer.** Vérifiabilité (10) et homogénéité des formats (5) facilitent les tests et le code, mais ne les empêchent pas.

L'ordre est donc : **ce qui bloque > ce qui convainc > ce qui facilite**. L'ordre est assez défendable, les valeurs exactes beaucoup moins.

Pour tester la solidité du choix, on peut après coup **modifier les poids** (par exemple tout à 1) et voir si le classement change. Si la même commune gagne, le choix est robuste. Sinon, les poids décident et il faut s'en méfier. Cette « analyse de sensibilité » est un bon sujet à raconter à la présentation.

### Faisabilité et intérêt : deux questions différentes

Une commune peut être **très faisable** (documents propres, bien structurés) mais **peu intéressante** (peu de décisions, rien qui revienne dans le temps) : la démonstration serait plate. Inversement, une commune riche mais illisible est inutilisable. Il faut donc séparer :

| Question | Ce qu'elle mesure | Quand on la pose |
|---|---|---|
| **Faisabilité** : peut-on exploiter ses documents ? | Accessibilité, qualité du texte, structure, volume | Étapes 2 à 4 (déjà dans la grille) |
| **Intérêt** : vaut-elle la peine d'être traitée ? | Richesse de la matière pour démontrer l'outil | Après la faisabilité, en **départage** (étape 5) |

**Indicateurs d'intérêt proposés** (observables en 15 à 30 minutes) :

| Indicateur | Question à se poser | Pourquoi c'est utile |
|---|---|---|
| **Récurrence d'un sujet** | Existe-t-il un sujet qui apparaît dans au moins 3 séances différentes ? | Sans cela, pas de chronologie sourcée (niveau 1 de l'historique) |
| **Densité de décisions** | Combien de points à l'ordre du jour par séance ? | Trop peu = pas de matière, trop = bruit |
| **Variété des types de documents** | Décisions, budgets, règlements, questions de conseillers… | Permet des questions de nature différente |
| **Questions à réponse non triviale** | Peut-on écrire 5 questions dont la réponse demande de croiser plusieurs documents ? | C'est ce qui rend la démo convaincante |
| **Cas de refus naturels** | Peut-on écrire 3 questions plausibles dont la réponse n'est pas dans les documents ? | Teste le refus explicite |
| **Lien avec le quotidien d'un citoyen** | Le sujet touche-t-il vraiment des habitants (travaux, écoles, taxes) ? | Donne du sens à la démonstration |

**Règle de départage** : à score de faisabilité proche (écart de moins de 5 points), on retient la commune qui satisfait le plus d'indicateurs d'intérêt, en commençant par la **récurrence d'un sujet**. Cette règle ne modifie pas la grille déjà validée ; elle la complète.

Remarque : **le thème et la commune sont liés**. Choisir d'abord un thème puis une commune qui en parle peut mener à un faux choix. On préfère évaluer **plusieurs thèmes candidats** (section 4) dans chaque commune testée et retenir le couple (commune, thème) le plus riche.

### Étape 5 : décision et trace

- Retenir la commune au meilleur score, **sauf si** un critère éliminatoire ou une alerte importante est apparue.
- En cas d'égalité ou d'écart faible (moins de 5 points) : départager par **vérifiabilité**, puis par **homogénéité des formats**.
- Consigner la décision dans un court **journal de décision** : date, communes comparées, scores, justification, risques résiduels, plan B (la deuxième commune).

### Étape 6 : conditions de réévaluation

La décision n'est pas définitive. On la rouvre si, pendant la V0 :
- le volume ou la qualité s'avèrent bien plus faibles qu'estimé ;
- plus de 20 % des documents sont inexploitables à l'ingestion ;
- le jeu de test ne peut pas être constitué.

> **Mise à jour (supersede les décisions précédentes de cette section)** : le thème n'est **pas une limite du périmètre**. Les « écoles communales » restent un **exemple de démonstration**, et la classification se fait avec la **liste fixe de thèmes de Délibérations.be** (validée). Cette section est conservée comme **historique du raisonnement** (compétences de la commune et de la Communauté française), qui reste utile pour l'orientation entre niveaux de pouvoir.

## 4. Le thème « éducation » est-il le bon ?

**Ton doute est fondé.** D'après les sources consultées, l'enseignement est une **compétence des Communautés** : pour le francophone, c'est la **Fédération Wallonie-Bruxelles** qui adopte les décrets, subventionne les écoles et fixe les statuts du personnel. Petite nuance sur ta formulation : ce n'est donc pas la **Région wallonne** mais la **Communauté française** (deux niveaux distincts, même s'ils couvrent en partie le même territoire). Les conditions de travail des enseignants ne relèvent donc pas du conseil communal.

Ce que la commune garde, **probablement** (à vérifier dans les documents) : être **pouvoir organisateur de ses écoles communales** (bâtiments, travaux, équipements, personnel d'entretien et parfois d'accueil), l'**accueil extrascolaire**, le **transport**, la **sécurité aux abords des écoles**. Je n'ai pas trouvé de source détaillant précisément cette répartition pour les écoles communales : à confirmer.

### Trois façons de traiter le problème

| Option | Description | Pour | Contre |
|---|---|---|---|
| **A. Recadrer** : « écoles communales » (infrastructure, accueil, mobilité scolaire) | Garde le thème éducation, mais limité à ce que la commune décide vraiment | Garde ton idée initiale, parle aux parents | Matière potentiellement plus mince ; ne répond pas aux questions sur les enseignants |
| **B. Changer de thème** vers un thème pleinement communal | Voir la liste ci-dessous | Plus de matière, moins de décalage entre question et documents | Perd le fil « éducation » |
| **C. Monter d'un niveau** (documents de la Fédération Wallonie-Bruxelles) | L'éducation redevient le bon sujet | Cohérent avec le thème | Contredit la décision « une commune », autre type de documents, hors périmètre V0 |

**Recommandation provisoire** : option **B ou A**, tranchée **sur données** (voir plus bas), et option C gardée comme version future. Le décalage entre les attentes d'un citoyen (« que fait-on pour les enseignants ? ») et le contenu des documents communaux reste utile : c'est un **cas de refus explicite** à tester.

### Thèmes candidats (relevant clairement de la commune)

| Thème | Exemples de questions citoyennes | Atout | Risque |
|---|---|---|---|
| **Mobilité et voirie** | « Quels travaux de voirie sont décidés dans mon quartier ? » | Très concret, récurrent | Beaucoup de détails techniques |
| **Écoles communales** (option A) | « Quels travaux dans les écoles de la commune ? » | Parle aux parents, lien avec le thème initial | Matière à vérifier |
| **Urbanisme et aménagement** | « Quels projets de construction sont discutés ? » | Fort intérêt local | Vocabulaire juridique |
| **Environnement, énergie, propreté** | « Que décide la commune sur les déchets ou l'énergie ? » | Thème actuel | Mélange de sujets |
| **Finances et fiscalité** | « Quelles taxes ont changé depuis 2023 ? » | Revient chaque année, idéal pour la chronologie | Tableaux de chiffres difficiles à indexer |
| **Logement, action sociale** | « Que fait la commune pour le logement ? » | Utilité sociale | Documents parfois sensibles (données personnelles) |
| **Sécurité et police** | « Quel budget pour la zone de police ? » | Intérêt public | Compétence partagée, documents parfois peu détaillés |

### Comment choisir le thème : sur données

Pendant le test d'une commune (étape 3), on compte pour **chaque thème candidat** : le nombre de séances où il apparaît, le nombre de décisions, la qualité du texte associé. Le thème retenu doit :
1. relever **clairement** de la commune ;
2. **revenir dans au moins 3 séances** (pour la chronologie) ;
3. permettre d'écrire des **questions de citoyen** sans jargon ;
4. être **d'actualité**, ce qui s'apprécie plus facilement : il suffit qu'il parle aux gens.

Le thème « éducation » reste un **candidat parmi d'autres**, sous la forme « écoles communales ».

## 5. Limites de la méthode

- Les poids sont subjectifs, même s'ils sont fixés d'avance.
- Un test d'une heure ne garantit pas la qualité de **tous** les documents : il vise à éviter les mauvaises surprises majeures.
- Les critères de légalité (E3) ne remplacent pas un avis juridique.
- La méthode ne juge pas la valeur *politique* d'une commune, uniquement son exploitabilité technique.

## 6. Modèles à utiliser

### Fiche de test par commune

```
Commune :                         Date du test :
Site officiel :
Page de publication des documents :

Éliminatoires
- E1 Documents en ligne : OUI / NON  (remarques)
- E2 Texte exploitable  : OUI / NON  (remarques)
- E3 Réutilisation      : OUI / NON  (conditions lues : lien)
- E4 Profondeur ≥ 2 ans : OUI / NON  (période disponible)

Observations
- Nombre de documents (par année) :
- Formats rencontrés :
- 5 documents ouverts (références) :
- Documents mentionnant l'éducation / les écoles :
- 3 questions testées (question → réponse trouvée dans quel document) :
- Difficultés :

Notes (0 à 3)
Accessibilité __ · Qualité du texte __ · Pertinence thème __ · Volume __ · Vérifiabilité __ · Homogénéité __
Score pondéré : __ / 100
```

### Tableau de synthèse

| Commune | E1 | E2 | E3 | E4 | Accès. | Texte | Thème | Volume | Vérif. | Homog. | Score /100 | Décision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Hélécine (référence) | | | | | | | | | | | | |
| Liège (référence) | | | | | | | | | | | | |
| … | | | | | | | | | | | | |

## 7. Prochaines étapes concrètes

1. Valider cette méthode (étapes, critères, poids).
2. Constituer la longue liste de communes (étape 1).
3. Appliquer le filtre éliminatoire (étape 2).
4. Tester les communes restantes et noter (étapes 3 et 4).
5. Rédiger le journal de décision (étape 5).

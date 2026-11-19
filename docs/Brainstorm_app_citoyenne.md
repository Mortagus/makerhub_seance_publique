# Application citoyenne — brainstorm approfondi

> Retenue à partir de E5 + A1 (voir `Idees_projets_complementaires.md`). Toujours en **mode brainstorm** : ce document pose des options, des questions et des recommandations provisoires.

**Cadre de lecture** : la fiche de cadrage (`prive/fiche-cadrage-projet-personnel.docx`, document de Technobel non versionné) n'est **pas un cahier des charges**. C'est une boîte à outils pour réfléchir ; aucune case n'est obligatoire. Le vrai objectif est de **démontrer devant un jury les compétences du Masterbadge**. Chaque choix de ce document se juge donc à une question : *est-ce que ça permet de montrer une compétence de façon convaincante, dans les 6 jours ?*

## 1. Point de départ

> Un outil qui permet à un citoyen de poser une question sur ce que fait **sa commune** et d'obtenir une réponse **appuyée sur les documents officiels, avec citation précise du passage**.

**Décisions prises avec toi** :
- **Une seule institution communale** pour commencer (les autres niveaux sont conservés en section 3 pour plus tard).
- **Utilisateur principal : un citoyen lambda**, à définir (section 3 bis). Le journaliste reste une piste, mais sans interview possible dans les délais, on évite de bâtir le projet sur une hypothèse non vérifiée.
- **Serveur MCP : optionnel**, à évaluer selon le scope (section 5).
- **Pas de sponsor** : le projet est personnel, sans commanditaire réel.

Les éléments de la fiche que je trouve utiles *comme aide à la réflexion* (à utiliser ou non) : découper en versions livrables, lister les hypothèses à vérifier, énoncer un positionnement, définir des critères de succès mesurables.

## 2. La décision structurante : quel problème précis ?

« Informer les citoyens » est trop large pour 6 jours. Quatre angles possibles :

| # | Angle | Exemple de question | Intérêt | Difficulté |
|---|---|---|---|---|
| 1 | **Questions-réponses sourcées** sur un corpus | « Qu'a-t-on décidé sur la mobilité cette année ? » | Cœur RAG, très démontrable | Faible/moyenne |
| 2 | **Vérification d'une affirmation** | « Ce ministre dit avoir doublé le budget X : est-ce confirmé par les documents ? » | Valeur forte pour les journalistes, travaille l'évaluation | Moyenne/élevée |
| 3 | **Suivi d'un sujet dans le temps** | « Montre-moi l'évolution des débats sur le sujet Y » | Agrégation, chronologie | Élevée |
| 4 | **Comparaison entre niveaux de pouvoir** | « Que disent la commune et la région sur le sujet Z ? » | Rejoint ton idée d'origine « plusieurs niveaux de gouvernement » | Élevée (plusieurs sources) |

**Recommandation provisoire** : V0 = angle 1 sur **un seul corpus**. Les angles 2 à 4 sont des suites (V1/V2 ou hors périmètre). Ton idée d'origine parlait de « différents niveaux de gouvernement » : c'est l'angle 4, à garder comme perspective, pas comme MVP.

## 3. Choix du corpus (le plus gros levier de faisabilité)

Le corpus détermine la qualité des réponses, le temps de préparation et le risque.

**Direction retenue : une seule institution communale.** Ton intuition est probablement juste : **chaque niveau de pouvoir publie ses documents dans des formats propres** (structure des comptes rendus, présence ou non de texte exploitable, mode de publication). Je la traite comme une **hypothèse à vérifier** (H6), pas comme un fait.

Ce que le niveau communal implique, en l'état de mes suppositions : corpus plus petit et plus facile à borner, sujets concrets pour un citoyen, mais documents parfois peu soignés (scans, mises en page hétérogènes) et qualité très variable d'une commune à l'autre. Le choix de la commune est donc **une décision à prendre sur pièces** : ouvrir quelques documents de 2 ou 3 communes candidates avant de trancher.

### Liste complète des sources conservées (à explorer plus tard)

Candidats à **vérifier** (je n'ai pas contrôlé leur disponibilité ni leurs conditions d'utilisation) :

| Source possible | Atout | Risque |
|---|---|---|
| Parlement fédéral (comptes rendus, questions et réponses) | Volume important, contenu riche en positions et décisions | Volume énorme, formats variables |
| Parlement wallon ou de la Fédération Wallonie-Bruxelles | Proche des enjeux locaux (formation, emploi, énergie) | Même incertitude sur les formats |
| Conseil communal d'une commune (procès-verbaux, ordres du jour) | Petit corpus, concret pour un citoyen, facile à borner | Qualité variable (scans), peu de documents par commune |
| Moniteur belge (textes légaux) | Source officielle, structurée | Texte juridique difficile, réponses à haut risque |
| Données ouvertes (open data) | Souvent déjà structurées | Peu de texte narratif, donc moins adapté au RAG |

**Critères de choix proposés** : accessible sans scraping fragile · documents en texte (pas des scans) · volume gérable (quelques centaines de documents max) · sujet qui t'intéresse · conditions de réutilisation claires.

**Recommandation provisoire** : un corpus restreint dans le temps (par exemple une année) et par thème (par exemple mobilité ou énergie), pour que tu puisses **toi-même connaître les bonnes réponses** et constituer ton jeu de test.

### Processus de sélection de la commune

> La méthode complète (étapes, critères éliminatoires, grille pondérée, fiche de test) est formalisée dans `Methode_selection_commune.md`. Ce qui suit en est le résumé.

Ton constat est juste : **trop petit = pas assez de matière, trop grand = trop de matière et de services**. Hélécine et Liège sont deux extrêmes, la cible est une commune moyenne. Plutôt que de choisir au feeling, une courte procédure :

1. **Dresser 3 à 5 candidates** : Hélécine (référence), une ou deux communes moyennes proches, éventuellement Liège pour comparer.
2. **Faire un test d'une heure par commune** (H1, H2, H6) : où sont publiés les documents ? en quel format ? combien en trouve-t-on sur 2 à 3 ans ?
3. **Noter chaque commune** avec une grille simple, puis trancher.

| Critère | Seuil indicatif |
|---|---|
| Documents accessibles en ligne sans manipulation fragile | Oui |
| Texte exploitable (pas de scans) | Oui, pour la grande majorité |
| Volume | Assez pour répondre à de vraies questions, assez peu pour être gérable (ordre de grandeur : quelques dizaines à quelques centaines de documents) |
| Profondeur historique | Au moins 2 à 3 ans, si l'on veut l'historique (section 3 ter) |
| Conditions de réutilisation | Claires |
| Tu peux juger la qualité des réponses | Les réponses se **vérifient en lisant la source** ; connaître la commune est un bonus, pas un prérequis |

**Hélécine** a un atout : tu y habites, donc tu peux **vérifier toi-même les réponses**, ce qui est précieux pour le jeu de test. Elle peut donc servir de **commune de référence pour le test**, même si le volume est limité. Si le test montre trop peu de contenu, une commune moyenne prend le relais.

**Piste à vérifier** : en Wallonie, plusieurs communes semblent publier leurs documents via des plateformes mutualisées. Si plusieurs communes partagent le même format, cela réduirait le risque H6 et rendrait l'outil plus réutilisable. À confirmer lors des tests, je n'ai rien vérifié.

## 3 bis. Le « citoyen lambda » : à définir

**Profil retenu pour le MVP : le citoyen qui suit un sujet.** C'est le plus parlant pour montrer une valeur, et il justifie naturellement la question de l'historique (section 3 ter).

**Thème : pas de thème imposé (mise à jour).** L'application ingère **tous les ordres du jour et procès-verbaux** des communes du scope et les classe selon une **liste fixe de thèmes** (celle de Délibérations.be). Les « écoles communales » ne sont qu'un exemple de démonstration. Deux fonctions en découlent : **explorer** (« quels thèmes la commune X a-t-elle traités ? ») et **suivre** (« quelles sont les dernières décisions sur le sujet Y ? »). Voir `OnePager_projet.md`, `Typologie_documents.md`, `Glossaire_vocabulaire.md` et `Persona_citoyen.md`. Le cadrage « qui décide quoi » (`Cadrage_institutionnel.md`) devient secondaire.

Exemples de questions utiles quel que soit le thème retenu : une question dont la réponse est dans plusieurs documents, une question dont la réponse **n'est pas** dans les documents (refus attendu), une question sur l'évolution d'un sujet dans le temps. Une question comme « que fait-on pour les conditions de travail des enseignants ? » reste un **cas de refus explicite** précieux.

« Citoyen lambda » est une bonne base, mais trop vague pour guider des choix concrets. Trois profils à départager (ou un seul profil de référence) :

| Profil | Question typique | Ce que ça implique |
|---|---|---|
| **Habitant d'un quartier concerné par un projet** | « Que décide-t-on pour la rénovation de la rue X ? » | Besoin de précision locale, dates, décisions |
| **Citoyen qui veut comprendre une décision** | « Pourquoi le conseil a-t-il voté cette taxe ? » | Réponses explicatives, vulgarisation, ton accessible |
| **Citoyen qui suit un sujet** (mobilité, énergie…) | « Qu'a-t-on fait sur ce sujet cette année ? » | Synthèse sur plusieurs documents |

Un profil unique permet de calibrer le **ton des réponses** (simple, sans jargon administratif), la **longueur** et les **questions du jeu de test**. Un bon test : quelqu'un de ton entourage, non technique, peut-il poser sa question et comprendre la réponse ?

## 3 ter. La fonctionnalité « historique des décisions »

Tu veux pouvoir aider le citoyen à voir une « direction globale » à partir des décisions antérieures, tout en notant que tu n'y connais rien en analyse politique. **Bonne nouvelle : tu n'as pas à t'y connaître, et l'outil ne devrait pas faire d'analyse politique.** La fonctionnalité se découpe en trois niveaux, de plus en plus risqués :

| Niveau | Ce que fait l'outil | Faisabilité | Risque éthique |
|---|---|---|---|
| **1. Chronologie sourcée** | « Voici les décisions sur le sujet X, classées par date, chacune avec sa source » | Bonne (si les dates sont fiables) | Faible |
| **2. Évolution résumée** | « En 2022 le conseil a voté A, en 2023 B, en 2024 C » (résumés factuels de chaque étape, sourcés) | Moyenne | Moyen : un résumé peut déformer |
| **3. Direction / tendance** | « La commune va plutôt vers… » | Faisable techniquement, mais discutable | **Élevé** : c'est une interprétation, donc une opinion de l'outil |

**Recommandation provisoire** : viser les **niveaux 1 et 2**, et **ne pas faire le niveau 3**. Laisser le citoyen tirer sa propre conclusion de la chronologie est à la fois plus honnête et plus sûr, et c'est un choix que tu peux **défendre devant le jury** comme décision éthique (l'outil informe, il n'oriente pas).

**Pièges techniques à connaître** :
- **Dates** : il faut des métadonnées de date fiables (date de séance, pas date de publication).
- **Décisions modifiées ou abrogées** : une décision de 2022 peut avoir été révisée en 2024. Sans gestion de ce cas, la chronologie induit en erreur.
- **Même décision dans plusieurs documents** (ordre du jour, procès-verbal, délibération) : doublons à regrouper.
- **Sujet mal défini** : « mobilité » regroupe beaucoup de points ; la recherche par thème doit rester prudente.

À placer en **V1 ou V2**, après une V0 qui répond à des questions simples avec citation.

## 4. Cas d'application candidats

Les cas 3 et 4 (journaliste) sont gardés comme pistes futures ; pour le MVP, les cas 1, 2 et 5 suffisent.

| N° | Utilisateur | Déclencheur | Traitement | Résultat attendu | Priorité |
|---|---|---|---|---|---|
| 1 | Citoyen | Pose une question en langage naturel sur un sujet local | Recherche sémantique, sélection de passages, rédaction | Réponse courte + **citations cliquables** (document, date, page) | Haute (V0) |
| 2 | Citoyen / journaliste | Question dont la réponse **n'est pas** dans le corpus | Détection d'absence de source | **Refus explicite** : « Je ne trouve pas cette information dans les documents indexés » | Haute (V0) |
| 3 | Journaliste | Veut retrouver toutes les interventions sur un sujet | Recherche avec filtres (date, orateur, type de document) | Liste classée de passages sourcés | Moyenne (V1) |
| 4 | Journaliste | Veut vérifier une affirmation publique | Recherche de passages qui confirment ou contredisent | Verdict nuancé : confirmé / contredit / non vérifiable, avec sources | Moyenne (V1/V2) |
| 6 | Citoyen peu au courant de la vie locale | Veut savoir ce qui s'est passé récemment sur les écoles de sa commune | Recherche des décisions récentes sur le thème, regroupées par date | Courte chronologie de décisions, chacune avec sa source (voir `Cas_test_Helecine.md`) | Haute (V1, base de la chronologie) |
| 5 | Administrateur (toi) | Ajoute de nouveaux documents | Ingestion, découpage, indexation | Corpus à jour, rapport d'ingestion | Haute (V0, version simple) |

Le cas 2 est essentiel : c'est lui qui distingue un outil citoyen fiable d'un chatbot qui invente.

## 5. Idée de fonctionnement

```
Documents publics ──► Ingestion (extraction, nettoyage, découpage, métadonnées)
                                   │
                                   ▼
                         Base vectorielle (+ métadonnées)
                                   ▲
                                   │ outils
       Question ──► Agent / LLM ──► Serveur MCP
                                   │
                                   ▼
                  Réponse + citations (ou refus)
```

### Le serveur MCP est-il pertinent ? (à évaluer)

Un serveur MCP n'est utile que s'il apporte quelque chose au projet. Trois options :

| Option | Description | Pour | Contre |
|---|---|---|---|
| **A. Pas de MCP** | Le RAG est un pipeline classique dans l'application (FastAPI) | Le plus simple, rapide, robuste | Ne démontre pas la compétence MCP ni l'agent |
| **B. Outils simples sans MCP** | L'agent appelle des fonctions Python (function calling) | Démontre l'appel d'outils, peu de complexité | Pas de MCP |
| **C. Serveur MCP exposant la recherche** | `rechercher_passages` exposé par un serveur MCP ; l'application ou un assistant s'y connecte | Démontre MCP + agent + RAG, et rend le corpus réutilisable depuis d'autres clients | Plus de composants, risque de temps |

**Question d'évaluation** : le MCP apporte-t-il une valeur *réelle* ici ? Argument pour : le corpus communal devient une « ressource » interrogeable par n'importe quel client compatible. Argument contre : pour un citoyen lambda avec une interface web, l'utilisateur ne voit jamais le MCP.

**Recommandation provisoire** : démarrer par **l'option A ou B pour la V0**, et traiter le serveur MCP comme **une tâche retirable de la V1**. Si le temps le permet, on extrait la recherche dans un serveur MCP. Ainsi la V0 reste livrable quoi qu'il arrive, et tu gardes la possibilité de montrer MCP au jury.

**Outils candidats** (quelle que soit l'option) :
- `rechercher_passages(question, filtres)` : renvoie des passages avec leur source et leur score.
- `lire_document(id, page)` : permet de vérifier le contexte d'une citation.
- *(plus tard)* `lister_sources()` pour dire à l'utilisateur ce que le corpus couvre.

**Règle de conception à retenir** : l'agent n'a le droit de répondre que **à partir des passages renvoyés**, et chaque affirmation doit renvoyer à une source. Sans source suffisante, il refuse. C'est ce qui rend le projet défendable face au risque d'hallucination.

**Cas d'erreur à prévoir** : aucun passage pertinent · passages contradictoires · question hors sujet · document illisible à l'ingestion · tentative d'injection dans le texte d'un document (voir section 6).

## 6. Dimension sociétale, éthique et sécurité

C'est la force du sujet et aussi sa zone de risque. Un outil sur la politique doit être irréprochable sur la neutralité.

- **Neutralité** : l'outil rapporte, ne juge pas. Pas d'opinion, pas de recommandation de vote. À écrire dans les instructions système et à tester.
- **Hallucination** : une fausse citation attribuée à un élu est un risque réel. Taux de citations vérifiables = critère de succès central.
- **Biais** : un corpus incomplet donne une image biaisée (par exemple un seul parti plus représenté, ou une seule commune). À documenter.
- **Injection de prompt indirecte** : un document indexé peut contenir du texte qui ressemble à une instruction. Le contenu des documents doit être traité comme des **données**, jamais comme des ordres. Cela correspond directement au Top 10 OWASP LLM du référentiel.
- **Données personnelles** : les interventions d'élus sont publiques, mais certains documents (communaux notamment) peuvent contenir des noms de particuliers. À vérifier et à filtrer au besoin.
- **Transparence (AI Act / RGPD)** : l'utilisateur doit savoir qu'il parle à une IA et voir les sources.

## 7. Découpage en versions (première proposition)

| Version | Contenu | Critère de livraison |
|---|---|---|
| **V0 : minimale** | Un corpus, ingestion de bout en bout, une question → réponse sourcée ou refus, interface simple | 20 questions de test posées, citations vérifiables |
| **V1** | Filtres (date, thème), **chronologie sourcée d'un sujet** (niveau 1), FastAPI + Docker, suivi des coûts de tokens | Chronologie vérifiée sur 2 ou 3 sujets, déploiement reproductible, coût par requête mesuré |
| **V2** | Évolution résumée (niveau 2), serveur MCP *(si pertinent)*, second corpus | Résumés évalués sur un jeu de test |
| **Hors périmètre** | Alertes, comparaison multi-niveaux, comptes utilisateurs, collecte automatique continue | Mentionné comme perspective |
| **Versions futures** (à mentionner dans le projet) | **Niveau 3 : analyse de tendance** (« direction globale » des décisions), écartée du MVP pour raison éthique ; ne pourrait être envisagée qu'avec des garde-fous : méthode transparente, présentation comme éclairage et non comme verdict, validation par des spécialistes du domaine | Perspective documentée, non développée |

La section 13 de la fiche demande des tâches « retirables si retard » : candidates naturelles = interface soignée, FastAPI/Docker, V2.

## 8. Hypothèses à vérifier tôt (avant de s'engager)

| N° | Hypothèse | Si fausse | Comment vérifier |
|---|---|---|---|
| H1 | Le corpus choisi est téléchargeable légalement et proprement (pas de scraping fragile) | Changer de source | Test d'accès et lecture des conditions d'utilisation |
| H2 | Les documents sont en **texte** exploitable, pas des scans | Besoin d'OCR (hors budget temps) | Ouvrir 10 documents et copier-coller du texte |
| H3 | Un jeu de 20 à 30 questions avec réponses connues peut être constitué à la main | Impossible de mesurer la qualité | Essayer d'en écrire 5 |
| H4 | Le découpage simple en passages donne de bonnes citations | Besoin d'un découpage plus structuré | Petit test sur 5 documents |
| H5 | Le coût en tokens d'une requête reste faible | Réduire le nombre de passages envoyés | Calcul sur quelques requêtes |
| H6 | Chaque niveau de pouvoir publie des formats différents, et le niveau communal choisi est exploitable | Changer de commune ou de niveau | Comparer quelques documents de 2 ou 3 communes |
| H8 | Le portail **Délibérations.be** (décret de mai 2022) offre une source homogène et plus complète que les sites communaux, et son contenu est réutilisable | Retour aux sites communaux | **Premier test fait** (`Comparatif_sources_Helecine_Hannut.md`) : **non confirmée**. Hannut : site communal 19 séances contre 10 sur le portail ; Hélécine : sources complémentaires. Contenu des décisions du portail non vérifié (chargé dynamiquement ?), accès automatisé contraint (délai de 120 s, API fermée). À vérifier à la main dans un navigateur |
| H7 | **Des prompts d'agent rédigés en anglais** donnent des réponses plus fiables que des prompts en français, même quand les documents et les réponses sont en français | Garder les prompts en français (plus simple, plus cohérent) | Comparer les deux versions sur le même jeu de test (même modèle, mêmes questions) et mesurer taux de citations correctes, refus justifiés, qualité de la langue de sortie |

H1 à H3 sont les plus décisives. Un test de quelques heures sur ces trois points peut éviter de perdre deux jours.

## 9. Risques principaux

| Risque | Probabilité | Impact | Piste de réduction |
|---|---|---|---|
| Collecte et nettoyage trop longs | Élevée | Élevé | Corpus restreint, documents téléchargés à la main si besoin |
| Citations fausses ou approximatives | Moyenne | Très élevé | Vérification automatique que la citation existe dans le passage |
| Périmètre qui grossit (multi-niveaux) | Élevée | Élevé | Une source, un thème, une période |
| Réponse perçue comme partisane | Faible/moyenne | Élevé | Instructions de neutralité, tests dédiés |
| Documents contenant du texte piégé | Faible | Moyen | Traiter les documents comme des données, test d'injection |

## 10. Positionnement (à vérifier)

- **Existant probable** : moteurs de recherche internes aux sites des parlements et des communes (mots-clés, sans réponse rédigée), assistants généralistes (réponses fluides mais sans corpus officiel ni citation précise).
- **Différence visée** : corpus **restreint et officiel**, réponse **citée au passage**, **refus explicite** quand l'information manque.
- **Nature du projet** : preuve de concept / prototype. Perspectives : autres sources, autres communes, usage par des journalistes.

*À confirmer par une recherche rapide de l'existant, comme pour A5 + E6.*

## 11. Correspondance avec le Masterbadge (aperçu)

| Compétence du référentiel | Où elle apparaît |
|---|---|
| Préparer des documents pour l'indexation | Ingestion (extraction, nettoyage, découpage) |
| Mettre en œuvre une base vectorielle | Indexation du corpus |
| Chaîne RAG avec citation des sources | Cœur de V0 |
| Développer un serveur MCP simple | Outils de recherche exposés *(si retenu, tâche retirable)* |
| Mettre en œuvre un agent avec un ou deux outils | Agent qui appelle `rechercher_passages` *(option B ou C)* |
| Constituer un golden dataset | 20 à 30 questions avec réponses connues |
| Repérer une hallucination | Vérification des citations |
| Prompt injection, secrets, données personnelles | Section 6 |
| FastAPI, Docker, suivi des appels et coûts | V1 |
| Biais et risques, AI Act / RGPD | Documentation éthique |
| Claude Code sur un projet réel, instructions de projet | Tout le développement (CLAUDE.md, relecture) |

## 12. État des décisions et questions restantes

| Sujet | État |
|---|---|
| Idée | Choisie : application citoyenne sourcée |
| Niveau d'institution | Une commune pour commencer, liste des autres niveaux conservée (section 3) |
| Commune | Ni trop petite ni trop grande : sélection par test (section 3). Hélécine = commune de référence possible pour le jeu de test |
| Utilisateur | **Citoyen qui suit un sujet** (section 3 bis) |
| Historique des décisions | Niveaux 1 et 2 visés (V1/V2), niveau 3 « tendance » écarté pour raison éthique (section 3 ter) |
| Serveur MCP | Optionnel, à évaluer ; proposition : retirable en V1 (section 5) |
| Sponsor | Aucun |
| Journaliste | Piste future, pas d'interview prévue |

### Où mettre l'effort pour le jury ?

Ton réflexe de développeur est l'architecture, mais ton instinct sur le sujet est l'éthique. Les deux se concilient :
- **Éthique et fiabilité sont liées** : une réponse neutre et sourcée, c'est une réponse qui cite, qui refuse quand elle ne sait pas et qui résiste aux injections. Tout cela se **teste** (jeu de test, tests de neutralité, tests d'injection), donc se **démontre** au jury avec des chiffres.
- **L'architecture reste propre mais minimale** : le référentiel valorise l'application correcte des compétences, pas la complexité. Une architecture simple et bien justifiée convainc plus qu'un système riche et fragile.

**Proposition provisoire** : cœur du projet = **fiabilité + éthique** ; architecture = **propre et simple** ; éléments retirables = serveur MCP, finitions Docker/FastAPI, niveau 2 de l'historique.

### Décisions complémentaires

| Sujet | Décision |
|---|---|
| Thème de départ | **Les écoles communales** (recadré) ; cadrage dans `Cadrage_institutionnel.md` ; alternatives si données trop minces |
| Niveau 3 « tendance » | Écarté du MVP, **mentionné dans les versions futures** (section 7) |
| Sélection de la commune | Méthode formalisée dans `Methode_selection_commune.md` |
| Langue | Documents de présentation en **français** ; prompts des agents en **anglais** (hypothèse H7 à documenter et à tester) |

**À propos de H7** : c'est une bonne idée de la traiter en hypothèse plutôt qu'en règle. Points à surveiller :
- Les **documents seront en français**. Un prompt en anglais avec des sources et une réponse en français, c'est un mélange de langues. Il faudra préciser la **langue de la réponse** dans le prompt système.
- Le **modèle d'embeddings** doit bien gérer le français. Une requête en français contre des passages en français ne dépend pas du prompt, mais cela vaut la peine de le vérifier.
- Le test doit **isoler une seule variable** (la langue du prompt) : même modèle, mêmes questions, mêmes passages. Les résultats pourront alimenter la partie « prompt engineering » du Masterbadge.

**Questions restantes** :
1. **Valides-tu la méthode de sélection** (critères éliminatoires, grille pondérée, poids) ? Les poids sont mon choix, à ajuster avant de noter.
2. **Veux-tu que je constitue la longue liste de communes** (étape 1) ? Je la signalerais comme non vérifiée, à contrôler sur les sites officiels.
3. **Le test de sélection fait-il partie des 6 jours officiels**, ou se fait-il avant ? Cela change le temps disponible pour la V0.

# Cadrage de la V0 (6 jours de développement)

> Ce document **conserve le cadrage** retiré du one-pager (`OnePager_projet.md`), qui présente le projet dans sa **vision complète**. Le périmètre ci-dessous sert à tenir les 6 jours et sera présenté au jury. Mis à jour le 23 octobre 2026.

> ⚠️ **Document préliminaire** (décision du 26 oct. 2026) : ses priorités ne sont pas reprises, le périmètre se décide dans `Analyse_fonctionnelle.md`. Depuis le 11 nov. 2026, la **source de la V0 est Délibérations.be uniquement** : les mentions des PDF des sites communaux, des ordres du jour et des procès-verbaux ci-dessous sont périmées. Le document sera réécrit à l'étape 7 (versions).

## 1. Vision et V0

| | Vision (one-pager) | V0 (6 jours) |
|---|---|---|
| **Objectif** | Un chatbot qui rend accessibles les décisions politiques du pays | Prouver le principe sur un premier échelon |
| **Institutions** | Tous les niveaux : communes, provinces, Régions, Communautés, fédéral | **Une ou deux communes wallonnes**, choisies par méthode documentée (`Methode_selection_commune.md`) |
| **Documents** | Tous les documents officiels publiés | **Ordres du jour et procès-verbaux** du conseil communal (`Typologie_documents.md`) |
| **Thèmes** | Liste fixe, extensible | **Liste fixe de Délibérations.be** (30 matières) ; « écoles communales » = exemple de démonstration |

## 2. Fonctionnalités : priorités pour la V0

| Fonctionnalité | Priorité V0 | Remarque |
|---|---|---|
| Question libre avec réponse citée et refus explicite | **Indispensable** | Cœur du projet (RAG + citations) |
| **Explorer** : thèmes traités par une commune | **Indispensable** | Requête sur métadonnées après étiquetage par LLM |
| **Suivre** : dernières décisions sur un sujet | **Indispensable** | Filtre par thème et tri par date, puis résumé cité |
| **Comprendre** : glossaire | Souhaitable | Glossaire maîtrisé, une trentaine de termes (`Glossaire_vocabulaire.md`) |
| **Vérifier** : accès au passage officiel | **Indispensable** | Fait partie de la citation |
| **Connaître la couverture** : état par commune | Souhaitable | Registre simple, statut *disponible*, *en préparation*, *non couverte* |
| **S'orienter** : quel niveau décide | Si le temps le permet | Table de correspondance question → niveau (`Cadrage_institutionnel.md`) |

## 3. Hors périmètre V0

- **Tous les autres niveaux de pouvoir** (provinces, Régions, Communautés, fédéral) et les autres communes que celles du scope.
- **L'analyse de « tendance » politique** : autre logique de traitement (analyser plutôt que donner accès à l'information). À mentionner comme version future, avec garde-fous.
- **Les usages journalistiques spécialisés** : le public est le citoyen sans présupposé.
- **Les autres types de documents** : règlements, PST, budgets et comptes, arrêtés, etc. (paliers 2 à 4 de `Typologie_documents.md`).
- **Les alertes et les comptes utilisateurs.**
- **Le néerlandais** : documents en français uniquement.

## 4. Trajectoire (au-delà de la V0)

1. Davantage de communes, grâce au **registre des institutions couvertes**, identifiées par leur code officiel (Statbel pour les communes).
2. Autres types de documents (règlements, budgets).
3. Autres niveaux de pouvoir, un par un (formats à étudier : hypothèse H6).
4. Niveau 3 « tendance » (analyse), uniquement avec garde-fous méthodologiques.

## 5. Versions pendant les 6 jours

| Version | Contenu | Critère de livraison |
|---|---|---|
| **V0** | Ingestion des documents d'une commune, question libre → réponse citée ou refus, interface simple | 20 questions de test posées, citations vérifiables |
| **V1** | Explorer les thèmes, suivre les dernières décisions, glossaire, FastAPI + Docker, suivi des tokens | Fonctions vérifiées sur 2 ou 3 sujets, déploiement reproductible |
| **V2** (si le temps le permet) | Orientation entre niveaux, deuxième commune, serveur MCP | Évalué sur le jeu de test |

**Éléments retirables si retard** : serveur MCP, finitions Docker, orientation entre niveaux, deuxième commune.

## 6. Décisions qui encadrent le développement

| Sujet | Décision |
|---|---|
| Base vectorielle | ChromaDB |
| Interface | HTML, CSS et JavaScript servis par FastAPI |
| Langues | Documents de présentation en français ; prompts des agents en anglais (hypothèse H7 à tester) |
| Vocabulaire | Glossaire maîtrisé (option A) proposée |
| Persona | Citoyen sans présupposé de niveau ; à valider (`Persona_citoyen.md`) |
| Source de données | ~~PDF des sites communaux ; Délibérations.be en complément~~ → **Délibérations.be uniquement** (11 nov. 2026) |

## 6 bis. Calendrier et décisions du 24 octobre 2026

**Calendrier (décembre 2026)** : jours officiels jeudi 10, vendredi 11, lundi 14, mardi 15, mercredi 16, jeudi 17. Jours supplémentaires, charge plus légère : samedi 12 et dimanche 13. **Vendredi 18 : présentation au jury.**

**Décisions**
- **Commune de départ : Hannut** (changement du 24 oct. 2026, remplace Hélécine ; raisons et vérifications restantes : `Suivi_selection_source.md` §6). L'échantillon s'élargit ensuite avec le même processus d'extraction et d'analyse. Toutes les communes wallonnes sont hors de portée : la limite retenue doit être **chiffrée et expliquée** dans la présentation finale.
- **Grille de référence** : `Grille_competences_Masterbadge.md`. Toute fonctionnalité doit servir au moins un objectif de la grille ; sinon, discussion avant de la développer.
- **Serveur MCP** : n'est plus « retirable », car objectif obligatoire de niveau 3. Version minimale : un seul outil (recherche citée). Le reste de la V2 reste retirable.
- **Outillage de preuve (minimal, à construire dès la V0)** : (1) journal de relecture du code généré, lisible par un humain ; (2) journal de l'usage des tokens et de leur coût. À garder le plus simple possible : ce sont des preuves pour le jury, pas des fonctionnalités produit.
- **Jeu de test** : sa conception fera l'objet d'un chapitre du travail final (méthode + justification), pas seulement d'un fichier.

## 7. Documents liés

`OnePager_projet.md` · `Suivi_selection_source.md` · `Methode_selection_commune.md` · `Typologie_documents.md` · `Glossaire_vocabulaire.md` · `Persona_citoyen.md` · `Cadrage_institutionnel.md` · `Brainstorm_app_citoyenne.md`

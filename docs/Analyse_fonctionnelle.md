# Analyse fonctionnelle : document de référence

> **Document de référence consolidé** de l'analyse fonctionnelle, construit par tours de questions (`/grill-with-docs`). Chaque point est marqué **Validé** (décidé par Benj, date à l'appui), **Proposé** (recommandation non encore tranchée) ou **Ouvert**. Aucune conception technique avant la fin de l'analyse. Créé le 26 octobre 2026.

## 1. Méthode et ordre de travail

| Point | Statut |
|---|---|
| `Cadrage_V0.md` est **préliminaire** : ses priorités ne sont pas reprises. La **liste des fonctionnalités est déjà établie** (§3). Ce qui est à (re)faire : définir chaque fonctionnalité (scénarios d'usage, contraintes, types de réponses), puis fixer leurs **priorités**, donc les **versions (V0, V1…), plus tard**, une fois la vue d'ensemble acquise. | **Validé** (Benj, 26 oct. 2026) |
| Le persona reste **« Proposé »** pendant l'analyse, mais on **l'approfondit maintenant** plutôt que d'attendre les entretiens. | **Validé** (26 oct. 2026) |
| Niveau de langue des réponses : langage courant, phrases courtes, sans condescendance ni simplification excessive. Mots administratifs conservés et expliqués (glossaire). | **Validé** (26 oct. 2026) |
| **Ordre de travail** : (1) personas ; (2) fonctionnalités, avec scénario, contraintes et type de réponse pour chacune ; (3) règles métier transverses (refus, neutralité, données personnelles) ; (4) entités et vocabulaire ; (5) cas d'échec ; (6) critères de succès ; (7) versions. | **Validé** (26 oct. 2026) |

## 2. Personas

| Point | Statut |
|---|---|
| L'application peut avoir **plusieurs personas**. Le public général reste « un adulte qui veut se renseigner sur ce que publie une institution ». | **Validé** (26 oct. 2026) |
| **Premier persona (principal, scénario du jury) : un parent d'élève de Hannut.** | **Validé** (26 oct. 2026) |
| **Persona secondaire** : un habitant concerné par un sujet hors école, à préciser plus tard | **Validé** (26 oct. 2026) |
| Le parent d'élève **n'a pas le vocabulaire** pour formuler une question précise d'entrée de jeu | **Validé** (26 oct. 2026) |
| Sans question précise, **la première étape est d'explorer les sujets disponibles** (Explorer = point d'entrée probable) | **Proposé** (Benj : « probablement ») |
| L'application **informe et permet de vérifier**, sans pousser à agir ; rester factuel, sur documents officiels, sans orienter (point très important). Pousser à agir : piste à voir si le temps le permet, **hors périmètre pour le 18/12**. | **Validé** (26 oct. 2026) |
| **Entretiens de validation** : frère et sœur de Benj (parents d'enfants scolarisés en Belgique) pour le persona principal ; des amis pour d'autres personas, hors sujet « école » | **Validé** (26 oct. 2026) |
| Contenu détaillé du persona principal : brouillon dans `Persona_citoyen.md` §9 | **Proposé** (à relire par Benj) |
| Persona de base `Persona_citoyen.md` | **Proposé**, devient **Validé** après les entretiens (`Guide_entretien_persona.md`) |

## 3. Fonctionnalités

| Point | Statut |
|---|---|
| **Liste des fonctionnalités** (source : `CLAUDE.md`) : question libre, Explorer, Suivre, Vérifier, Comprendre, Connaître la couverture, S'orienter | **Validé** (liste établie ; confirmée le 26 oct. 2026) |
| **Priorités** des fonctionnalités (donc versions) | **Ouvert** (étape 7) |
| Pour chaque fonctionnalité : scénarios d'usage, contraintes, types de réponses | **Ouvert** (étape 2, en cours) |
| **Explorer** : porte d'entrée sur les sujets disponibles. Exige au minimum un **lieu** (commune, région ou autre institution), sinon on ne sait pas quoi explorer. | **Validé** (26 oct. 2026) |
| Explorer : aider l'utilisateur à comprendre les sujets disponibles (un « résumé »), à sa demande ou quand les thèmes ne sont pas assez explicites. **Jamais inventé** : s'il existe, repris d'un texte officiel (Délibérations.be évoqué). | **Proposé** (nature du « résumé » à préciser) |
| Explorer un thème **à tous les niveaux institutionnels** | **Piste future** (« dans un certain futur ») |
| **Suivre** : permet d'obtenir des informations concrètes fondées sur les règlements et les décisions des conseils ou d'autres institutions | **Proposé** (périmètre à préciser : décisions seulement, ou aussi règlements) |
| **Inventaire des institutions et organismes** qui délibèrent et publient des décisions | **Proposé** (idée de Benj ; granularité et moment à décider) |
| Place de « S'orienter » (indiquer le niveau de pouvoir compétent lors d'un refus) : le scénario du jury la suppose, mais elle n'est pas arbitrée. À revoir **quand la vue d'ensemble des fonctionnalités existera**. | **Ouvert** (reporté, 26 oct. 2026) |
| Place d'« Explorer » dans le scénario du jury (absent du scénario validé) : probablement la première étape pour un persona sans question précise | **Proposé** (scénario à revoir une fois les fonctionnalités définies) |

## 3 bis. Conséquence sur le corpus

| Point | Statut |
|---|---|
| Une décision qui **modifie une règle** ne se comprend qu'avec **la règle déjà établie** : il faudra ingérer aussi les documents qui posent les règles (règlements, règlements d'ordre intérieur, règlements-taxes : palier 2 de `Typologie_documents.md`), pas seulement les ordres du jour et procès-verbaux (palier 1). | **Validé** (constat de Benj, 26 oct. 2026) |
| Quels documents de règles, pour quel périmètre, et à quel coût (formats nouveaux, chargement, citation) | **Ouvert** |
| **Jamais de reconstitution** d'une règle absente des documents ingérés : l'application dit que la règle d'origine n'est pas dans les documents couverts. | **Validé** (26 oct. 2026) |
| **Lien vers la règle** : quand une réponse cite un article d'un règlement (par exemple un ROI) et que ce document est ingéré, la réponse offre un lien vers lui, pour permettre au citoyen d'aller plus loin. | **Validé** (principe, 26 oct. 2026) |
| Faisabilité : ingérer les règles comme documents consultables ou liables ; granularité du lien (article, page) | **Ouvert** (à analyser) |
| **Constat sur hannut.be (vérification du 26 oct. 2026, rapport d'un sous-agent, pages non relues par Benj)** : ✅ le **ROI des écoles** est dans le *Livret Accueil 2025-2026* (PDF de 58 pages, texte sélectionnable, mis en ligne en mars 2026) sur la page Enseignement ; ✅ trois autres PDF scolaires existent (projets éducatif et pédagogique, projet immersion, programme CLE), texte non vérifié ; ✅ la page « Documents en ligne » renvoie les **règlements, taxes et redevances vers deliberations.be/hannut/publications** (non consultée) ; ✅ aucun règlement d'accueil extrascolaire, de cantine ou de transport scolaire trouvé sur hannut.be (⚠️ le gestionnaire serait l'asbl l'Eveil, son règlement est peut-être chez elle) ; ✅ seule mention de droits visible : « © 2018 - Ville de Hannut - Tous droits réservés » (réutilisation toujours non établie, point A2). | Constat |

## 3 ter. Types de réponses

Catalogue de travail, **Validé** le 26 oct. 2026, à compléter au fil des fonctionnalités. Règle commune : toute affirmation factuelle renvoie à un passage officiel, sauf les types 5 et 6, qui citent le glossaire ou le registre de couverture.

| N° | Type | Quand |
|---|---|---|
| 1 | Réponse courte citée | La question trouve sa réponse dans les documents |
| 2 | Chronologie citée | Décisions sur une question, classées par date de séance |
| 3 | Refus explicite, avec motif | Hors des documents, hors période, commune non couverte, hors compétence de la commune |
| 4 | Aide à reformuler | Question trop floue : propose des thèmes présents dans les documents, sans répondre à la place de l'utilisateur |
| 5 | Explication d'un terme | Terme administratif ou juridique, tiré du glossaire |
| 6 | État de la couverture | Quelles institutions et quelles périodes sont disponibles |

## 4. Scénario du jury

Scénario validé par Benj le 26 oct. 2026 (repris de `CLAUDE.md`) : un parent d'élève de Hannut demande « Qu'a décidé le conseil récemment sur les écoles communales ? », obtient une chronologie citée, ouvre une citation pour voir le passage officiel, puis pose une question hors périmètre (compétence de la Région) et reçoit un refus utile qui indique le niveau compétent. **Susceptible d'évoluer** selon l'arbitrage du §3.

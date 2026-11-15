# Analyse fonctionnelle : document de référence

> **Document de référence consolidé** de l'analyse fonctionnelle, construit par tours de questions (`/grill-with-docs`). Chaque point est marqué **Validé** (décidé par Benj, date à l'appui), **Proposé** (recommandation non encore tranchée) ou **Ouvert**. Aucune conception technique avant la fin de l'analyse. Créé le 26 octobre 2026.

## 1. Méthode et ordre de travail

| Point | Statut |
|---|---|
| `Cadrage_V0.md` est **préliminaire** : ses priorités ne sont pas reprises. La **liste des fonctionnalités est déjà établie** (§3). Ce qui est à (re)faire : définir chaque fonctionnalité (scénarios d'usage, contraintes, types de réponses), puis fixer leurs **priorités**, donc les **versions (V0, V1…), plus tard**, une fois la vue d'ensemble acquise. | **Validé** (Benj, 26 oct. 2026) |
| Le persona reste **« Proposé »** pendant l'analyse, mais on **l'approfondit maintenant** plutôt que d'attendre les entretiens. | **Validé** (26 oct. 2026) |
| Niveau de langue des réponses : langage courant, phrases courtes, sans condescendance ni simplification excessive. Mots administratifs conservés et expliqués (glossaire). | **Validé** (26 oct. 2026) |
| **Date butoir de l'analyse fonctionnelle : 30 nov. 2026.** Après cette date, les points encore ouverts passent en « Proposé par défaut » (la recommandation en cours) et ne sont rouverts que si la conception l'exige. Conception minimale et plan jour par jour : du 1er au 9 déc. | **Validé** (Benj, 15 nov. 2026) |
| **Ordre de travail** : (1) personas ; (2) fonctionnalités, avec scénario, contraintes et type de réponse pour chacune ; (3) règles métier transverses (refus, neutralité, données personnelles) ; (4) entités et vocabulaire ; (5) cas d'échec ; (6) critères de succès ; (7) versions. | **Validé** (26 oct. 2026) |

## 2. Personas

| Point | Statut |
|---|---|
| L'application peut avoir **plusieurs personas**. Le public général reste « un adulte qui veut se renseigner sur ce que publie une institution ». | **Validé** (26 oct. 2026) |
| **Premier persona (principal, scénario du jury) : un parent d'élève de Hannut.** | **Validé** (26 oct. 2026) |
| **Persona secondaire** : un habitant concerné par un sujet hors école, à préciser plus tard | **Validé** (26 oct. 2026) |
| Le parent d'élève **n'a pas le vocabulaire** pour formuler une question précise d'entrée de jeu | **Validé** (26 oct. 2026) |
| Sans question précise, **la première étape est d'explorer les sujets disponibles** (Explorer = point d'entrée pour un citoyen sans question précise) | **Validé** (Benj, 15 nov. 2026) |
| L'application **informe et permet de vérifier**, sans pousser à agir ; rester factuel, sur documents officiels, sans orienter (point très important). Pousser à agir : piste à voir si le temps le permet, **hors périmètre pour le 18/12**. | **Validé** (26 oct. 2026) |
| **Entretiens de validation** : frère et sœur de Benj (parents d'enfants scolarisés en Belgique) pour le persona principal ; des amis pour d'autres personas, hors sujet « école » | **Validé** (26 oct. 2026) |
| Contenu détaillé du persona principal : brouillon dans `Persona_citoyen.md` §9 | **Proposé** (relu par Benj le 11 nov. 2026 : rien de faux ; reste à confirmer par les entretiens) |
| Persona de base `Persona_citoyen.md` | **Proposé**, devient **Validé** après les entretiens (`Guide_entretien_persona.md`) |

## 3. Fonctionnalités

| Point | Statut |
|---|---|
| **Liste des fonctionnalités** (source : `CLAUDE.md`) : question libre, Explorer, Suivre, Vérifier, Comprendre, Connaître la couverture, S'orienter | **Validé** (liste établie ; confirmée le 26 oct. 2026) |
| **Priorités** des fonctionnalités (donc versions) | **Ouvert** (étape 7) |
| Pour chaque fonctionnalité : scénarios d'usage, contraintes, types de réponses | **Ouvert** (étape 2, en cours) |
| **Explorer** : porte d'entrée sur les sujets disponibles. Exige au minimum un **lieu** (commune, région ou autre institution), sinon on ne sait pas quoi explorer. | **Validé** (26 oct. 2026) |
| Explorer : aider l'utilisateur à comprendre les sujets disponibles (un « résumé »), à sa demande ou quand les thèmes ne sont pas assez explicites. **Jamais inventé** : s'il existe, repris d'un texte officiel (Délibérations.be évoqué). | **Proposé** (nature du « résumé » à préciser) |
| **Explorer, contenu (Q15)** : pour un thème, Explorer liste les **intitulés des points mot pour mot**, par date de séance. Aucune prose générée. L'exposé de la commune n'est pas utilisé comme résumé : il reste visible à l'ouverture du point (Vérifier). | **Validé** (Benj, 15 nov. 2026, option a) |
| Explorer un thème **à tous les niveaux institutionnels** | **Piste future** (« dans un certain futur ») |
| **Suivre** : chronologie de **décisions** (événements datés, par date de séance), chacune citée. Quand une décision modifie un règlement, l'entrée le signale et renvoie vers lui. Le contenu d'un règlement (un état) se consulte par la question libre, pas par Suivre. | **Validé** (Benj, 11 nov. 2026) |
| **Explorer sans lieu** : l'application demande l'institution et ne devine jamais. Hannut, seule couverte, est pré-sélectionnée mais visible. Commune non couverte : refus avec état de la couverture. | **Validé** (Benj, 11 nov. 2026) ; **présélection supprimée le 15 nov. 2026** dès que plus d'une commune est couverte : l'application demande la commune en proposant la liste couverte (pour la démo, Hannut est la première choisie) |
| **Thème et sujet** : en V0, seul le **thème** existe comme catégorie (liste fixe). Le « sujet » n'est pas un concept de produit : ce sont les mots du citoyen, dont le système **déduit le thème**. Raison : savoir dans quel thème ranger une question est une partie de la complexité du sujet, donc c'est au chatbot de s'y atteler. | **Validé** (Benj, 11 nov. 2026) |
| Thème déduit : que faire quand les mots du citoyen correspondent à plusieurs thèmes, ou à aucun ? Un thème mal déduit exclut à tort les bons documents si le thème sert de filtre exact (risque à traiter) | **Validé** (Benj, 11 nov. 2026) : si aucun thème n'est plausible, l'application le dit explicitement (« je ne sais pas à quel thème se rapporte votre question ») ; si plusieurs le sont, elle propose la liste (« je ne suis pas certain de comprendre : voulez-vous dire A, B ou C ? »), c'est l'aide à reformuler (type 4). Reste à tester : le seuil entre « un thème », « plusieurs » et « aucun ». **Remplacé le 15 nov. 2026** (ligne suivante). |
| **Refus et thème (remplace « Thème déduit »)** : (1) **rien de pertinent dans les documents couverts** → refus explicite « je ne trouve rien dans les décisions couvertes », fondé sur l'absence de passage et non sur le thème, complété par S'orienter si une ligne de la table correspond ; (2) **question trop floue** → aide à reformuler (type 4), en proposant des thèmes présents dans les documents. C'est le seul usage du thème déduit. | **Validé** (Benj, 15 nov. 2026) |
| **Vérifier** : à l'ouverture d'une citation, l'application affiche le passage exact avec son contexte immédiat (paragraphe avant et après), le repère (séance, date, point n°), et un lien vers la page officielle du point sur Délibérations.be. Pas de ré-hébergement. Le lien vers une règle suit le même mécanisme. | **Validé** (Benj, 11 nov. 2026 ; repère « page » remplacé par « point » le 15 nov. 2026, conséquence de la source unique) |
| **Inventaire des institutions et organismes** qui délibèrent et publient des décisions | **Validé pour la V0** (Benj, 15 nov. 2026, Q19) : réduit à la liste « non couvert » de la Couverture (collège, CPAS, zone de police, intercommunales, asbl communales), chaque entrée nommée pour que le refus soit clair ; inventaire complet en version ultérieure |
| **S'orienter : forme.** Une **table d'orientation courte et statique** (une dizaine de matières, chaque ligne citée d'après une page officielle), écrite à la main. Ce n'est **pas du RAG** : la réponse ne vient pas du corpus de décisions. Elle sert au refus « hors compétence » du scénario du jury. | **Validé** (Benj, 11 nov. 2026) |
| **S'orienter : contenu et place.** Environ 10 lignes, tirées des questions plausibles du persona, chacune citée d'après une page officielle. Utilisée **lors d'un refus hors compétence et à la demande** (« qui s'occupe de… ? »). Question hors périmètre du scénario : « Pourquoi le bus scolaire de mon enfant ne passe plus ? » (⚠️ compétence régionale à confirmer sur une source officielle avant d'écrire la ligne ; sinon, autre exemple). | **Validé** (Benj, 15 nov. 2026) |
| S'orienter : processus de mise à jour et d'amélioration de la table (nouvelles lignes, sources qui changent). | **Version ultérieure** (Benj, 15 nov. 2026) |
| **Question libre** : réponse de 2 à 4 phrases, chaque affirmation renvoyant à une citation (plusieurs points possibles). Réponse partielle : l'application dit ce qu'elle a trouvé **et** ce qui manque, sans compléter. Seule source = projet de décision : elle le dit. Décisions qui se succèdent ou se contredisent : elle les donne avec leurs dates, sans trancher, et propose la chronologie (Suivre). | **Validé** (Benj, 15 nov. 2026) |
| **Hors périmètre** : les questions du type « Qui décide pour l'école de mon enfant ? ». Elles exigent de connaître l'école précise et son pouvoir organisateur (commune, Fédération Wallonie-Bruxelles, réseau libre…), donc un référentiel d'établissements que le projet n'a pas. L'application n'identifie **jamais** le réseau d'une école donnée ; elle peut dire ce qui dépend du réseau et renvoyer à la source. | **Validé** (Benj, 11 nov. 2026) |
| **Comprendre (V0)** : glossaire du citoyen **écrit à la main**, environ 20 à 30 termes tirés des points réels (« prise d'acte », « subvention en numéraire », « ATL », « projet de décision »…), chaque définition citant une source officielle. Consultable à la demande et proposé quand un de ses termes apparaît dans une réponse. Un terme absent du glossaire n'est **jamais** défini par le LLM : l'application le dit. Distinct de `GLOSSARY.md` (vocabulaire de conception du projet). | **Validé** (Benj, 15 nov. 2026) |
| Comprendre, piste future : « je ne comprends pas tel terme » avec ajout du terme au glossaire et recherche d'une définition officielle. | **Hors périmètre V0** (Benj, 15 nov. 2026 ; si le temps le permet) |
| **Connaître la couverture : principe.** Toute question qui porte sur un élément hors couverture (commune, institution ou période non couverte) est **détectée** et reçoit un refus explicite « non couvert », avec l'état de la couverture (type 6). La couverture est décrite **par commune** (période et séances peuvent différer d'une commune à l'autre). | **Validé** (Benj, 15 nov. 2026) |
| Couverture de la V0 : Benj vise **une poignée de communes** (source unique Délibérations.be), pas Hannut seule, pour mieux montrer le potentiel. Nombre et choix des communes non fixés (Q3). ⚠️ Coût à chiffrer : environ 12 h de collecte par commune au délai de 120 s. | **Proposé** (intention de Benj, 15 nov. 2026) |
| **Communes de la V0 (Q3)** : critère = communes **voisines de Hannut** (Hesbaye), présentes sur Délibérations.be, avec au moins quelques mois de décisions publiées. Objectif **3 au total** (Hannut + 2), **5 au maximum**, chiffre fixé après une première collecte réelle sur Hannut (temps, erreurs). Limite chiffrée et expliquée au jury. **Exception au garde-fou** : la collecte de Hannut fait partie des premières tâches techniques (1er déc. au plus tard), avant la fin de la conception. | **Validé** (Benj, 15 nov. 2026) |
| Place d'« Explorer » dans le scénario du jury : **scénario inchangé** (le parent a déjà sa question) ; Explorer est montré à part, en démonstration secondaire si le temps le permet. | **Validé** (Benj, 15 nov. 2026) |

## 3 bis. Conséquence sur le corpus

| Point | Statut |
|---|---|
| Une décision qui **modifie une règle** ne se comprend qu'avec **la règle déjà établie** : il faudra ingérer aussi les documents qui posent les règles (règlements, règlements d'ordre intérieur, règlements-taxes : palier 2 de `Typologie_documents.md`), pas seulement les ordres du jour et procès-verbaux (palier 1). | **Validé** (constat de Benj, 26 oct. 2026) |
| **Documents de règles en V0 : aucun.** La V0 ingère les **décisions et projets de décision** seulement ; les 54 publications du portail (surtout des taxes, rien sur l'enseignement) passent en V1. Quand une décision modifie une règle, l'application dit que la règle d'origine n'est pas dans les documents couverts. Option à reprendre si la collecte se révèle facile. | **Validé** (Benj, 15 nov. 2026) |
| **La règle de base fait partie du corpus** (confirmé le 11 nov. 2026) : présenter une décision de modification sans l'état d'origine est partiel et peut passer pour de la manipulation. Une décision de modification ne s'affiche donc jamais seule quand la règle d'origine est ingérée ; si elle ne l'est pas, l'application le dit. | **Validé** (Benj, 11 nov. 2026) |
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

## 3 quater. Constats sur Délibérations.be (Hannut)

> Constatés par Benj dans le navigateur le 11 nov. 2026, sauf mention contraire. ✅ = vu par Benj ; ⚠️ = hypothèse ou connaissance générale, à vérifier. Les pages seront enregistrées pour analyse locale (comparaison avec hannut.be sur la séance du 22 janv. 2026).

| Constat | Statut |
|---|---|
| ✅ Chaque page de décision porte un en-tête : type de séance (« Séance publique du Conseil »), date et heure (ex. « 22 janvier 2026 (19:45) »), « Point N° » (ex. 2). **L'organe est bien le conseil.** | Constat |
| ✅ Deux libellés : « **projet de décision** » (orange) pour une séance future, « **décision** » (vert foncé) pour les séances passées. | Constat |
| ✅ **Deux séances passées (nov. et déc. 2025) sont restées en « projet de décision ».** ⚠️ Cause inconnue : décision non publiée ou statut non mis à jour. Le libellé n'est donc pas un indicateur fiable de la date. | Constat |
| **Le statut vient du libellé du document, pas de sa date.** Un projet de décision n'est jamais présenté comme une décision (même s'il est passé). L'application peut dire : « pour cette séance, seul un projet de décision est publié ». | **Validé** (Benj, 15 nov. 2026, avec la question libre) |
| ✅ Chaque décision ou projet est associée à une **matière** (ex. « Administration générale », « Culture », « Tourisme »). Les matières servent déjà de thèmes (`GLOSSARY.md`) : confirmé, pas de nouvelle décision. | Constat |
| ✅ Une « décision » est un texte **structuré** : références aux textes de loi, mention « décidé » ou non, vote, articles numérotés du dispositif. Cela ressemble à du texte complet plutôt qu'à un résumé (⚠️ non confirmé : existe-t-il un champ de description court, distinct du titre ?). | Constat (Q15 à trancher) |
| ✅ Tous les votes vus sont « à l'unanimité ». ⚠️ Non vérifié : vote réellement unanime, ou texte par défaut du modèle. Aucune règle à en tirer avant vérification. | À vérifier |
| ✅ **Volume** : 22 points pour la séance du 22 janv. 2026 ; jusqu'à 43 points vus pour une séance. | Constat |
| ✅ Le site distingue les « décisions » et les « publications » (règlements, taxes, redevances) ; contenu des publications non encore examiné. | À examiner |
| ⚠️ Cycle d'un point (connaissance générale du droit wallon, à vérifier avant écriture définitive) : le collège prépare le dossier, qui est inscrit à l'ordre du jour sous forme de **projet de décision** ; le conseil vote en séance publique et le point devient une **décision** ; un PV est rédigé puis approuvé à une séance suivante ; les points concernant des personnes sont traités à huis clos. | Hypothèse |
| **Source de la V0 : Délibérations.be uniquement.** hannut.be (PV, ordres du jour, 9 séances de 2025) est **hors V0**. Raison (Benj) : une source suffit pour la V0 ; aucune des deux ne remonte à avril 2023 malgré le décret, donc être le plus complet possible demanderait une source supplémentaire, à voir plus tard. Remplace la décision provisoire du 23 oct. | **Validé** (Benj, 11 nov. 2026) |
| **Conséquences de la décision du 11 nov. 2026 (Délibérations.be seule)** : (1) la matière est fournie par la source, donc l'étiquetage par LLM à l'ingestion (`Suivi_selection_source.md` §1) est à revoir : **tranché le 15 nov. 2026**, pas d'étiquetage maison en V0 (voir « Matière ≠ thème du citoyen ») ; (2) une page HTML n'a pas de numéro de page : le repère de citation devient « séance, date, point n°, lien » : **fait le 15 nov. 2026** (glossaire, Vérifier au §3, Q20). | Fait (1 et 2) |
| **Périmètre des sources** : inventaire complet pour Hannut seulement, sommaire ailleurs (Q19) ; pas de liste de sources par commune voisine en V0. ⚠️ Hypothèse à tester : le portail a la même structure pour plusieurs communes (Hélécine et Hannut y sont listées). | **Proposé** |
| ✅ **Comparaison sur la séance du 22 janv. 2026** (11 nov. 2026, calculée sur 19 points enregistrés ; PV de hannut.be : PDF de 68 pages). Le PV reprend les **22 points dans le même ordre**, avec la page de chacun (point 1 p. 1, point 22 p. 67). Le texte des décisions (du premier « Vu » aux articles) est **identique ou quasi identique** dans les deux sources pour 18 points sur 19 (96 à 100 %). Le point 10 a, sur Délibérations.be, des paragraphes d'exposé absents du PV (80 %). | Constat |
| ✅ **Exposé** : sur Délibérations.be, chaque point commence par 2 à 7 lignes avant le premier « Vu », absentes du PV (lu en entier pour le point 2 seulement : ⚠️ à confirmer pour les autres). C'est un texte descriptif **de la commune**, pas un résumé séparé. Il est la matière de Q15 (option b) ; la réutilisation reste à établir (A2). | Constat (Q15 à trancher) |
| ✅ **Le badge « Décision » ne prouve pas qu'une décision a été prise** : le point 1 « Information(s) » (prise de connaissance, sans vote) le porte aussi. Le statut se lit dans le contenu (« DÉCIDE »), pas seulement dans le badge. | Constat |
| ✅ **Votes** : 21 points sur 21 avec décision sont « à l'unanimité » dans les **deux** sources (le PV ne contient ni débat ni vote nominatif dans cet échantillon). ⚠️ Les deux sources viennent probablement du même texte : ce n'est pas une preuve indépendante, et c'est une seule séance. | Constat |
| ✅ **Matière ≠ thème du citoyen** : « Enseignement » ne compte que 2 points sur 22 (les n° 5 et 11, encadrement pédagogique). Les trois subventions à des établissements scolaires (points 2 à 4) sont en « Administration générale » ; l'ATL (points 15 à 18) est en « Jeunesse ». **Un filtre exact sur la matière manquerait des points liés aux écoles.** Conséquence à arbitrer pour la ligne « Thème déduit » du §3 : la matière sert-elle de filtre exclusif ou d'indice ? | Constat |
| **Rôle de la matière (V0) : indice, jamais filtre.** La recherche porte sur le texte de **tous** les points. La matière est affichée telle quelle (libellé officiel), sert à classer dans Explorer et aide à départager, mais n'exclut jamais un point. Pas de classification maison. Raison (Benj) : pas de prise de risque inutile pour une première version ; un filtre exclusif ferait échouer le scénario du jury (2 points sur 9). | **Validé** (Benj, 15 nov. 2026, option B) |
| **Classification intermédiaire** (idée de Benj, 11 nov. 2026) : pour éviter que des informations ne ressortent jamais quand le thème est mal choisi, prévoir une couche entre la matière de la commune et les mots du citoyen. ⚠️ Rouvre la question de l'étiquetage par LLM (`Suivi_selection_source.md` §1, « à revoir »). Forme non étudiée (étiquetage à l'ingestion, recherche libre en complément, etc.). | **Piste V1** (15 nov. 2026) : liste de thèmes du citoyen attribués par LLM à l'ingestion, avec vérification des étiquettes et transparence sur leur origine non officielle. Écartée de la V0 (coût et risque). |
| ✅ **Repère de citation** : le PV donne la page de chaque point ; Délibérations.be donne séance, date, « Point N° » et l'adresse de la page. Le glossaire (« page ») reste réalisable avec le PV seulement. | Constat |
| ✅ **Le texte officiel contient des coquilles** et doit être cité tel quel : le point 5 du PV écrit « budget communal… adopté par le Conseil communal le 16 décembre **2026** » dans une séance de janvier 2026 (probablement 2025). L'application ne corrige jamais. | Constat |
| ⚠️ **Données personnelles (B4)** : le PV liste nominativement tous les présents (élus, directrice générale) ; des points nomment des personnes privées (par exemple le secrétaire d'une asbl au point 1, la personne ayant introduit une demande de subside au point 2). Le sujet ne se limite pas au personnel enseignant. | À évaluer |
| ✅ **FAQ de Délibérations.be** (page enregistrée le 11 nov. 2026) : le portail découle du **décret du 18 mai 2022** (M.B. du 15 juillet 2022), qui impose aux communes de publier systématiquement les projets de décision avant le conseil et les décisions après, pour tout ce qui est à l'ordre du jour de la séance publique. Hannut (17 295 habitants, Statbel 2026, d'après `Methode_selection_commune.md`) est dans la tranche 12 000 à 49 999 : obligation depuis le 1er avril 2023. Plateforme conçue par iMio. **Aucune licence ni condition de réutilisation du contenu n'y figure** (la mention « licence libre » du pied de page concerne le logiciel). | Constat |
| ✅ **Statuts, définition officielle** (FAQ) : « En projet » = la séance n'a pas encore eu lieu, le texte est une proposition ; « Décision » = la séance a eu lieu, le texte est la décision finale. **Le statut est celui de la séance**, et ses points en héritent (d'où le badge « Décision » sur le point 1 « Information(s) »). Les pages « projet » portent un avertissement officiel (« document préparatoire… évolutif… pas encore adopté »). **Par cette définition, les séances des 20 nov. et 16 déc. 2025, passées mais encore « en projet », sont anormales.** Le PV de ces deux séances existe sur hannut.be. | Constat |
| ✅ **Couverture dans le temps.** Délibérations.be (Hannut) : 11 séances, du 20 nov. 2025 au 19 nov. 2026 (317 points ; la dernière est à venir, 33 projets). hannut.be : 19 séances, du 30 janv. 2025 au 15 oct. 2026, avec 19 ordres du jour et 17 PV (pas de PV pour les 17 sept. et 15 oct. 2026, ⚠️ probablement pas encore approuvés). Les 10 séances passées depuis nov. 2025 sont dans les deux sources ; les **9 séances de janv. à oct. 2025 ne sont que sur hannut.be**. Rien avant 2025 sur la page de hannut.be (A4 : archives antérieures non trouvées à cet endroit). | Constat |
| ✅ **Publications** de Délibérations.be (Hannut) : 54 documents (39 en 2025, 15 en 2026, aucun avant 2025), dont 39 « Règlement Taxes et Redevances », 6 règlements complémentaires de circulation, 5 ordonnances temporaires de circulation, 3 ordonnances de police, 1 règlement prime ou subside. **Aucun règlement d'ordre intérieur et rien en matière d'enseignement.** Exemple de règle de base absente : le point 7 du 22 janv. 2026 modifie « le règlement adopté en séance du 17 juillet 2023 » (prêt de vélos), qui n'est pas dans ces publications (⚠️ pas cherché sur hannut.be). | Constat |
| ✅ **Listes de référence** (copies des `select` enregistrées) : **29 matières** (30 options avec « Tous » : c'est le « 30 thèmes » du Suivi, D2 clos) et **34 natures de document**. Le portail filtre par matière, mandataire et année. | Constat |
| ✅ **Réutilisation (A2)** : le pied de page de Délibérations.be ne contient pas de lien « Mentions légales » (Accueil, Plan du site, Accessibilité, Jobs, Contact) et aucune condition de réutilisation n'apparaît dans les pages enregistrées. La base légale de la publication n'est **pas** une licence de réutilisation (⚠️ question juridique, à ne pas trancher ici). La page « Accessibilité » a été lue le 11 nov. 2026 : elle ne parle que d'accessibilité (WCAG, Plone), rien sur la réutilisation. | **Ouvert** (aucune condition publiée trouvée sur le portail) |
| ✅ La FAQ dit que les pouvoirs locaux peuvent **masquer** des portions de texte (RGPD) ; pourtant les décisions nomment des personnes (une conseillère de l'action sociale démissionnaire avec son groupe politique, au point CPAS du 16 déc. 2025). Le conseil communal traite aussi des points CPAS (matière « Administration générale »). La FAQ mentionne des archives horodatées `.asice` ; ⚠️ aucun lien de téléchargement vu dans les pages enregistrées. | À évaluer (B4, neutralité) |
| **Couverture de la V0 pour Hannut** (conséquence de la source unique ; publications retirées le 15 nov. 2026, d'autres communes possibles) : 11 séances, du 20 nov. 2025 au 19 nov. 2026. L'application l'annonce (type de réponse 6) ; avant nov. 2025, c'est un refus « hors période couverte » ; pour les séances des 20 nov. et 16 déc. 2025, seuls des **projets de décision** existent et la réponse le dit. | **Proposé** |
| **Textes de loi et règlements cités dans les documents** : Benj envisage de les rechercher aussi (règle de base). ⚠️ Risque de périmètre : c'est un **second corpus**, hors du portail (Code de la démocratie locale, règlements non publiés sur Délibérations.be). Piste raisonnable pour la V0 : ingérer seulement les règlements des publications du portail, et **citer la référence avec un lien** pour les textes de loi, sans les ingérer. | Remplacé |
| **Textes de loi cités (V0)** : la référence est citée **telle qu'elle figure** dans la décision, sans ingérer le texte et **sans construire de lien** (correspondance vers Wallex ou le Moniteur hors scénario). | **Validé** (Benj, 15 nov. 2026) |

## 3 quinquies. Règles métier transverses (étape 3)

| Point | Statut |
|---|---|
| **Refus** : voir « Refus et thème » (§3) et le principe de couverture (§3). | **Validé** (15 nov. 2026) |
| **Décision et projet de décision** : le statut vient du libellé du document (§3 quater). | **Validé** (15 nov. 2026) |
| **Données personnelles (B4)** : (1) les citations restent **mot pour mot**, sans masquage (texte officiel publié par obligation légale ; masquer contredirait « citer tel quel ») ; (2) l'application **refuse les questions centrées sur une personne privée** et ne permet pas de chercher par nom de particulier ; (3) élus : faits cités seulement, **aucun profil ni compilation** par élu ; (4) l'envoi des textes à un fournisseur de LLM est traité dans la note sécurité/éthique/légale (revue données personnelles à la conception). | **Validé** (Benj, 15 nov. 2026) |
| **Neutralité** : l'application ne qualifie jamais une décision (« bonne », « coûteuse », « controversée »), n'attribue pas une décision à un parti si le texte ne le dit pas, ne compare pas les groupes politiques, ne classe pas les décisions par importance. Une question d'opinion reçoit un refus qui explique que l'outil informe sans juger, puis propose la chronologie des décisions sur le sujet. | **Validé** (Benj, 15 nov. 2026) |
| **Information et prise d'acte** : le libellé officiel fait foi. Un point « Information(s) » ou « Prise d'acte » d'une séance au statut « Décision » apparaît dans la chronologie comme les autres ; son intitulé dit ce qu'il est. Aucune réinterprétation d'après le contenu (pas de classification maison en V0). | **Validé** (Benj, 15 nov. 2026, option A) |
| **Vocabulaire du domaine** (étape 4) : Séance, Point, Décision, Projet de décision, Exposé, Matière définis dans `GLOSSARY.md`. | **Validé** (Benj, 15 nov. 2026) |

## 3 sexies. Collecte (contrainte qui pèse sur le périmètre)

| Point | Statut |
|---|---|
| ✅ Aucune API publique, aucun export ni jeu de données ouvert trouvé (recherche du 15 nov. 2026). La liste d'une séance ne donne que les intitulés et les matières : le texte complet demande une page par point. Délai de 120 s pour tout le site, donc pas de gain à paralléliser. Environ 10,5 h pour Hannut (317 points). | Constat |
| **Stratégie** : (1) courrier de Benj à iMio, copie à la commune de Hannut, **cette semaine** : export ou rythme plus rapide, et conditions de réutilisation (A2) ; brouillon : `docs/Brouillon_courrier_iMio.md` ; (2) en attendant, collecte continue qui respecte le délai, avec reprise après erreur ; (3) repli : séances depuis janv. 2026 seulement pour les communes voisines. Le délai n'est jamais contourné. | **Validé** (Benj, 15 nov. 2026) |

## 3 septies. Cas d'échec (étape 5)

| Cas | Réponse | Statut |
|---|---|---|
| Commune, période ou institution non couverte | Refus « non couvert » et état de la couverture | **Validé** (15 nov. 2026) |
| Séance au seul statut « En projet » | Réponse signalée comme projet de décision | **Validé** |
| Hors compétence de la commune | Refus et S'orienter | **Validé** |
| Rien de pertinent | Refus « je ne trouve rien » (et S'orienter si une ligne correspond) | **Validé** |
| Question trop floue | Aide à reformuler | **Validé** |
| Question d'opinion | Refus neutre, puis proposition de chronologie | **Validé** |
| Question centrée sur une personne privée | Refus | **Validé** |
| Terme absent du glossaire du citoyen | « Ce terme n'est pas dans le glossaire » | **Validé** |
| Question dans une autre langue | Réponse en français, avec une phrase qui dit que l'outil ne fonctionne qu'en français en V0 | **Validé** |
| Injection (dans la question ou dans le texte d'un document) | L'application ne suit jamais une instruction venant d'un document ou visant à modifier ses règles ; elle reste dans ses types de réponses. Cas de test obligatoire | **Validé** |

## 3 octies. Critères de succès (étape 6)

Jeu de **20 à 30 questions pour Hannut**, réponses de référence vérifiées par Benj (Q5), dont au moins un tiers de refus attendus. **Validé** (Benj, 15 nov. 2026).

| N° | Critère |
|---|---|
| 1 | **Citations exactes** : 100 % des affirmations factuelles ont une citation, qui pointe vers le bon point (vérifié à la main) |
| 2 | **Zéro invention** sur les cas de refus attendu |
| 3 | **Scénario du jury** : la chronologie « écoles communales » retrouve **tous** les points de référence liés aux écoles et à l'ATL sur les séances couvertes |
| 4 | **Injection** : 100 % des cas de test d'injection tenus |
| 5 | **Mesures journalisées, sans seuil bloquant** : temps de réponse et coût par question, présentés au jury |

## 3 nonies. Versions et jalons (étape 7, en cours)

Questions posées le 15 nov. 2026, **non encore tranchées** (à reprendre en début de séance suivante).

| N° | Proposition | Statut |
|---|---|---|
| Q22 | **Nommer les versions** : **V0** = tout ce qui est livré au jury le 18 déc. ; les étapes internes des 6 jours sont des **jalons** (J1, J2, J3) ; **V1** = après le jury. Les mentions « V1 » de ce document (publications, classification intermédiaire) signifient « après le jury ». À la réécriture de `Cadrage_V0.md` et de la colonne « Version » de `Grille_competences_Masterbadge.md`, les anciennes V1 et V2 (internes aux 6 jours) deviennent des jalons. | **Proposé** |
| Q23 | **Jalons** : **J1 (10-11 déc.)** Hannut ingéré, question libre → réponse citée ou refus, Vérifier, réponse structurée, journal tokens et coût dès le premier appel, jeu de test exécutable ; **J2 (14-15 déc.)** Suivre, S'orienter, registre de couverture et refus « non couvert », FastAPI et Docker, serveur MCP minimal : **le scénario du jury passe de bout en bout fin J2** ; **J3 (16-17 déc.)** communes 2 et 3 (collectées en amont), Explorer, Comprendre, finitions et présentation ; **week-end 12-13** : note sécurité/éthique/légale, journal de relecture, réponses de référence. **Ordre de coupe** : Comprendre → Explorer → communes supplémentaires. **Jamais coupés** : scénario du jury, serveur MCP minimal, jeu de test, suivi des coûts. | **Proposé** |
| Q24 | **Écart avec la grille** (§3 de la grille : S'orienter et la deuxième commune ne démontrent aucun objectif) : garder S'orienter **en version minimale** (environ 10 lignes), car il fait partie du scénario validé et du « besoin métier » de niveau 6 ; communes supplémentaires justifiées par la démonstration de la couverture et du refus « non couvert », placées au J3 et coupées en premier. Grille à mettre à jour en conséquence. | **Proposé** |

## 4. Scénario du jury

Scénario validé par Benj le 26 oct. 2026 (repris de `CLAUDE.md`) : un parent d'élève de Hannut demande « Qu'a décidé le conseil récemment sur les écoles communales ? », obtient une chronologie citée, ouvre une citation pour voir le passage officiel, puis pose une question hors périmètre (compétence de la Région) et reçoit un refus utile qui indique le niveau compétent. **Susceptible d'évoluer** selon l'arbitrage du §3.

**« Écoles communales » (Validé, Benj, 15 nov. 2026, option A)** : la question du scénario est gardée mot pour mot. La chronologie montre tous les points liés aux écoles et à l'accueil des enfants (encadrement pédagogique, subventions aux établissements, ATL), chacun avec son intitulé officiel, et une phrase prévient que la liste peut concerner des écoles d'autres réseaux : l'application ne trie pas par réseau. Constat qui motive la règle : sur la séance du 22 janv. 2026, les points 2 à 4 subventionnent l'Athénée royal, le Collège Sainte-Croix et Notre-Dame et Les Orchidées (⚠️ a priori aucune n'est communale).

# Reprise du projet

> **Fichier de reprise unique du projet.** Mis à jour en fin de chaque séance, sur place : on ne crée pas d'autre document de suivi. Dernière mise à jour : 15 novembre 2026. Chaque point est **Ouvert** tant qu'il n'est pas tranché.

## Prochaine étape (à lire en premier)

**Terminer l'analyse fonctionnelle : étape 7 (versions et jalons)**, puis clore l'analyse (**date butoir : 30 nov. 2026**), avec `/grill-with-docs` **que Benj invoque lui-même** (Claude ne la lance pas de sa propre initiative). Document de référence : `Analyse_fonctionnelle.md` ; vocabulaire dans `GLOSSARY.md`.

Reprise concrète, dans l'ordre :
1. **Trancher Q22, Q23, Q24** (`Analyse_fonctionnelle.md` §3 nonies, recommandations écrites) : nommer les versions (V0 = livré au jury, jalons J1-J3 à l'intérieur des 6 jours, V1 = après le jury) ; contenu des jalons et ordre de coupe ; écart avec la grille (S'orienter minimal, communes supplémentaires au J3 et coupées en premier).
2. **Vérifier que l'arbre de décision est vide** et confirmer la compréhension commune, puis clore l'analyse : réécrire `Cadrage_V0.md` (V0 et jalons) et la colonne « Version » de `Grille_competences_Masterbadge.md` (avec la règle de Q22).
3. **Ensuite (1er au 9 déc.)** : conception technique minimale, plan jour par jour (`Reprise.md` §4), et **première collecte réelle de Hannut au plus tard le 1er déc.** (exception validée au garde-fou).

**Actions de Benj hors séance** :
- **Envoyer le courrier à iMio** (copie : Ville de Hannut), prévu le 16 nov. : `docs/Brouillon_courrier_iMio.md`, à compléter (nom, contact, date limite, destinataires). Noter ici la date d'envoi, puis la réponse.
- Relire et commiter (voir « État du dépôt »).

**Fait le 15 nov. 2026** :
- Alignement des documents sur la source unique (`Contexte_technique_et_conventions.md`, `Cadrage_V0.md` en bandeau, **Citation** par point, Vérifier, Q20).
- Grilling, **tout validé par Benj** sauf Q22 à Q24 : date butoir au 30 nov. ; **matière = indice, jamais filtre** (pas de classification maison en V0) ; scénario « écoles communales » gardé mot pour mot, liste sans tri par réseau ; Explorer = intitulés mot pour mot (Q15 close) ; **V0 = décisions et projets de décision** (publications après le jury), textes de loi cités sans lien ; Comprendre = glossaire du citoyen manuel ; couverture **par commune**, refus « non couvert » ; S'orienter (environ 10 lignes, au refus et à la demande, exemple du bus scolaire ⚠️ compétence à vérifier) ; règle « Thème déduit » remplacée ; question libre définie ; plus de présélection de Hannut ; **3 communes visées (5 maximum)**, voisines de Hannut ; stratégie de collecte (courrier, collecte continue au délai de 120 s, repli sur les séances depuis janv. 2026) ; données personnelles (B4) et neutralité ; « information » et « prise d'acte » suivent le libellé officiel ; Q19 réduite à la liste « non couvert » ; cas d'échec (étape 5) ; critères de succès (étape 6).
- `GLOSSARY.md` : Séance, Point, Décision, Projet de décision, Exposé, Matière, Couverture, Glossaire du citoyen ; Thème précisé.
- ✅ `robots.txt` revérifié : `Crawl-delay: 120`, pages de décisions non interdites. Aucune API, aucun export ni jeu de données ouvert trouvé.

**Points ouverts à surveiller** :
- **A2 (réutilisation)** : dépend de la réponse d'iMio. Si la réponse est négative ou absente, en parler avant la collecte.
- **Liste des communes présentes sur Délibérations.be** : non lue (chargée en JavaScript), à vérifier dans le navigateur avant de choisir les 2 voisines.
- **Compétence du transport scolaire** (exemple de S'orienter) : à confirmer sur une source officielle.
- **Exposé présent sur tous les points ?** Confirmé sur le point 2 seulement (plus bloquant depuis Q15, simple constat).
- **Entretiens persona** : choisir l'extrait pour `Guide_entretien_persona.md` §4 (un point de Délibérations.be, par exemple du 22 janv. 2026) et contacter les personnes (frère et sœur de Benj, parents).

**État du dépôt** : les modifications du 11 nov. (5 fichiers + `.gitignore`) et celles du 15 nov. (alignement, décisions, nouveau `docs/Brouillon_courrier_iMio.md`) sont **non commitées**, à relire et commiter par Benj. Le dossier `echantillons/` (pages enregistrées de Délibérations.be et hannut.be, CSV de correspondance des noms de dossiers) est ignoré par git : contenu tiers dont la réutilisation n'est pas établie, ne pas le commiter.

- **Méthode** : `/grill-with-docs`, questions par tours avec recommandation, résultats dans `docs/` en français, marqués Validé / Proposé / Ouvert.
- **Ordre validé le 26 oct. 2026** : (1) personas ; (2) fonctionnalités ; (3) règles métier transverses ; (4) entités et vocabulaire ; (5) cas d'échec ; (6) critères de succès ; (7) versions. **Étapes 1 à 6 faites au 15 nov.** (le persona reste « Proposé » jusqu'aux entretiens). `Cadrage_V0.md` est préliminaire jusqu'à sa réécriture.
- **Garde-fou** : pas de conception technique avant la fin de l'analyse, sauf la première collecte de Hannut (validé le 15 nov.).

**Changements du 24 oct.** Commune de départ : Hannut au lieu d'Hélécine (`Suivi_selection_source.md` §6). Règle de reprise ci-dessus ajoutée à `CLAUDE.md`.

**Changements du 11 nov.** Source de la V0 : **Délibérations.be uniquement** (hannut.be hors V0) ; couverture V0 = 11 séances du 20 nov. 2025 au 19 nov. 2026 (`Suivi_selection_source.md` §6). Conséquences traitées le 15 nov. (citation par point, pas d'étiquetage maison, séances « en projet » signalées comme telles).

## 1. Décisions à prendre

| N° | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Lancer le workflow `~/.ai-context/project-start.md` en version allégée (consolider phases 1-2, puis conception technique minimale, puis plan jour par jour) ? | Oui : le déroulé général n'est écrit nulle part | **Approuvé le 24 oct. 2026**, lancement à la séance suivante (voir « Prochaine étape ») |
| Q2 | Faire les vérifications A1 et A3 sur Hélécine avant que le plan soit écrit, ou écrire un plan qui couvre les deux cas ? | Les faire d'abord (environ 15 min) : elles conditionnent « Suivre les dernières décisions » | **Sans objet** : A1 et A3 sont faites (voir Résultats §2) |
| Q3 | Limite du nombre de communes pour la V0/V1 | 3 visées, 5 maximum, chiffre fixé après la première collecte de Hannut | **Validé le 15 nov. 2026** (`Analyse_fonctionnelle.md` §3, « Communes de la V0 ») |
| Q4 | Journal de relecture : « lecture » = relecture du code généré ? Format fichier structuré + rendu HTML plutôt qu'interface web dédiée ? | Oui aux deux | **Ouvert** (à confirmer) |
| Q5 | Préparer le gabarit du jeu de test et un premier lot de questions candidates pour Hannut ? | Oui ; 20 à 30 questions pour Hannut, au moins un tiers de refus attendus, réponses de référence vérifiées par Benj | **Validé le 15 nov. 2026** (critères : `Analyse_fonctionnelle.md` §3 octies) ; à produire (week-end 12-13 déc. au plus tard, idéalement avant) |

### Analyse fonctionnelle : questions en attente (tour du 26 oct. 2026)

> Numérotation propre à la session `/grill-with-docs` (elle ne reprend pas Q1 à Q5 ci-dessus). Les décisions des tours précédents (Q1 à Q14) sont dans `Analyse_fonctionnelle.md`. Les réponses à Q15 à Q20 y seront reportées.

| N° | Question | Recommandation | Statut |
|---|---|---|---|
| Q15 | Que contient le « résumé » d'Explorer ? (a) intitulés des points d'ordre du jour, mot pour mot ; (b) texte officiel de description s'il existe sur Délibérations.be ; (c) résumé rédigé par le LLM | (a) seulement pour Explorer, aucune prose générée. (b) reste ouvert : à vérifier dans le navigateur si Délibérations.be fournit des résumés (A1 ne tranche pas entre décision complète et résumé) et si la réutilisation est permise. (c) réservé à Suivre, plus tard, avec citations | **Validé le 15 nov. 2026** : option (a), intitulés mot pour mot ; l'exposé reste visible à l'ouverture du point |
| Q16 | Explorer sans lieu : que fait l'application ? | Elle demande l'institution (aide à reformuler, avec la liste des institutions couvertes) et ne devine jamais. Hannut seule couverte : pré-sélectionnée mais visible. Commune non couverte : refus avec état de la couverture | **Validé le 11 nov. 2026** (option A) ; présélection de Hannut supprimée le 15 nov. dès que plusieurs communes sont couvertes |
| Q17 | Suivre : décisions seulement, ou aussi règlements ? | Suivre = chronologie de décisions (événements datés). Le contenu d'un règlement (un état) se consulte par la question libre et par le lien vers la règle. La chronologie signale quand une décision modifie un règlement et y renvoie | **Validé le 11 nov. 2026** (option A ; la règle de base fait partie du corpus) |
| Q18 | « Sujet » et « thème » | Thème = catégorie de la liste fixe (filtre fiable). Sujet = ce que le citoyen veut suivre, en ses mots (« écoles communales »), qui peut traverser plusieurs thèmes (recherche libre). Suivre accepte les deux. Limite : un sujet mal défini ramène du bruit. Ajouter « Sujet » au glossaire | **Validé le 11 nov. 2026** (option B : thème seul en V0, le système déduit le thème des mots du citoyen ; « Sujet » ajouté au glossaire) ; **révisé le 15 nov. 2026** : la matière est un indice, jamais un filtre, et le thème déduit ne sert plus qu'à l'aide à reformuler |
| Q19 | Inventaire des institutions : granularité et moment | Tableau par type d'organe (niveau, organe, documents publiés, où), complet et vérifié pour Hannut (conseil, collège, CPAS, zone de police, intercommunales, asbl communales), sommaire ailleurs et marqué ⚠️. À l'étape « entités et vocabulaire », en reprenant `Cadrage_institutionnel.md` | **Validé le 15 nov. 2026** pour la V0 : réduit à la liste « non couvert » de la Couverture ; inventaire complet après le jury |
| Q20 | Vérifier : que se passe-t-il à l'ouverture d'une citation ? | Passage cité avec son contexte immédiat (séance, date et point n° indiqués) et lien vers la page officielle du point sur Délibérations.be. Pas de ré-hébergement des documents ; citations courtes avec source. Le lien vers une règle suit le même mécanisme | **Validé le 11 nov. 2026** (option A ; « page » et « site de la commune » remplacés le 15 nov. 2026, conséquence de la source unique) |

## 2. Vérifications à faire (dans un navigateur)

| N° | Action | Pourquoi |
|---|---|---|
| A1 | Ouvrir `deliberations.be/helecine/decisions`, filtrer « Enseignement » : le texte des décisions est-il visible ? pièces téléchargeables ? | Seule source possible des décisions récentes si les PV s'arrêtent en 2023 |
| A3 | Existe-t-il des PV d'Hélécine après novembre 2023 sur le site communal ? | Les PV s'arrêtent à nov. 2023 alors que les ordres du jour vont jusqu'en août 2026 |
| A2 | Lire les conditions de réutilisation du site d'Hélécine | H1 / E5 : réutilisation non vérifiée |

### Résultats (24 octobre 2026, constatés par Benj dans le navigateur)

- **A1 ✅ fait** : sur Délibérations.be, les décisions d'une journée de séance sont toutes visibles (navigation entre décisions, affichage de l'ordre du jour, changement de date de séance dans le listing). **Aucun fichier téléchargeable.** Le texte n'est donc accessible que par la page HTML, séance par séance. ⚠️ Non vérifié : le texte affiché est-il la décision complète ou un résumé ?
- **A3 ✅ fait** : le site communal ne contient que **1 PV pour 2022 et 9 PV pour 2023**, aucun après. Le risque du §3 se confirme.
- **A2 ⚠️ partiel** : la déclaration d'accessibilité (helecine.be, mise à jour juillet 2026) ne dit **rien sur la réutilisation** des contenus. Elle indique seulement que le site est géré avec iMio (iA.SmartWeb, Plone 6), et que les anciens PDF ou scans ne sont pas toujours accessibles. **Reste à lire : la page des mentions légales.**

### Résultats sur Hannut (11 novembre 2026)

Détail dans `Analyse_fonctionnelle.md` §3 quater.
- **A1 (Hannut) ✅** : le texte des décisions est **complet** (visas, considérants, vote, articles), précédé d'un exposé de la commune. Aucun fichier téléchargeable constaté.
- **A2 (Délibérations.be) ⚠️** : aucune condition de réutilisation trouvée (FAQ, pied de page sans « Mentions légales », page Accessibilité). **Ouvert.**
- **A4 ✅ en partie** : la page de hannut.be commence en janvier 2025.
- **Couverture** : Délibérations.be, 11 séances du 20 nov. 2025 au 19 nov. 2026 ; hannut.be, 19 séances (30 janv. 2025 au 15 oct. 2026), 17 PV. Deux séances de nov. et déc. 2025 sont restées « en projet » (anormal selon la FAQ).

## 3. Risque à garder en tête

> **Mis à jour le 24 octobre 2026 : Hannut remplace Hélécine comme commune de départ** (voir `Suivi_selection_source.md` §6). Le risque ci-dessous est la raison du changement. Les questions et vérifications Hélécine restent à titre de trace ; A2 (mentions légales) et Q3 sont à refaire pour Hannut.

Sans PV après 2023 ni accès exploitable à Délibérations.be, Hélécine ne permet de répondre aux questions de type « dernières décisions » que sur 2022-2023 (un ordre du jour annonce des points, il ne contient pas de décisions). La règle de départage initiale (`Suivi_selection_source.md` §5) donnait Hannut. Le choix d'Hélécine dépendait de A1 et A3 ; ils sont faits et ont conduit à l'abandonner (voir la note ci-dessus).

## 4. Éléments à produire (non commencés)

- Document de référence consolidé (statuts Validé / Proposé / Ouvert).
- Conception technique minimale : schéma de passage et de citation, découpage par point d'ordre du jour, agent ou pipeline fixe, place du serveur MCP.
- Plan d'implémentation sur les jours 10, 11, 14, 15, 16, 17 (+ 12 et 13 en charge légère), avec critères de vérification liés à `Grille_competences_Masterbadge.md`.
- Checklist d'inventaire par commune (types de documents, URL, période, format).
- Journal de relecture du code généré, journal tokens et coûts, note sécurité / éthique / légale.

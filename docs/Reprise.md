# Reprise du projet

> **Fichier de reprise unique du projet.** Mis à jour en fin de chaque séance, sur place : on ne crée pas d'autre document de suivi. Dernière mise à jour : 26 octobre 2026, soir. Chaque point est **Ouvert** tant qu'il n'est pas tranché.

## Prochaine étape (à lire en premier)

**Poursuivre l'analyse fonctionnelle avec `/grill-with-docs`** (lancée le 26 oct. 2026). Document de référence : `Analyse_fonctionnelle.md` (statuts Validé / Proposé / Ouvert) ; vocabulaire dans `GLOSSARY.md`. Reprise concrète :
1. **Répondre à Q15 à Q20** (tableau « Analyse fonctionnelle : questions en attente » plus bas).
2. **Relire le brouillon du persona principal** (`Persona_citoyen.md` §9) : qu'est-ce qui sonne faux ?
3. Ensuite, définir les fonctionnalités restantes (question libre, Vérifier, Comprendre, Couverture, S'orienter), puis les étapes 3 à 7 de l'ordre ci-dessous.

- **Pourquoi** : l'analyse du besoin est incomplète. Persona non validé, critères de succès faibles, comportement des fonctionnalités et règles métier non écrits (voir l'analyse du 24 oct. dans la conversation ; points repris ci-dessous).
- **Méthode** : `/grill-with-docs`, questions par tours avec recommandation, résultats dans `docs/` en français, marqués Validé / Proposé / Ouvert.
- **Ordre validé le 26 oct. 2026** (remplace l'ordre du 24 oct.) : (1) personas ; (2) fonctionnalités, avec scénario, contraintes et type de réponse pour chacune ; (3) règles métier transverses (refus, « décision » contre « ordre du jour », neutralité, données personnelles, « projet de décision ») ; (4) entités et vocabulaire (séance, point, décision, thème/sujet, inventaire des institutions) ; (5) cas d'échec (commune ou période non couverte, injection) ; (6) critères de succès ; (7) versions. `Cadrage_V0.md` est considéré comme préliminaire : ses priorités ne sont pas reprises.
- **Garde-fou** : pas de conception technique avant la fin des phases 1 et 2. `Brainstorm_app_citoyenne.md` a été relu en entier le 26 oct.
- **En parallèle, sans bloquer** : vérifications Hannut (PV des séances 2026, archives avant 2025 = A4, mentions légales hannut.be = A2, données personnelles = B4). Ajouts du 26 oct. : contenu de `deliberations.be/hannut/publications` (règlements, taxes, redevances) et existence de résumés sur Délibérations.be (Q15). Choisir l'extrait de PV pour les entretiens (`Guide_entretien_persona.md` §4) et contacter les personnes à interroger (frère et sœur de Benj, parents).

**Changements du 24 oct.** Commune de départ : Hannut au lieu d'Hélécine (`Suivi_selection_source.md` §6). Règle de reprise ci-dessus ajoutée à `CLAUDE.md`.

## 1. Décisions à prendre

| N° | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Lancer le workflow `~/.ai-context/project-start.md` en version allégée (consolider phases 1-2, puis conception technique minimale, puis plan jour par jour) ? | Oui : le déroulé général n'est écrit nulle part | **Approuvé le 24 oct. 2026**, lancement à la séance suivante (voir « Prochaine étape ») |
| Q2 | Faire les vérifications A1 et A3 sur Hélécine avant que le plan soit écrit, ou écrire un plan qui couvre les deux cas ? | Les faire d'abord (environ 15 min) : elles conditionnent « Suivre les dernières décisions » | **Sans objet** : A1 et A3 sont faites (voir Résultats §2) |
| Q3 | Limite du nombre de communes pour la V0/V1 | 3 à 5 maximum, chiffre à fixer après l'ingestion d'Hélécine (coût réel par commune) | **Ouvert** |
| Q4 | Journal de relecture : « lecture » = relecture du code généré ? Format fichier structuré + rendu HTML plutôt qu'interface web dédiée ? | Oui aux deux | **Ouvert** (à confirmer) |
| Q5 | Préparer le gabarit du jeu de test et un premier lot de questions candidates pour Hélécine ? | Oui, après Q2 ; les réponses de référence sont vérifiées par Benj | **Ouvert** |

### Analyse fonctionnelle : questions en attente (tour du 26 oct. 2026)

> Numérotation propre à la session `/grill-with-docs` (elle ne reprend pas Q1 à Q5 ci-dessus). Les décisions des tours précédents (Q1 à Q14) sont dans `Analyse_fonctionnelle.md`. Les réponses à Q15 à Q20 y seront reportées.

| N° | Question | Recommandation | Statut |
|---|---|---|---|
| Q15 | Que contient le « résumé » d'Explorer ? (a) intitulés des points d'ordre du jour, mot pour mot ; (b) texte officiel de description s'il existe sur Délibérations.be ; (c) résumé rédigé par le LLM | (a) seulement pour Explorer, aucune prose générée. (b) reste ouvert : à vérifier dans le navigateur si Délibérations.be fournit des résumés (A1 ne tranche pas entre décision complète et résumé) et si la réutilisation est permise. (c) réservé à Suivre, plus tard, avec citations | **Ouvert** |
| Q16 | Explorer sans lieu : que fait l'application ? | Elle demande l'institution (aide à reformuler, avec la liste des institutions couvertes) et ne devine jamais. Hannut seule couverte : pré-sélectionnée mais visible. Commune non couverte : refus avec état de la couverture | **Ouvert** |
| Q17 | Suivre : décisions seulement, ou aussi règlements ? | Suivre = chronologie de décisions (événements datés). Le contenu d'un règlement (un état) se consulte par la question libre et par le lien vers la règle. La chronologie signale quand une décision modifie un règlement et y renvoie | **Ouvert** |
| Q18 | « Sujet » et « thème » | Thème = catégorie de la liste fixe (filtre fiable). Sujet = ce que le citoyen veut suivre, en ses mots (« écoles communales »), qui peut traverser plusieurs thèmes (recherche libre). Suivre accepte les deux. Limite : un sujet mal défini ramène du bruit. Ajouter « Sujet » au glossaire | **Ouvert** |
| Q19 | Inventaire des institutions : granularité et moment | Tableau par type d'organe (niveau, organe, documents publiés, où), complet et vérifié pour Hannut (conseil, collège, CPAS, zone de police, intercommunales, asbl communales), sommaire ailleurs et marqué ⚠️. À l'étape « entités et vocabulaire », en reprenant `Cadrage_institutionnel.md` | **Ouvert** |
| Q20 | Vérifier : que se passe-t-il à l'ouverture d'une citation ? | Passage cité avec son contexte immédiat (page indiquée) et lien vers le document d'origine sur le site de la commune. Pas de ré-hébergement des documents ; citations courtes avec source. Le lien vers une règle suit le même mécanisme | **Ouvert** |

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

## 3. Risque à garder en tête

> **Mis à jour le 24 octobre 2026 : Hannut remplace Hélécine comme commune de départ** (voir `Suivi_selection_source.md` §6). Le risque ci-dessous est la raison du changement. Les questions et vérifications Hélécine restent à titre de trace ; A2 (mentions légales) et Q3 sont à refaire pour Hannut.

Sans PV après 2023 ni accès exploitable à Délibérations.be, Hélécine ne permet de répondre aux questions de type « dernières décisions » que sur 2022-2023 (un ordre du jour annonce des points, il ne contient pas de décisions). La règle de départage initiale (`Suivi_selection_source.md` §5) donnait Hannut. Le choix d'Hélécine dépendait de A1 et A3 ; ils sont faits et ont conduit à l'abandonner (voir la note ci-dessus).

## 4. Éléments à produire (non commencés)

- Document de référence consolidé (statuts Validé / Proposé / Ouvert).
- Conception technique minimale : schéma de passage et de citation, découpage par point d'ordre du jour, agent ou pipeline fixe, place du serveur MCP.
- Plan d'implémentation sur les jours 10, 11, 14, 15, 16, 17 (+ 12 et 13 en charge légère), avec critères de vérification liés à `Grille_competences_Masterbadge.md`.
- Checklist d'inventaire par commune (types de documents, URL, période, format).
- Journal de relecture du code généré, journal tokens et coûts, note sécurité / éthique / légale.

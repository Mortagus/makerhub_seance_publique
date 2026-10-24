# Reprise du projet

> **Fichier de reprise unique du projet.** Mis à jour en fin de chaque séance, sur place : on ne crée pas d'autre document de suivi. Dernière mise à jour : 24 octobre 2026, ~22 h. Chaque point est **Ouvert** tant qu'il n'est pas tranché.

## Prochaine étape (à lire en premier)

**Lancer le workflow `~/.ai-context/project-start.md` en version allégée, phases 1 et 2 d'abord** (problème et analyse fonctionnelle). **Approuvé par Benj le 24 oct. 2026** (Q1), lancement prévu à la séance suivante.

- **Pourquoi** : l'analyse du besoin est incomplète. Persona non validé, critères de succès faibles, comportement des fonctionnalités et règles métier non écrits (voir l'analyse du 24 oct. dans la conversation ; points repris ci-dessous).
- **Méthode** : `/grill-with-docs`, questions par tours avec recommandation, résultats dans `docs/` en français, marqués Validé / Proposé / Ouvert.
- **Ordre prévu** : (1) scénario de démonstration et persona ; (2) critères de succès ; (3) règles métier (refus, « décision » contre « ordre du jour », neutralité, données personnelles, « projet de décision ») ; (4) comportement détaillé d'Explorer et Suivre, conversation à un ou plusieurs tours ; (5) entités et vocabulaire (séance, point, décision, matière/thème/sujet) ; (6) cas d'échec (commune ou période non couverte, injection).
- **Garde-fou** : pas de conception technique avant la fin des phases 1 et 2. Lire d'abord `Brainstorm_app_citoyenne.md` (scénarios utilisateurs, ligne ~127), pas encore relu en entier.
- **En parallèle, sans bloquer** : vérifications Hannut (PV des séances 2026, archives avant 2025 = A4, mentions légales hannut.be = A2, données personnelles = B4).

**Changements du 24 oct.** Commune de départ : Hannut au lieu d'Hélécine (`Suivi_selection_source.md` §6). Règle de reprise ci-dessus ajoutée à `CLAUDE.md`.

## 1. Décisions à prendre

| N° | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Lancer le workflow `~/.ai-context/project-start.md` en version allégée (consolider phases 1-2, puis conception technique minimale, puis plan jour par jour) ? | Oui : le déroulé général n'est écrit nulle part | **Approuvé le 24 oct. 2026**, lancement à la séance suivante (voir « Prochaine étape ») |
| Q2 | Faire les vérifications A1 et A3 sur Hélécine avant que le plan soit écrit, ou écrire un plan qui couvre les deux cas ? | Les faire d'abord (environ 15 min) : elles conditionnent « Suivre les dernières décisions » | **Sans objet** : A1 et A3 sont faites (voir Résultats §2) |
| Q3 | Limite du nombre de communes pour la V0/V1 | 3 à 5 maximum, chiffre à fixer après l'ingestion d'Hélécine (coût réel par commune) | **Ouvert** |
| Q4 | Journal de relecture : « lecture » = relecture du code généré ? Format fichier structuré + rendu HTML plutôt qu'interface web dédiée ? | Oui aux deux | **Ouvert** (à confirmer) |
| Q5 | Préparer le gabarit du jeu de test et un premier lot de questions candidates pour Hélécine ? | Oui, après Q2 ; les réponses de référence sont vérifiées par Benj | **Ouvert** |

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

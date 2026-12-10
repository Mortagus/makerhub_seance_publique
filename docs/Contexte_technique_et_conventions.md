# Contexte technique et conventions

> Détails sortis de `CLAUDE.md` pour le garder court. La vision complète est dans `OnePager_projet.md`. `Cadrage_V0.md` est **préliminaire** depuis le 26 oct. 2026 : le périmètre et les priorités se décident dans `Analyse_fonctionnelle.md`. Aligné le 15 nov. 2026 sur la décision de source du 11 nov. (Délibérations.be seule).

## Contexte du projet

Projet de formation (Masterbadge Hardskills Dev IA, Technobel), porté par Benjamin Lemin. Destinataire du one-pager : le coordinateur de la formation. Nom du projet décidé (« Séance publique »), disponibilité non vérifiée.

Mode de collaboration : projet personnel, pas un exercice de formateur. Benj apprend encore les technologies : expliquer les choix non évidents et les idiomes Python/LLM, sans pédagogie exhaustive. Cadrer et clarifier les spécifications **avant** de produire du code assisté.

## Grille d'évaluation et règle de scope

`Grille_competences_Masterbadge.md` liste les objectifs du Masterbadge que le projet doit démontrer (but : mettre en évidence les acquis de la formation, pas seulement livrer un produit). **Toute nouvelle fonctionnalité doit pointer vers un objectif de la grille ; sinon, en discuter avec Benj avant de la développer.**

Le serveur MCP (minimal, un outil) est obligatoire. Autres preuves à produire au fil de l'eau : journal de relecture du code généré, journal tokens/coût (journaliser dès le premier appel LLM), note sécurité/éthique/légale.

Calendrier : 6 jours officiels les 10, 11, 14, 15, 16, 17 décembre 2026 (+ week-end 12-13 en charge légère), jury le 18 décembre.

## Stack prévue (décisions)

Python (venv, Pydantic), extraction du HTML des pages de Délibérations.be (et des PDF si une source PDF revient plus tard), **ChromaDB** avec métadonnées (institution identifiée par code Statbel, date, thème), API LLM avec sorties structurées, agent + outils (thèmes, décisions, recherche, glossaire), **FastAPI** servant une interface HTML/CSS/JS simple (Streamlit écarté), Docker. Prompts des agents en anglais (hypothèse H7, non testée : à mesurer).

## Contraintes techniques issues des tests de sources

- **Source de la V0 = Délibérations.be uniquement** (décision du 11 nov. 2026, `Suivi_selection_source.md` §6). hannut.be (PV en PDF) est hors V0.
- Délibérations.be publie **une page HTML par point** (en-tête : type de séance, date et heure, « Point N° », matière, statut « projet de décision » / « décision »). Le découpage par point est donc donné par la source : pas de découpage de PDF à faire. Le repère de citation est séance, date, point n° et adresse de la page (pas de numéro de page).
- Volume V0 : 11 séances (20 nov. 2025 au 19 nov. 2026), 317 points, plus 54 publications (règlements, taxes, ordonnances).
- **Collecte** (✅ cadrée le 23 nov. 2026, ADR 0001 ; Hannut collecté le 23 nov., extension à 4 communes voisines le 29 nov. : `Reprise.md`) : pas d'API ouverte ; ✅ `robots.txt` revérifié le 15 nov. 2026 : `Crawl-delay: 120` pour tous les robots, aucune interdiction sur les pages `/<commune>/decisions` ni `/publications`, environ 150 robots nommés (dont ceux d'OpenAI) entièrement bloqués. Respecter ce délai pour 317 points + 54 publications représente **environ 12 h de collecte** : faisable une fois, à prévoir hors des jours de développement, avec reprise sur erreur. Aucun fichier téléchargeable constaté.
- **Conditions de réutilisation de Délibérations.be non trouvées** (action A2, **Ouvert**) : c'est désormais la seule source, le risque est concentré. Question juridique, à ne pas trancher seuls (piste : contacter iMio ou la commune).
- Le texte officiel contient des coquilles : il est cité tel quel, jamais corrigé.
- Sécurité à traiter explicitement : injection de prompt présente dans les documents, données personnelles (personnes privées et élus nommés avec leur groupe politique, malgré le masquage RGPD annoncé : B4), biais.
- Jeu de test de référence de 20 à 30 questions, incluant des cas de **refus attendu** et de **chronologie**, à écrire pour Hannut (les candidats de `Cas_test_Helecine.md` §5 servent d'inspiration).

## Conventions de documentation

- Marqueurs de fiabilité : ✅ vérifié sur une source, ⚠️ supposition/connaissance générale à vérifier. Les conserver et ne pas promouvoir un ⚠️ en ✅ sans source.
- `Suivi_selection_source.md` tient le journal des décisions et le statut des hypothèses (H1…H8) : le mettre à jour quand une décision est prise.
- `OnePager_projet.md` = vision complète ; `Cadrage_V0.md` = périmètre figé de la V0 (19 nov.), issu de `Analyse_fonctionnelle.md`. Ne pas mélanger les deux.
- Doc en français ; code, commentaires et commits en anglais. **Identifiants** (classes, fonctions, variables, modules) en anglais et sans abréviation : règle globale de Benj (`~/.ai-context/profile.md`, 3 déc. 2026). Le code existant (E0 à E6) a des identifiants français et des abréviations (`ech`, `ms`, `m`, `r`…) : renommage dans une passe « propreté du code » en fin de projet, si le temps le permet (non prioritaire, Benj, 4 déc. 2026 ; liste des retouches dans `.scratch/implementation-v0/relecture-E6.md`) ; d'ici là, le nouveau code suit le style existant.
- **Docstrings** (Validé par Benj le 3 déc. 2026) : style Google (`Args:`, `Returns:`, `Raises:`), obligatoires sur les méthodes publiques et les fonctions de plus de 3 paramètres (une ligne par paramètre). Appliquées au code d'E4 et aux étapes suivantes ; E0 à E3 rattrapées plus tard par Benj.
- **Reprise de séance** : en début de séance, lire le bloc « Prochaine étape » de `Reprise.md` ; en fin de séance, le mettre à jour sur place. Ne pas créer d'autre document de suivi. Ne pas y lister les commits poussés ou non poussés (l'état change hors séance) : écrire seulement « vérifier les commits non poussés (`git status -sb`) ». Les décisions durables vont dans `Suivi_selection_source.md` (journal), pas dans `CLAUDE.md`.

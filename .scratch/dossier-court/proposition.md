# Dossier court : proposition de coupes (14 déc. 2026)

> Proposition de Claude, à arbitrer par Benj ligne par ligne. Rien n'est encore coupé.
> Décision de Benj (14 déc.) : la version longue reste la page `/dossier.html` de l'application ; le PDF rendu est une version réduite, environ 20 pages hors annexes (aujourd'hui 43 pages de corps, 50 au total).

## Critères de pertinence

Chaque sous-section est jugée sur quatre critères, dans cet ordre :

1. **Exigé** : la consigne Technobel la demande (`Checklist_livrable.md` §2). Non négociable : on peut condenser, pas supprimer.
2. **Preuve** : c'est la seule preuve d'un objectif du Masterbadge (annexe A). Si oui, en garder au moins une phrase.
3. **Oral** : elle porte le fil rouge (« le modèle rédige, le code garantit, l'évaluation mesure ») ou l'argument « développeur et non vibe coder », ou elle prépare une question probable du jury.
4. **Lisibilité pour un jury mixte** (correction de Benj, 14 déc.) : le jury compte des profils techniques et des profanes. Chaque section doit se comprendre sans le reste du dossier, tout en gardant la substance technique (mécanismes, chiffres, compromis) qu'un développeur attend.

Verdicts : **Garder** (presque tel quel) · **Condenser** (même message, en beaucoup moins de mots) · **Long seul** (reste dans `/dossier.html`, sort du PDF).

Règle transversale : **chaque chiffre est dit une fois**. Aujourd'hui, « 13, 24, 13 sur 29 » apparaît 5 fois (résumé, 4.3, 6.5, 6.6, 7.1) et le taux de `soutenu` 4 fois (résumé, 6.5, 7.2, 7.3).

## Tableau des verdicts

| § | Mots | Critères | Verdict | Ce qui reste dans le PDF |
|---|---|---|---|---|
| Résumé | 320 | Oral, lisibilité | Garder | Tel quel, retouches minimes |
| 1.1 Le problème | 230 | Exigé | Condenser | Les trois puces, une ligne chacune |
| 1.2 Pour qui | 150 | Exigé | Condenser | Persona + « ne sont pas visés » en une phrase |
| 1.3 Objectif | 180 | Exigé, oral | Garder | Les trois principes, la couverture |
| 1.4 Pourquoi l'IA | 210 | Exigé, oral | Garder | Le cœur du fil rouge (ADR 0002) |
| 2.1 Fonctionnalités | 380 | Exigé | Condenser | Le tableau ; le paragraphe technique en une ligne |
| 2.2 Hors périmètre | 120 | Exigé | Garder | Liste courte |
| 2.3 + 2.4 Parcours et critères | 350 | Exigé | Condenser | **Fusion en un seul tableau** étape / critère |
| 3.1 + 3.2 Origine, nature | 400 | Exigé | Condenser | Un paragraphe : source, pourquoi elle, ce qu'est un point |
| 3.3 Collecte et préparation | 330 | Exigé | Condenser | Le schéma + trois étapes en une ligne chacune ; ADR 0001 en une phrase |
| 3.4 Exemple | 200 | Exigé (exemple) | Garder | L'extrait, raccourci |
| 3.5 Précautions | 800 | Exigé, preuve (RGPD, AI Act, biais) | Condenser | Données personnelles (puces) ; réutilisation (une phrase) ; cadre légal en 4 lignes ; biais en 2 lignes. **Erreurs de la source : long seul** |
| 4.1 Architecture | 250 | Exigé (schéma) | Garder | Schéma + tableau des outils, texte réduit |
| 4.2 Technologies | 330 | Exigé, oral (ADR 0003) | Condenser | Tableau, colonne « Pourquoi » raccourcie ; ADR 0003 en 2 lignes |
| 4.3 Modèle retenu | 700 | Exigé (justification) | Condenser | 4 raisons courtes ; Sonnet : conclusion + tableau réduit à 4 lignes ; embeddings 2 lignes. **« Recherche sémantique seule » : long seul** (une phrase reste) |
| 4.4 Parcours d'une question | 240 | Oral (point technique) | Garder | Schéma + 5 étapes |
| 4.5 Sécurité et coûts | 600 | Exigé, preuve (OWASP, coûts) | Condenser | Défenses en 4 puces ; tableau OWASP gardé (preuve) ; coûts 2 lignes |
| 5.1 Captures | 700 + 7 images | Exigé (captures) | Condenser | **5 captures** (choix de la commune, chronologie, Vérifier, refus, coulisses), légende de 1 à 2 lignes. **Accueil et progression : long seul** |
| 5.2 Traitements importants | 1 100 | Exigé, oral | Condenser | Vérification (gardée, c'est le point technique) ; boucle de l'agent 3 lignes ; recherche + liste complétée par le code en un paragraphe (l'histoire « une consigne ne contraint pas » reste : argument développeur). **Alias courts : long seul** ; refus 2 lignes |
| 5.3 Dépôt | 80 | Exigé (lien) | Garder | Tel quel |
| 5.4 Réel / simulé | 200 | Exigé | Garder | Tableau, lignes MCP et persona fusionnées ailleurs |
| 6 intro + 6.1 Tests | 350 | Preuve (relire et tester) | Condenser | Un paragraphe : 398 tests, faux client, les cas critiques ; **répartition par module : long seul** |
| 6.2 Jeu de test | 400 | Exigé (cas de test) | Condenser | Tableau + 3 lignes |
| 6.3 Qualité | 1 300 | Exigé (comment la qualité est appréciée) | Condenser fort | Tableau des critères ; colonne `soutenu` et sa règle stricte ; juge calibré en 5-6 lignes (calibration, arbitrage, aveugle, avec les chiffres). **« Ce que l'exercice a montré » : long seul** (une phrase sur la limite de conception reste) |
| 6.4 Injection | 300 | Preuve (injection) | Condenser | 4 lignes |
| 6.5 Résultats | 1 500 | Exigé (attendus, obtenus, réussites, échecs) | Condenser | Tableau principal ; échecs en 4 puces courtes ; **défaut D10 trouvé par le juge gardé** (leçon, argument développeur) en 4 lignes. **Récit du premier passage et des campagnes ciblées : long seul** (une phrase) ; durées 2 lignes |
| 6.6 Variabilité | 800 | Oral (scénario stabilisé) | Condenser | Le tableau de stabilisation + 2 lignes. **Paragraphes narratifs : long seul** |
| 6.7 Limites de l'évaluation | 650 | Exigé (limites) | Condenser | 5 puces |
| 7.1 Difficultés | 500 | Exigé | Condenser | Tableau réduit à 5 lignes |
| 7.2 Limites connues | 450 | Exigé | Condenser | 5 puces, renvois à 5.4 et 6.7 sans répéter |
| 7.3 Améliorations | 750 | Exigé, oral (V2) | Condenser | 5 améliorations, 1 à 2 lignes chacune ; base relationnelle et graphe en 2 lignes |
| 7.4 Apprentissages | 300 | Exigé, oral | Garder | **Encore marqué « premier jet, à réécrire par Benj »** |
| Annexes A, B, C | 1 800 | Preuve, hors compte | Garder | Renvois de l'annexe A à recaler sur la version courte |

Estimation : environ 14 200 → 7 000 mots de corps, 7 → 5 captures. Ça devrait donner 20 à 23 pages ; à mesurer sur le PDF, pas à supposer.

## Mécanique proposée

Deux fichiers sources : `docs/Dossier_projet.md` (long, inchangé, toujours servi en `/dossier.html`) et `docs/Dossier_projet_court.md` (copie coupée, source du PDF rendu). `build_dossier.py` gagne une option pour produire le PDF depuis la version courte.

Alternative écartée : une seule source avec des blocs marqués « long seulement », filtrés à la génération. Elle évite deux copies, mais condenser veut dire réécrire, donc avoir deux textes par section : les marqueurs deviendraient illisibles. Le dossier est figé après le 16, donc le risque que les deux copies divergent est faible.

## Décisions de Benj (14 déc. 2026)

1. **Mécanique : deux fichiers**, validée.
2. **Tableau des verdicts : validé**, aucun désaccord.
3. **Ordre de vérité** : (1) le projet dans son état actuel fait foi ; (2) le dossier long garde sa structure et présente les données du projet de façon claire et complète ; (3) la version courte réduit au maximum, reste digeste et donne envie d'être lue ; (4) le deck garde sa propre structure, son objectif est différent. Conséquence : l'écart d'ordre entre 7.3 et la V2 du deck n'est pas un défaut à corriger.
4. **Avant de couper** : vérification de fond du dossier long contre le projet (`verification.md`), corrections appliquées au dossier long, puis version courte.
5. **7.4** : Benj la relit et la retravaille lui-même.

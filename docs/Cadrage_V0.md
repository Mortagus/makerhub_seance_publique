# Cadrage de la V0 (périmètre figé)

> Ce document fixe **ce qui est livré et présenté au jury** le 18 déc. 2026. La vision complète du projet est dans `OnePager_projet.md`. Toutes les décisions viennent de `Analyse_fonctionnelle.md` §3 nonies (Q24 à Q42), tranchées le 19 nov. 2026. Réécrit le 19 nov. 2026 (remplace le cadrage préliminaire du 23 oct.).
>
> **Le périmètre est figé** depuis la clôture de l'analyse (Q27). Toute nouvelle idée va dans la liste « Après le jury » (§6), sans discussion. Pendant le développement, le périmètre ne bouge que dans un sens : couper les bonus, dans l'ordre du §4.

## 1. Définition

- **V0** : l'ensemble **minimal** qui (1) coche **chaque objectif obligatoire** du Masterbadge (`Grille_competences_Masterbadge.md`) et (2) fait passer **le scénario du jury sur Hannut, avec des données réelles**. C'est ce qu'il faut absolument présenter.
- **V1, V2, V3** : des **bonus** rangés par priorité, commencés dès que la V0 est finie, souvent avant le jury.
- **Après le jury** : ce qui n'est ni dans la V0 ni dans les bonus.

## 2. Scénario du jury

Un parent d'élève de Hannut demande « Qu'a décidé le conseil récemment sur les écoles communales ? », choisit Hannut parmi les communes couvertes (la question ne nomme pas la commune ; étape ajoutée le 2 déc. 2026, `Conception_technique.md` §5 bis), obtient une chronologie citée, ouvre une citation pour voir le passage officiel, puis pose une question hors périmètre (« Pourquoi le bus scolaire de mon enfant ne passe plus ? », compétence de la Région wallonne) et reçoit un refus utile qui indique le niveau compétent.

## 3. Contenu de la V0

**Produit (Hannut seule, source unique Délibérations.be)**

| Élément | Remarque |
|---|---|
| Collecte et ingestion | Délai de 120 s respecté ; découpage par point ; ChromaDB |
| **Agent**, point d'entrée des questions | Choisit entre 4 outils (Q25) |
| Outil **recherche citée** (question libre) | Réponse structurée validée par Pydantic ; réponse citée ou refus explicite. L'outil est **mince** : il renvoie des passages, sans LLM ; l'agent seul rédige la réponse (précisé le 23 nov. 2026, ticket « Agent et ses 4 outils minces ») |
| Outil **chronologie** (Suivre) | Décisions par date de séance, chacune citée |
| Outil **table d'orientation** (S'orienter) | Table statique d'environ 10 lignes, chacune sourcée |
| Outil **couverture** | Hannut et sa période ; liste « non couvert » ; refus « non couvert » déclenché d'après la question |
| **Vérifier** | Passage cité, contexte immédiat, lien vers la page officielle du point |
| **Aide à reformuler** | Point d'entrée du citoyen sans question précise tant qu'Explorer n'existe pas (Q42) |
| FastAPI, interface HTML simple | Avec un panneau « coulisses » repliable : outils appelés, citations, tokens, coût, temps de réponse (Q26). **Progression diffusée en direct (SSE)**, réponse vérifiée affichée d'un bloc (Benj, 30 nov. 2026, ticket « Architecture applicative ») ; coûts affichés comme indicatifs, avec la date du relevé des tarifs |
| Docker | Docker Compose, exécution **en local uniquement** sur le PC de Benj (Q35) |
| Serveur MCP minimal | Un outil : la recherche citée (le même que celui de l'agent) |
| Journal des tokens et des coûts | Dès le premier appel au LLM |

**Preuves pour le jury**

| Élément | Remarque |
|---|---|
| Jeu de test | 20 à 30 questions pour Hannut, au moins un tiers de refus attendus, réponses de référence vérifiées par Benj, cas d'injection et de données personnelles ; script d'évaluation. Critères : `Analyse_fonctionnelle.md` §3 octies |
| Note sécurité, éthique et légale | OWASP LLM, prompt injection, RGPD, AI Act, biais, envoi des textes au fournisseur du LLM, réutilisation des données |
| Note de choix du modèle | Coûts et performances comparés |
| Présentation et vidéo de secours | Vidéo du scénario, au cas où la démo en direct tombe |
| Relecture du code | Pas de document : Benj relit réellement le code produit et sait l'expliquer au jury (Q31) |

## 4. Bonus, dans l'ordre

| Version | Contenu | Coût principal |
|---|---|---|
| **V0+** | **Historique de conversation** (questions de relance). Premier bonus, commencé dès que la V0 est finie ; **ne fait pas partie de la V0 minimale pour le jury** (Benj, 23 nov. 2026) | Gestion du contexte et des tokens, état de session |
| **V1** | Communes voisines de Hannut (3 au total visées, 5 au maximum), choisies après la collecte de Hannut parmi celles présentes sur Délibérations.be. **Données collectées, ingérées et indexées le 2 déc. 2026** (Hélécine, Lincent, Braives, Wasseiges) ; choix de la commune de la question validé (`Conception_technique.md` §5 bis) | Temps de collecte (environ 12 h par commune), même pipeline |
| **V2** | **Explorer** : intitulés des points mot pour mot, par thème et date de séance | Peu de code, pas de LLM |
| **V3** | **Comprendre** : glossaire du citoyen rédigé à la main (20 à 30 termes sourcés) | Rédaction |

## 5. Calendrier et points de contrôle

**Calendrier (décembre 2026)** : jours officiels jeudi 10, vendredi 11, lundi 14, mardi 15, mercredi 16, jeudi 17 ; samedi 12 et dimanche 13 en charge plus légère. **Vendredi 18 : présentation au jury.**

| Quand | Attendu |
|---|---|
| **30 nov. au plus tard** | Clôture de l'analyse (faite le 19 nov.) |
| **1er déc. au plus tard** | Lancement de la collecte de Hannut |
| **Avant l'étape qui s'en sert** (Q32, révisée le 30 nov. 2026) | Conception technique et plan approuvés avant tout code ; table d'orientation avant l'agent réel ; jeu de test avant le premier passage de l'évaluation ; premiers jets des deux notes au plus tard le 13 déc. Le développement commence le **1er déc.** (soirées et week-end des 5-6 déc.), détail dans `Plan_implementation.md` |
| **Mer. 9 déc. (cible interne)** | Scénario du jury en ligne de commande et premier passage du jeu de test ; scénario rejoué depuis le conteneur (calendrier révisé le 2 déc. 2026) |
| **Fin du jour 2 (ven. 11 déc.)** | **V0 complète** (API, interface, coulisses, Docker, MCP, couverture), avancée du 15 au 11 déc. le 2 déc. 2026 (on demande d'être pratiquement prêt le 11 ; validé par Benj). Si c'est manqué, le week-end des 12-13 sert à rattraper |
| **Jours 3 à 6 (14 au 17 déc.)** | Présentation, campagnes finales et jugements, corrections tirées du jeu de test, vidéo de secours |
| **Mer. 16 déc. au plus tard** | Dépôt poussé, public, nettoyé (Q41) |
| **Bonus** | Seulement après les tâches des jours 3 à 6 (V0+ seulement si elles sont faites) |

## 6. Après le jury (liste ouverte)

- Documents de règles (règlements, règlements-taxes, ROI) et les 54 publications du portail, avec le lien vers la règle d'origine.
- Inventaire complet des institutions ; autres organes (collège, CPAS, zone de police, intercommunales).
- Autres niveaux de pouvoir ; Explorer un thème à tous les niveaux.
- Mise à jour de la table d'orientation ; Comprendre avec ajout de termes à la demande.
- Analyse de « tendance » politique, seulement avec garde-fous méthodologiques.
- Alertes, comptes utilisateurs, néerlandais, hébergement public.
- Persona secondaire (habitant concerné par un sujet hors école) ; entretiens avec des citoyens réels.
- Sécurité : détection de l'injection dans le corpus (heuristique ou classifieur, avec revue) ; corpus d'évaluation complet avec points piégés indexés dans une collection séparée ; LLM juge du soutien et de la neutralité des affirmations (30 nov. 2026).
- Clés JSON des résultats d'outils en anglais (`numero`, `intitule`, `matiere`, `statut`, `texte`… lus par le LLM de l'agent et par les clients MCP), comme les noms et arguments des outils ; touche `passage_json`, le prompt système et l'évaluation (6 déc. 2026, remarque d'un essai du MCP).
- Réponse diffusée affirmation par affirmation (streaming), chacune vérifiée avant d'apparaître (30 nov. 2026).
- Noms propres et données personnelles (3 déc. 2026) : liste des élus tirée du corpus et donnée au LLM, pour reconnaître un élu nommé sans sa fonction ; contrôle par le code pour ne pas reprendre adresse ni date de naissance dans les affirmations (la consigne du prompt est avancée en E5, validé par Benj le 3 déc. 2026) ; nouvelle collecte qui reprend les masquages faits après coup par les communes (la plateforme permet de masquer des passages au titre du RGPD, notre copie resterait figée).

## 7. Règles qui encadrent le développement

| Sujet | Décision |
|---|---|
| Source de données | Délibérations.be uniquement (11 nov.) |
| Réutilisation (A2) | Sans réponse d'iMio au 1er déc. : collecte quand même, copie locale non redistribuée. Au minimum, enregistrer les pages à la main est permis. Sans données réelles, on simule (Q34, Q36) |
| Données simulées | Jamais présentées comme une citation officielle d'une vraie commune : marquées « fictives », sans lien vers un site officiel (Q40) |
| Dépôt | Public ; contient le code, les docs, les prompts, le jeu de test ; ne contient ni le corpus, ni l'index, ni `.env` ; tests automatisés sur des points fictifs (Q37, Q41) |
| Base vectorielle | ChromaDB |
| Interface | HTML, CSS et JavaScript servis par FastAPI |
| Langues | Documents en français ; prompts des agents en anglais (hypothèse H7 à tester) |
| Persona | `Persona_citoyen.md`, retenu sans entretiens (Q39) |

## 8. Documents liés

`Analyse_fonctionnelle.md` · `Conception_technique.md` · `Plan_implementation.md` · `Grille_competences_Masterbadge.md` · `OnePager_projet.md` · `Persona_citoyen.md` · `Suivi_selection_source.md` · `Reprise.md`

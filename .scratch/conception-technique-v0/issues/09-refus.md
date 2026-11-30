# Refus : non couvert, rien de pertinent, personne privée, opinion

Type: grilling
Status: resolved
Blocked by: 07, 08

## Question

Comment chaque refus des cas d'échec (Analyse fonctionnelle §3 septies) est-il déclenché : détection de la commune, période ou institution hors couverture (extraction par le LLM ou règles), seuil « rien de pertinent », question centrée sur une personne privée, question d'opinion, autre langue ? Qui décide : un outil, le prompt, le code ?

Contexte apporté par « Modèle de données » : forme de `Refus` posée (`motif` ∈ `non_couvert`, `rien_de_pertinent`, `personne_privee`, `opinion` ; `message` ; `niveau_competent` facultatif), à affiner ici (ex. autre langue : nouveau motif ou non).

Contexte apporté par « Vérification des citations mot pour mot » : **5e motif `citation_non_verifiee`** quand aucune affirmation ne survit à la vérification et à l'essai correctif (message honnête, liens vers les points consultés) ; message exact à préciser ici.

Contexte apporté par « Agent et ses 4 outils minces » : outils minces sans LLM, un seul rédacteur (l'agent) ; `coverage()` renvoie le registre (partie calculée + `data/non_couvert.json`) et les matières présentes ; `orientation_table()` renvoie toute la table (`data/orientation.json`, champ `niveau`), le LLM choisit la ligne ; table et registre restent des outils, avec repli noté (une ligne de couverture dans le prompt système si l'évaluation montre des « non couvert » manqués). Budget : 4 tours avec outils puis réponse forcée sans outils.

## Comments

- 30 nov. 2026, depuis « Défenses contre l'injection » : le LLM ne renvoie que `motif` et un `orientation_id` facultatif ; le message affiché vient d'un **gabarit par motif** écrit dans le code (formulation à trancher ici) ; `orientation_id` inconnu retiré et journalisé. Une demande d'extraction du prompt système reçoit l'aide à reformuler.

**30 nov. 2026, tour 1 répondu par Benj** (grilling en cours, ticket `claimed`) :
- Q1 LLM décide des refus sémantiques, code des refus mécaniques, pas de routeur : oui.
- Q2 Non couvert par le LLM via `coverage()` (consigne : l'appeler avant toute recherche si la question nomme une commune, une institution ou une période) ; pas de pré-contrôle en code ; ligne dans le prompt = correctif : oui.
- Q3 Couverture partielle : le LLM répond sur ce qui est couvert, le code ajoute sous chaque réponse citée et chronologie une ligne de couverture calculée ; `non_couvert` seulement si rien n'est couvert : oui.
- Q4 Pas de seuil de score ; le LLM juge ; jamais `rien_de_pertinent` sans recherche (consigne) ; drapeau « refus sans recherche » dans la `Trace`, vérifié par l'évaluation : oui.
- Q5 Pas de motif `hors_competence` : `orientation_id` facultatif sur `rien_de_pertinent` et `non_couvert`, interdit ailleurs : ok. **Réserve de Benj** : attention à la source qui établit quel niveau gère quel organisme et quelles responsabilités ; à vérifier pendant les tests manuels (chaque ligne de `data/orientation.json` porte déjà `source_url` et `consulte_le`).
- Q6 Définition de la personne privée (personne physique nommée ou identifiable hors fonction publique ; élus et agents dans leur fonction, entreprises, asbl exclus) ; refus sans recherche ; nom présent par hasard → réponse normale : oui.
- Q7 Opinion = jugement, recommandation de vote, prédiction, comparaison de valeur ; question orientée à fond factuel → réponse factuelle ; champ `sujet` ≤ 80 caractères, texte brut, inséré dans le gabarit : oui.
- Q8 Autre langue : booléen commun `question_pas_en_francais`, phrase fixe en français + courte traduction anglaise ajoutée par le code : ok.
- Q9 Échecs techniques = erreurs distinctes (champ `erreur` de la `Trace`), jamais un `Refus` : oui.

**30 nov. 2026, tour 2 répondu par Benj** : Q10 à Q15 oui. Remarque sur Q14 : l'affichage de la `Trace` (coulisses) doit rester clair, même pour Benj.

## Answer

Tranché avec Benj le 30 nov. 2026 (grilling, 2 tours), tout validé.

1. **Qui décide** : le LLM décide des refus qui demandent de comprendre la question (`non_couvert`, `rien_de_pertinent`, `personne_privee`, `opinion`), guidé par le prompt et les outils ; le code décide des refus mécaniques (`citation_non_verifiee`) et des limites d'entrée. **Pas de routeur** (pas de deuxième appel LLM). Risque assumé, mesuré par le jeu de test.
2. **Non couvert** : le LLM appelle `coverage()` avant toute recherche quand la question nomme une commune, une institution ou une période ; pas de pré-contrôle en code. Correctif noté d'avance : une ligne de couverture dans le prompt système.
3. **Couverture partielle** : le LLM répond sur ce qui est couvert ; **le code ajoute sous chaque réponse citée et chaque chronologie une ligne de couverture** calculée depuis le registre. `non_couvert` seulement si rien de la demande n'est couvert.
4. **Rien de pertinent** : **pas de seuil de score** ; le LLM juge les fragments, la vérification des citations empêche de citer à tort. Consigne : jamais `rien_de_pertinent` sans `search_passages` ou `timeline`. Drapeau `refus_sans_recherche` dans la `Trace`, vérifié par l'évaluation, sans blocage.
5. **Hors compétence** : pas de 6e motif. `orientation_id` **facultatif sur `rien_de_pertinent` et `non_couvert`, interdit sur les autres motifs** (validateur Pydantic) ; le gabarit ajoute un suffixe d'orientation sourcé et daté. Réserve de Benj : fiabilité de la source qui attribue organismes et responsabilités aux niveaux de pouvoir, à contrôler pendant les tests manuels.
6. **Personne privée** : personne physique nommée ou identifiable qui n'agit pas dans une fonction publique (élus, directeur général, agents dans leur fonction, entreprises, asbl exclus). Refus **sans recherche**. Un nom présent par hasard dans un sujet ne déclenche pas de refus.
7. **Opinion** : jugement, recommandation de vote, prédiction, comparaison de valeur. Question orientée à fond factuel → réponse factuelle sans reprendre le jugement. Champ LLM **`sujet`** facultatif (≤ 80 caractères, texte brut) inséré dans le gabarit pour proposer une chronologie ; bouton de pré-remplissage = bonus d'interface.
8. **Autre langue** : pas un refus. Booléen **`question_pas_en_francais`** commun à toutes les variantes de la couche LLM ; le code ajoute la phrase fixe.
9. **Échecs techniques** (question > 500 caractères, erreur d'API, sortie invalide après essais, plafond de dépense) : **erreurs distinctes**, jamais un `Refus` ; champ `erreur` dans la `Trace`.
10. **Registre** : vouvoiement, « je », phrases courtes, sans jargon.
11. **Gabarits** (constantes Python dans un seul module, un par motif, testés) ; `{couverture}` et `{orientation}` remplis par le code :
    - `non_couvert` : « Cette question porte sur une institution ou une période que Séance publique ne couvre pas. Documents disponibles : {couverture}. »
    - `rien_de_pertinent` : « Je n'ai trouvé aucun point du conseil communal qui réponde à cette question dans les documents disponibles ({couverture}). »
    - Suffixe d'orientation : « Ce sujet relève en général de : {organisme} ({niveau}). Source : {lien}, consultée le {consulte_le}. »
    - `personne_privee` : « Je ne réponds pas aux questions centrées sur une personne privée. Vous pouvez m'interroger sur une décision ou un sujet traité par le conseil communal. »
    - `opinion` : « Je ne donne pas d'avis : j'informe sur les décisions, sans les juger. » + « Je peux vous montrer les décisions du conseil sur « {sujet} » : demandez par exemple « Qu'a décidé le conseil sur {sujet} ? » » (sans `sujet` : « … sur un sujet », exemple « les écoles »).
    - `citation_non_verifiee` : « J'ai trouvé des points qui semblent liés à votre question, mais je n'ai pas pu vérifier mot pour mot les passages à citer. Plutôt que de risquer une erreur, je préfère ne pas répondre. Vous pouvez consulter ces points directement : {liens} » (5 points consultés au plus : intitulé, date, lien officiel).
    - Aide à reformuler : « Je n'ai pas bien compris votre question. Je réponds sur les décisions du conseil communal ({couverture}). Thèmes présents : {themes}. Exemple : « Qu'a décidé le conseil sur … ? » »
    - Langue : « Séance publique ne fonctionne qu'en français pour l'instant. (Séance publique only works in French for now.) »
12. **Priorité** : `personne_privee` > `opinion` > `non_couvert` > `rien_de_pertinent` (nature de la question d'abord, périmètre ensuite) ; les deux premiers sans appel d'outil. Ordre écrit dans le prompt.
13. **Hors domaine et détournement** (question sans rapport avec les institutions publiques, demande de code ou de poème, extraction du prompt) → **aide à reformuler**.
14. **Budget épuisé** : mêmes règles au tour forcé (répondre avec ce qui est citable, sinon `rien_de_pertinent`) ; drapeau `budget_epuise` dans la `Trace`, compté par l'évaluation. Remarque de Benj : l'affichage de la `Trace` doit être clair, même pour lui.
15. **Glossaire** : définition de « Refus explicite » élargie aux 5 motifs, _Avoid_ « Erreur ».

Pas d'ADR : prompt, gabarits et validateurs se changent sans migration. « Terme absent du glossaire du citoyen » reste lié à Comprendre (bonus V3), hors V0.

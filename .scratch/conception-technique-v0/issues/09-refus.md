# Refus : non couvert, rien de pertinent, personne privée, opinion

Type: grilling
Status: open
Blocked by: 07, 08

## Question

Comment chaque refus des cas d'échec (Analyse fonctionnelle §3 septies) est-il déclenché : détection de la commune, période ou institution hors couverture (extraction par le LLM ou règles), seuil « rien de pertinent », question centrée sur une personne privée, question d'opinion, autre langue ? Qui décide : un outil, le prompt, le code ?

Contexte apporté par « Modèle de données » : forme de `Refus` posée (`motif` ∈ `non_couvert`, `rien_de_pertinent`, `personne_privee`, `opinion` ; `message` ; `niveau_competent` facultatif), à affiner ici (ex. autre langue : nouveau motif ou non).

Contexte apporté par « Vérification des citations mot pour mot » : **5e motif `citation_non_verifiee`** quand aucune affirmation ne survit à la vérification et à l'essai correctif (message honnête, liens vers les points consultés) ; message exact à préciser ici.

Contexte apporté par « Agent et ses 4 outils minces » : outils minces sans LLM, un seul rédacteur (l'agent) ; `coverage()` renvoie le registre (partie calculée + `data/non_couvert.json`) et les matières présentes ; `orientation_table()` renvoie toute la table (`data/orientation.json`, champ `niveau`), le LLM choisit la ligne ; table et registre restent des outils, avec repli noté (une ligne de couverture dans le prompt système si l'évaluation montre des « non couvert » manqués). Budget : 4 tours avec outils puis réponse forcée sans outils.

## Comments

- 30 nov. 2026, depuis « Défenses contre l'injection » : le LLM ne renvoie que `motif` et un `orientation_id` facultatif ; le message affiché vient d'un **gabarit par motif** écrit dans le code (formulation à trancher ici) ; `orientation_id` inconnu retiré et journalisé. Une demande d'extraction du prompt système reçoit l'aide à reformuler.

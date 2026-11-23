# Refus : non couvert, rien de pertinent, personne privée, opinion

Type: grilling
Status: open
Blocked by: 07, 08

## Question

Comment chaque refus des cas d'échec (Analyse fonctionnelle §3 septies) est-il déclenché : détection de la commune, période ou institution hors couverture (extraction par le LLM ou règles), seuil « rien de pertinent », question centrée sur une personne privée, question d'opinion, autre langue ? Qui décide : un outil, le prompt, le code ?

Contexte apporté par « Modèle de données » : forme de `Refus` posée (`motif` ∈ `non_couvert`, `rien_de_pertinent`, `personne_privee`, `opinion` ; `message` ; `niveau_competent` facultatif), à affiner ici (ex. autre langue : nouveau motif ou non).

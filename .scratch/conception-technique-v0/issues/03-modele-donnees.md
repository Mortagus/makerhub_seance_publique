# Modèle de données : Séance, Point, Passage, Citation, réponse structurée

Type: grilling
Status: open
Blocked by: 

## Question

Quels modèles Pydantic représentent Séance, Point (numéro, intitulé, matière, statut, exposé, texte, URL), Passage, Citation et la réponse structurée (réponse courte citée, chronologie, refus explicite, aide à reformuler) ? Quels champs viennent du HTML, lesquels sont calculés ? Quelles métadonnées vont dans ChromaDB ? Statut « En projet » / « Décision » porté par la séance ou par le point ?

Contexte apporté par « ChromaDB en local : recherche hybride possible ? » : les filtres de comparaison n'acceptent que des nombres, donc la date de séance va dans les métadonnées sous forme d'entier (ex. 20250312).

Contexte apporté par « Conception de la collecte » : la page d'un point contient seule numéro, « N sur M », statut, matière, séance et date, exposé et texte ; pas d'UID de point, l'identifiant est le chemin canonique `hannut/decisions/<séance>/<slug>`.

# Vérification des citations mot pour mot

Type: grilling
Status: open
Blocked by: 03

## Question

Comment garantir qu'un passage cité existe mot pour mot dans le point référencé (cœur du « zéro invention ») ? À trancher : ce que le LLM renvoie (identifiant du point + texte du passage, ou positions), normalisation tolérée (espaces, apostrophes, coquilles citées telles quelles), conduite en cas d'échec (nouvel essai, retrait de l'affirmation, refus), où se fait le contrôle (code, jamais le LLM), comment le jeu de test le mesure.

Contexte apporté par « Modèle de données » : le LLM renvoie `point_id` + texte du passage (pas de positions) ; les métadonnées de la Citation sont construites par l'application. Le texte de référence est `paragraphes` (espaces normalisées, apostrophes et casse intactes) : la tolérance sur les apostrophes, la casse ou un passage à cheval sur deux paragraphes reste à trancher ici.

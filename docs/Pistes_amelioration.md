# Pistes d'amélioration et faiblesses observées

> Carnet des faiblesses de l'outil et des idées pour y répondre, ouvert le 15 décembre 2026. **Rien n'est décidé ni codé ici** : chaque piste devient une décision (avec Benj) avant d'être implémentée, après le jury. Une ligne par constat, avec sa date, ce qui est vérifié et ce qui reste une hypothèse. Les limites déjà présentées au jury sont dans le dossier (`Dossier_projet.md`, 7.2 et 7.3) ; ce carnet les complète sans les répéter.

## 1. « Récemment » : le modèle peut filtrer les dates de lui-même

**Constat (15 déc. 2026).** Pendant les captures (`make captures`), la question du scénario a donné une chronologie de **25 points, à partir du 22 janvier 2026**, avec 4 appels au modèle, au lieu de 29 points depuis le 16 décembre 2025. Relancée juste après en ligne de commande (`demander --json`), la même question a donné 29 points, en un seul appel d'outil `timeline` **sans filtre de dates**.

**Cause : hypothèse, non confirmée.** Le code n'a aucune fenêtre de dates pour « récemment ». Les consignes disent déjà que « récemment » vaut « toute la période couverte » (`agent/prompt.py`), et la date du jour est déjà injectée dans le message (`agent/agent.py`). Mais les outils acceptent `date_from` et `date_to`, remplis par le modèle s'il le décide : il a probablement lu « récemment » comme « cette année ». La trace de l'exécution des captures n'a pas été gardée ; on ne peut pas trancher. **Pour la vidéo** : regarder dans les coulisses les arguments de l'étape `timeline` ; refaire la prise s'ils contiennent une date.

**Piste.** Ajouter une consigne ou les dates de la période couverte au prompt n'oriente que le modèle (leçon de l'ADR 0004 : une consigne ne contraint pas). Proposition : **le code décide**, comme pour la commune. Avant l'appel au modèle, il cherche dans la question une période explicite (une année, un mois, « cette année », « depuis », « le mois dernier », « avant », « après »…) ; s'il n'en trouve pas, il ignore les filtres de dates passés aux outils et le note dans la trace (visible dans les coulisses). L'erreur va dans le bon sens : une période non reconnue (« ce trimestre ») donne toute la période, une réponse plus large mais toujours citée. Taille estimée : une fonction, un filtre dans l'exécution des outils, des tests ; puis une mesure sur le scénario et des questions voisines avec et sans période (0,10 à 0,20 $).

## 2. Durée d'une chronologie : environ 40 à 60 secondes

**Constat (15 déc. 2026, mesuré sur la trace de `demander --json`, question du scénario).** Durée totale 58,6 s :

| Étape | Durée |
|---|---|
| 1er appel au modèle (choix de l'outil, 194 tokens écrits) | 2,2 s |
| Outil `timeline` (embedding de la requête, ChromaDB, 40 points) | 0,3 s |
| 2e appel au modèle (rédaction de la chronologie) | **56,0 s** |
| Vérification des citations, construction de la réponse | négligeable |

**Explication.** Ce n'est ni ChromaDB ni la machine : la recherche prend 0,3 s. Le temps est celui de la **génération** : le second appel écrit **16 904 tokens** de sortie, à environ 300 tokens par seconde. Un modèle écrit token par token ; le temps de réponse croît avec la longueur de ce qu'il écrit, pas avec la taille de ce qu'il lit (33 000 tokens lus, mis en cache, presque gratuits en temps). Pour 29 entrées, le modèle écrit, entrée par entrée, un titre, une phrase, l'identifiant du point et **le passage cité recopié mot pour mot** (jusqu'à 80 mots), le tout en JSON, plus sa réflexion (effort `low`). Le nombre d'appels varie aussi (2 à 4 : appel de complément quand il manque des points, essai correctif), d'où les écarts entre 38 et 60 s.

**Pistes**, de la plus simple à la plus lourde :
- **Afficher les entrées au fil de l'eau** : la durée ne change pas, l'attente perçue oui. Mais la vérification se fait sur la réponse entière ; il faudrait vérifier entrée par entrée.
- **Ne plus faire recopier le passage** : le modèle donnerait seulement l'identifiant du point et les premiers et derniers mots du passage ; le code retrouverait l'extrait dans le texte. Moins de tokens écrits, mais la vérification mot pour mot (ADR 0002) change de nature : à décider avec soin.
- **Pour les sujets à famille, le code construit les entrées** (intitulé et passage officiels, ce qu'il fait déjà en dernier recours) et le modèle n'écrit que la phrase de résumé de chacune.
- **Modèle plus rapide** : Sonnet 5.5 rédigeait les longues chronologies en 27 s au plus, mais coûte de 5 à 14 fois plus (dossier, 4.3).

## 3. Défauts déjà relevés, non corrigés

Repris des notes de séance (`Reprise.md`), pour les avoir au même endroit :

- **Coulisses** : les jetons **écrits** en cache (5 064 puis 33 405 pour la chronologie du 15 déc., facturés) n'apparaissent ni dans les totaux ni dans les étapes.
- **Interface** : la colonne Présentation s'est rouverte pendant un parcours scripté le 11 déc. (cause non cherchée).
- **Mobile** : ouverte depuis l'aperçu d'un lecteur de QR code, la page n'a pas chargé `app.js` (pistes : une ligne « ouvrez dans le navigateur » sous le QR code, un `<noscript>`) ; à 360 px, le compteur « 0 / 500 » passe sur deux lignes ; panneau Présentation, tiroir, Vérifier et refus pas encore testés sur mobile.
- **Interface** : mode sombre du design system non fait.

## 4. RGPD et AI Act : obligations non traitées en V0

**Constat (17 déc. 2026, en révisant la fiche AI Act et RGPD de `docs/presentation/revision_jury.html`).** Le dossier (3.5) traite la base légale (intérêt légitime), la finalité compatible (art. L3221-8), la minimisation, l'information avant envoi et la sécurité. Il ne dit rien des points suivants (vérifié par recherche dans `Dossier_projet.md` et `Presentation_jury.md`) :

- **les rôles** : le développeur est responsable du traitement, Anthropic est son sous-traitant ; aucun contrat de sous-traitance n'est cité ;
- **le transfert hors UE** : il est mentionné (questions et passages envoyés à un fournisseur américain), mais pas son mécanisme juridique (cadre de protection des données UE–États-Unis ou clauses contractuelles types : **non vérifié**) ;
- **les droits des personnes**, en particulier le droit d'opposition, que l'intérêt légitime ouvre : rien ne permet à une personne nommée dans un PV de le faire valoir ;
- **l'information des personnes nommées dans les PV** : les données ne sont pas collectées auprès d'elles ; l'exception pour effort disproportionné pourrait s'appliquer (**hypothèse**, à faire confirmer) ;
- **la durée de conservation** du corpus local et de l'index ;
- **l'analyse d'impact** : l'effet d'agrégation est le genre de risque qui la justifierait avant une vraie mise en ligne.

Côté **AI Act** (recherche du 17 déc. 2026 dans les pages de la Commission : FAQ sur l'article 50, calendrier et annexe III de l'AI Act Service Desk) : l'article 50 s'applique depuis le 2 août 2026, non reporté par l'omnibus, et l'obligation d'informer (50.1) revient bien au fournisseur du système ; la mention sous le champ de question y répond. **Question ouverte** : l'article 50.2 impose aux fournisseurs de systèmes qui génèrent du texte de le marquer dans un format lisible par une machine. Aucune source consultée ne dit si un chatbot construit sur l'API d'un modèle tiers porte lui-même cette obligation ou si le marquage du fournisseur du modèle suffit ; les lignes directrices et le code de bonnes pratiques de la Commission sur la transparence restent à lire.

Les points RGPD viennent de la connaissance de Claude, pas d'une source consultée ; ils restent à valider par un juriste, comme le reste de l'analyse.

**Pistes.** Avant toute mise en ligne publique : faire relire l'analyse par un juriste ; documenter les rôles et le mécanisme de transfert à partir des conditions d'Anthropic ; fixer une durée de conservation et une resynchronisation du corpus (qui reprendrait aussi les masquages faits après coup par les communes, `Cadrage_V0.md` §6) ; prévoir une adresse de contact pour l'opposition et l'effacement ; mener l'analyse d'impact ; trancher l'article 50.2 à la lecture des lignes directrices.

## 5. Données personnelles dans la question : envoyées telles quelles à Anthropic

**Constat (18 déc. 2026, question d'un membre du jury).** La question du citoyen part chez Anthropic sans aucun nettoyage : s'il y écrit le nom, l'adresse ou la situation d'un particulier, ces données quittent la machine (et l'UE). C'était un choix de la V0 (ticket « Défenses contre l'injection », Q7) : pas de masquage, un avertissement sous le champ de question (`api/static/index.html`), rien de conservé dans le journal des coûts ni dans les logs, refus d'une question centrée sur un particulier. Ce refus ne change rien à l'envoi : il est décidé par le modèle, donc après réception. On **informe** le citoyen, on ne le **protège** pas de lui-même. Le jury a proposé un nettoyage local avant l'envoi ; Benj a reconnu la limite et proposé lui-même la correction.

**Précision technique.** Qwen3-Embedding ne peut pas faire ce nettoyage : un modèle d'embeddings produit des vecteurs, pas de texte. Il faut un autre composant local : reconnaissance d'entités nommées (spaCy avec un modèle français, ou Microsoft Presidio qui s'appuie dessus ; léger, sur processeur) ou un petit LLM génératif local (plus lourd ; la RAM du poste, 7 Go, est déjà prise en partie par Qwen3 et ChromaDB).

**Difficulté : quoi masquer.** Beaucoup de noms dans les questions sont légitimes : un élu dans sa fonction (cas R05 du jeu de test), une commune, une rue concernée par des travaux. Tout masquer casserait ces questions.

**Piste.** Le code nettoie avant l'appel au modèle, comme pour la commune (le code décide) :
- détecter les personnes, **sauf les élus connus** (liste tirée du corpus, déjà envisagée dans `Cadrage_V0.md` §6) ; garder communes et lieux ;
- **pseudonymisation réversible** (`[PERSONNE_1]`), rétablie par le code dans la réponse affichée ;
- la détection de la commune et la recherche restent faites en local sur la question d'origine ; seul ce qui part chez Anthropic est nettoyé (les fragments du corpus aussi, s'ils contiennent des particuliers non pseudonymisés par la commune) ;
- noter dans la trace ce qui a été masqué (types, pas les valeurs) ; mesurer le rappel sur des questions avec et sans données personnelles, et vérifier que les cas d'élus (R05) passent toujours.

Non vérifié : la qualité de la reconnaissance d'entités de spaCy sur des questions courtes et sans majuscules, telles que les citoyens les tapent.

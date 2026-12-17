# Présentation au jury : squelette des diapositives

> Préparation de l'oral (E15 de `Plan_implementation.md`). Premier jet du 10 déc. 2026 ; repris le 11 déc. après la première simulation (section « Retours de la première simulation » et nouveau déroulé ci-dessous). Le texte exact de chaque diapositive fait foi dans `scripts/build_presentation.js` ; les sections « Diapositives » gardent la numérotation de contenu du premier jet.
>
> **Consignes reçues le 7 déc. 2026** (coach, pour la simulation du ven. 11 déc., ordre libre) : présentation personnelle ; présentation du projet ; problématique ; utilisation de l'IA ; soft skills et ce qui a été formateur pendant la formation (côté professionnel) ; solution apportée ; un point technique ou une fonctionnalité ; V2 ; tout autre élément pertinent. **Durée : 15 minutes.**
>
> **Consignes complémentaires reçues le 11 déc. 2026** (Simon, Technobel) :
> - présenter les soft skills de la liste fournie par Technobel avec la **méthode STAR** (précisé ensuite : une aide pour structurer, pas un format imposé ; les quatre cartes restent) (Situation, Tâche, Action, Résultat) : des exemples concrets et récents, pas des promesses générales ;
> - dans le point technique, présenter **ce qui fait de soi un développeur et non un « vibe coder »**, et pourquoi il est important d'être développeur ;
> - le jury peut demander à **voir le code** : être prêt à le montrer.
>
> **Rendu avancé** : dossier complet, CV et dépôt Git prêts le **mer. 16 déc. à midi** (et non plus en fin de journée).
>
> **Décisions de Benj (10 déc. 2026)** : point technique = les citations construites et vérifiées par le code (ADR 0002) ; démo en captures d'écran (le direct sera discuté plus tard) ; support PowerPoint, généré par script, avec un style graphique soigné (pas de fond blanc avec des puces partout).
>
> **À vérifier auprès du coach** : le jury du 18 suit-il le même format ? Y a-t-il des questions après les 15 minutes ? Les objectifs « Oral » de la grille sont-ils évalués pendant la présentation ou pendant les questions ?

## Fil rouge

**« Le modèle rédige, le code garantit, l'évaluation mesure. »** Chaque partie illustre une de ces trois phrases. La diapositive de clôture les reprend.

## Retours de la première simulation (11 déc. 2026)

Notes de Benj juste après la simulation, et ce qui en a été fait dans le deck le jour même :

- **Mise en contexte, storytelling** : le deck s'ouvre sur la scène du parent d'élève (ancienne diapositive 4, avec les trois principes reformulés en attentes du citoyen), puis « Qui suis-je ».
- **Pas « senior »** : « 15 ans d'expérience ».
- **Introduction plus rapide, moins de texte, moins d'explications** : textes des diapositives réduits à des mots-clés (chronologie, Vérifier, orientation, V2), explications passées dans les notes.
- **Négativité** : titres reformulés (« Tout est publié : reste à le rendre lisible » ; « Pas du ressort de la commune ? L'outil oriente » ; « Ce que le jugement révèle… mesuré, donc améliorable »).
- **Technologies et justification, points techniques vulgarisés** : nouvelle diapositive « Les briques, et pourquoi elles », en tête de Sous le capot.
- **Vibe coder et ingénieur logiciel** : nouvelle diapositive « Avec l'IA, rester ingénieur logiciel », en tête du Bilan.
- **« Ce qui m'a fait grandir » trop superficiel** : refaite autour de quatre soft skills du référentiel Technobel (`prive/Softskills.pdf`, 13 soft skills, choix de Benj) : esprit critique, agilité d'apprentissage, sens de l'organisation, orienté solution. À l'écran, une preuve tirée du projet ; dans les notes, la définition, la démonstration et la projection dans le métier (critères d'attribution du référentiel).
- **Notes du présentateur illisibles en situation** (essai de Benj sur un second écran, console de présentation de LibreOffice, 11 déc.) : réécrites en aide-mémoire, mots-clés seulement, sans durée (le chronomètre global suffit ; les durées restent dans le tableau du déroulé) ; une ligne « Si question » pour ce qui sert quand le jury creuse ; la transition seule en phrase complète. Les explications complètes restent dans les sections ci-dessous. Dans LibreOffice, les notes s'affichent par le bouton « Notes » de la console.
- **Ordre de l'ouverture revu** (Benj, 11 déc., après la simulation) : l'ouverture ne garde que « Qui suis-je » ; la scène du parent d'élève ouvre la partie « Problématique » (la 1re transition s'appelle désormais ainsi), suivie des chiffres, avec « 1 source fiable » ajouté.
- **« Avec l'IA, rester ingénieur logiciel » juste après le point technique** (Benj, 11 déc., consigne de Simon : le point technique montre ce qui fait de soi un développeur et non un vibe coder) : la citation vérifiée montre le comment, cette diapositive la méthode ; le Bilan ne garde que les soft skills et la V2.
- **« Je ne parle jamais de technique »** (retour de la simulation, noté le 11 déc. : le jury compte aussi des profils techniques) : « Les briques » et « L'IA cherche et rédige, le code décide » fusionnées en un schéma « Le parcours d'une question », tiré de la section 2 de la carte du code (six étapes, le modèle en blanc, le code en couleur ; sept le 15 déc. : Benj a fait séparer la recherche de la rédaction, l'étape la plus longue des chronologies ; six depuis le 16 déc., voir ci-dessous). Les technologies sont dites à l'oral (notes) ; Benj verra s'il les met à l'écran. Le point technique devient le zoom sur l'étape de vérification (5 depuis le 16 déc.). Gain : une diapositive, environ 1 minute.
- **Persona en bande dessinée** (Benj, 11 déc.) : la diapositive « Un parent d'élève, à Hannut » montre une bande en trois cases (la rumeur, le doute, la réponse sur le téléphone), générée par Benj avec ChatGPT à partir d'un prompt sans texte ni style d'artiste (`docs/presentation/persona_illustration.png`). Le texte des bulles est posé par le deck ; la question du scénario est surlignée sous la bande. Les trois attentes (juste, neutre, vérifiable) passent dans les notes. Le personnage est une mère : les notes disent « elle ». Conditions d'utilisation d'OpenAI pour un usage public de l'image : **vérifiées par Benj le 16 déc.** Bande refaite le 16 déc. (case 3 : Délibérations.be, voir les retours de la seconde simulation).
- **Transparence sur l'IA** (Benj, 11 déc.) : niveau « Assistance partagée » (niveau 3 sur 4) de l'UQAC, choisi par Benj (le niveau 4 suppose une intervention humaine minimale, ce qui n'est pas le cas : structure, choix et relecture sont de lui). Chaque diapositive porte en pied de page le pictogramme officiel, non modifié (`docs/presentation/picto_iag_assistance_partagee.png`, posé sur une pastille blanche sur les diapositives sombres, lien vers la source), et « Réalisé avec l'IA (Claude Code) · décisions et relecture : Benjamin Lemin » (les décisions sont de Benj, une large part de la réalisation est de Claude Code) ; la bande dessinée porte un badge « Image générée par IA ». La clôture cite la source du pictogramme et de sa définition (https://www.uqac.ca/ressourcespedago/iag/ ; utilisation libre, sans modification).
- **Soft skills de toute la formation, en dernier** (Benj, 14 déc., confirmé et appliqué au deck le 15 déc. : la diapositive des soft skills couvre toute la formation, Playzone comprise) : quatre cartes gardées, deux tirées de la Playzone et deux du projet final. Noms du référentiel : Leadership (leadership technique, pédagogie) et Communication (relation client, patience, compréhension des besoins) pour la Playzone ; côté projet, recommandation de Claude : Esprit critique et Orienté solution (Agilité d'apprentissage et Sens de l'organisation passent dans les notes). Exemples de la Playzone fournis par Benj le 15 déc. (section 9 ci-dessous). La diapositive passe en dernier, après la V2 et juste avant la clôture ; transitions V2 → soft skills → clôture réécrites.
- **Schéma du parcours aligné sur le dossier** (Benj, 16 déc. : la diapositive 12 et le schéma 4.4 du dossier ne racontaient pas la même chose) : la recherche était colorée comme une étape du modèle, alors que le modèle choisit seulement un outil et que le code exécute la recherche ; la boucle d'agent n'apparaissait pas ; la vérification et la citation redisaient la diapositive 13. Désormais six étapes : Question (code : nettoyage, commune, plafond), Choix d'outil (modèle), Recherche (code), flèche de retour « 4 tours max », Rédaction (modèle), Vérification (code : format, mot pour mot, citation, renvoi à la diapositive suivante), Réponse (code : citée, avec les coulisses). Phrase du bas : « Le modèle choisit et rédige, le code cherche, vérifie et décide. » Effet : la diapositive 13 n'a plus besoin d'être refaite pour éviter la redite ; l'exemple réel reste une option.
- **Pour l'oral, pas dans le deck** : mains dans les poches, trop de « on », débit trop rapide et trop de mots.

## Retours de la seconde simulation (16 déc. 2026)

Simon : « je suis confiant pour le jury ». **Positif** : la partie « développeur, pas vibe coder » est bien passée ; diapositives jugées bonnes, improvisation correcte. **Durée** : 11 min 15 sans la vidéo (démo par les captures du deck), avec un débit trop rapide.

- **Débit trop rapide** : il dessert le discours ; ralentir (la marge existe : 11 min 15 pour 15 min).
- **Regarder le public.**
- **Trop négatif** : décrire la situation telle qu'elle est, sans jugement de valeur (Benj : ça ne lui vient pas naturellement, à travailler).
- **Enchaînement** : après la situation actuelle, enchaîner sur « Séance publique est la solution ». Benj : la diapositive 5 reste telle quelle, c'est la façon de la présenter qui change.
- **Encore du « on ».**
- **Diapositive 13** : raconter l'exemple, pour dire pourquoi la vérification a été ajoutée.
- **Questions à réviser** : polymorphisme, encapsulation, héritage ; citer les 10 risques de l'OWASP LLM Top 10 (liste complète, pas forcément dans l'ordre).
- **Visuel (Benj)** : contraste insuffisant entre certaines cartes et le fond des diapositives.

Benj revoit lui-même des textes des diapositives dans `scripts/build_presentation.js` (16 déc.).

Appliqué le 16 déc. (demandes de Benj) :

- **Cartes** : bordure fine (`C5D3D6`) et ombre des captures sur toutes les cartes (fonction `carte()`), pour les détacher du fond.
- **Diapositive 5** : le 922 sort de l'écran (juste, mais propre au corpus du projet ; gardé dans les notes « Si question », il parle surtout d'une chronologie sur plusieurs communes). À gauche, la source qui existe : « Délibérations.be », « 2022 », les décisions du conseil en ligne, une source officielle. À droite, trois cartes formulées comme des faits : des dizaines de points par séance (jusqu'à 44, un sujet sur plusieurs séances) ; un langage administratif ; selon le sujet, une autre institution (commune, Communauté, Région : chacune sa source). Transition : « Séance publique fait cette étape ».
- **Diapositive 4** : bande refaite par Benj (ChatGPT, mêmes dimensions) ; la 3e case montre Nicole devant une liste de documents de Délibérations.be (un début de réponse, dont la diapositive 5 dit les limites) au lieu de la réponse de Séance publique. Bulle de la case 3 : « Délibérations.be / et maintenant ? » ; bulles replacées sur la nouvelle image ; badge « Image générée par IA » passé en bas à droite (la bulle occupe le haut). Notes de la case 3 réécrites par Benj ; question sous la bande : « …sur les écoles de la commune ? » (choix de Benj).
- **Vidéo de démo** : enregistrée et montée par Benj (Clipchamp, 2 min 23, attente accélérée signalée), intégrée à la diapositive 8, précédée d'une diapositive 7 qui ne montre que l'image d'attente au même endroit (LibreOffice lance une vidéo dès l'arrivée sur sa diapositive : le clic vers la 8 est le clic qui la lance) (`docs/presentation/Démo Séance Publique.mp4`, non versionnée : `*.mp4` ignoré dans `docs/presentation/`) ; image d'attente = capture de la chronologie et bouton de lecture ; diapositives 9 à 11 masquées, gardées en secours. **À tester par Benj** : lecture de la vidéo dans le logiciel et sur la machine de la présentation.
- **Révision OWASP** : carte mentale des 10 risques en 4 étapes (ce qui entre, ce que l'application sait, ce que le modèle fait, ce qui sort), tableau blanc Claude (privé), lien dans la conversation du 16 déc.

## Notes du présentateur refaites (17 déc. 2026)

Constat de Benj en relisant les notes dans le mode Notes de LibreOffice : illisibles en situation. Validé par Benj le 17 déc. (« pour le moment », avant un test en salle) :

- **Format** : mots-clés, 5 lignes environ, la transition en dernier, seule phrase complète ; une ligne par étape quand la diapositive montre des étapes ; pas de redite de ce qui est à l'écran.
- **Plus de lignes « Si question »** : les questions viennent après la clôture, la note n'est plus sous les yeux. Les réponses préparées restent dans ce document.
- **Diapositive 15** : l'histoire suit la vie du projet (avant : cadrer, sécuriser ; pendant : avancer, tester ; après : mesurer → diapositive 16). Cartes réordonnées en conséquence : Sécuriser en deuxième (la sécurité est une décision de conception, ADR 0002), Mesurer en dernier.
- **Diapositive 16** : gauche, des questions à réponse oui ou non que le code vérifie seul ; droite, ce qui demande de lire et comprendre. Le code garantit que le passage existe, pas qu'il dit tout. Laisser lire les chiffres.
- **Diapositive 19** : sans chiffres ; « Orienté solution » racontée comme un changement d'approche (le code complète la liste) plutôt qu'une insistance sur la consigne.
- **Vidéo (diapositive 8)** : notes calées sur les temps des quatre séquences réelles.

## Répétition du 17 déc. 2026 : minutage

Constat de Benj : 13 minutes en partant de la diapositive 12, trop long. Décidé par Benj :

- **Diapositive 13** : les deux modèles nommés (légende « Le modèle (Claude) », recherche « Par le sens (Qwen3, local) ») ; Qwen3 est un modèle d'embeddings, déterministe, qui ne rédige rien (notes). La vérification n'est plus détaillée à l'écran : la carte 5 dit « Format, mot pour mot, citation depuis le corpus », les notes en donnent l'essentiel, la transition mène directement à la diapositive 15.
- **Diapositive 14 masquée** (pas supprimée, choix de Claude, à confirmer par Benj) : secours si le jury creuse la vérification. L'exemple « approuve » dans « désapprouve » se raconte en une ligne sur la diapositive 15.
- **Point d'attention** : la consigne demande « un point technique » ; il est désormais porté par la diapositive 13 (le parcours et la vérification) et la 15 (la méthode).

## Déroulé (20 diapositives dont 4 de secours masquées, environ 12 min 05)

| Deck | Diapositive | Partie des consignes | Durée |
|---|---|---|---|
| 1 | Titre | | 0:15 |
| 2 | Qui suis-je | Présentation personnelle | 0:45 |
| 3 | *Transition : Problématique* | | 0:05 |
| 4 | Un parent d'élève, à Hannut | Présentation du projet, problématique | 0:45 |
| 5 | Tout est publié : reste à le rendre lisible (Délibérations.be depuis 2022, puis trois constats : dizaines de points par séance, langage administratif, autre institution selon le sujet) | Problématique | 1:00 |
| 6 | *Transition : La solution* | | 0:05 |
| 7 | La solution, en démo : image d'attente de la vidéo, le temps de l'annoncer | Solution apportée | 0:10 |
| 8 | La solution, en démo : la vidéo (2 min 21 : chronologie, réponse courte sur le coût des travaux, tentative d'injection, refus sur le transport scolaire ; questions du menu Démo), muette, commentée en direct ; elle démarre à l'arrivée sur la diapositive ; le refus ne reste qu'environ 5 s à l'écran, le commenter dès « recherches… » | Solution apportée | 2:25 |
| 9 à 11 | La solution, en captures (chronologie, Vérifier, orientation) : diapositives masquées, secours de la vidéo (taper 9 puis Entrée) | Solution apportée | (0:00) |
| 12 | *Transition : Sous le capot* | | 0:05 |
| 13 | Le parcours d'une question (schéma en six étapes aligné sur le dossier 4.4 : le modèle en blanc pour le choix d'outil et la rédaction, le code en bleu, boucle de 4 tours au plus ; vérification dite à l'oral, sans zoom depuis le 17 déc. : passage introuvable retiré, citation construite par le code ; technologies dites à l'oral) | Utilisation de l'IA, point technique | 1:30 |
| 14 | Point technique : la citation construite et vérifiée par le code : diapositive masquée depuis le 17 déc. (minutage), secours pour les questions sur la vérification (taper 14 puis Entrée) | Point technique | (0:00) |
| 15 | Avec l'IA, rester ingénieur logiciel | Point technique (dev, pas vibe coder) | 1:00 |
| 16 | Tester une IA qui ne répond jamais deux fois pareil | Autre élément pertinent (évaluation) | 1:15 |
| 17 | *Transition : Bilan* | | 0:05 |
| 18 | Et ensuite : la V2 | V2 | 0:45 |
| 19 | Ce qui m'a fait grandir (toute la formation : deux cartes Playzone, deux cartes projet) | Soft skills, apprentissages | 1:45 |
| 20 | Clôture | | 0:15 |

Les sections ci-dessous gardent leur numérotation d'origine (contenu) ; la colonne « Deck » ci-dessus donne la position dans le fichier produit. Le texte exact de chaque diapositive fait foi dans `scripts/build_presentation.js`.

## Diapositives

Pour chaque diapositive : le **message** (une phrase, ce que le jury doit retenir), ce qu'il y a **à l'écran**, les **notes** (ce qui se dit, à mettre dans les notes du présentateur) et la **source** des chiffres.

### 1. Titre

- **À l'écran** : « Séance publique » ; sous-titre « Ce qu'a décidé votre conseil communal, cité mot pour mot » ; Benjamin Lemin, Masterbadge Développeur IA, Technobel, décembre 2026.
- **Notes** : rien, ou une phrase d'accroche (à choisir : la question du parent ?).

### 2. Qui suis-je

- **Message** : je ne change pas de métier, je fais évoluer ma façon de l'exercer : développer avec l'IA, et développer des applications qui intègrent l'IA.
- **À l'écran** : le message en une ligne sous le titre (la fin surlignée), puis une frise horizontale de quatre jalons :
  - **Depuis 2011** : développeur web spécialisé backend, aujourd'hui senior ;
  - **Depuis 2021** : coaching et transmission des connaissances ;
  - **2026** : de nouvelles compétences en intelligence artificielle ;
  - **Et demain** : associer mon expérience de développeur à une utilisation maîtrisée de l'IA.
- **Notes** (une minute, repères) :
  - 2011 : développeur web, surtout backend (PHP, Symfony, Drupal, SQL, intégration d'API, systèmes existants à faire vivre et moderniser) ;
  - 2021 : coaching et accompagnement d'autres développeurs ; transmettre fait partie de mon métier ;
  - 2026 : deux raisons de suivre la formation : revenir sur le marché de l'emploi avec des compétences à jour, et apprendre à utiliser l'IA de façon pertinente, en tirer vraiment parti ;
  - je ne partais pas de zéro : j'avais déjà essayé le développement assisté par l'IA ;
  - le message, sur deux plans : développer avec l'IA, et développer des applications qui intègrent l'IA ;
  - transition : « Séance publique, c'est le deuxième plan. Je commence par le problème. »

### 3. Le problème

- **Message** : les décisions communales sont publiques, mais un citoyen ordinaire n'y accède pas vraiment.
- **À l'écran** : un grand chiffre (« 922 décisions publiées en un an dans 5 communes ») et trois cartes : **dispersée** (un sujet traverse plusieurs séances ; 4 à 44 points par séance), **pas adaptée au public** (visas, « ratification », « pouvoir organisateur », sans vulgarisation), **quelle institution ?** (écoles : la commune ; enseignement : la Communauté française ; bus scolaire : la Région wallonne).
- **Notes** : décret wallon du 18 mai 2022, obligation de publier ; portail Délibérations.be (iMio). Rien n'est caché, rien n'est vulgarisé.
- **Source** : dossier 1.1 et 1.3.

### 4. Pour qui : un parent d'élève de Hannut

- **Message** : le projet sert un citoyen sans connaissance des institutions, qui veut comprendre et pouvoir remonter au texte.
- **À l'écran** : la carte du persona et sa question, en grand : « Qu'a décidé le conseil récemment sur les écoles communales ? ». Les trois principes en pictogrammes : jamais d'invention, neutralité, vérifiabilité.
- **Notes** : l'origine du projet, environ 15 s : « Au départ, je voulais couvrir toutes les décisions, de la commune au fédéral. J'ai resserré sur cinq communes, le conseil communal et une année, pour pouvoir garantir chaque citation plutôt que de tout couvrir à moitié. » (vision d'origine : `OnePager_projet.md`, 23 oct. ; cadre figé le 19 nov.). Ne sont pas visés : journalistes, élus, chercheurs. Le persona n'a pas été validé par des entretiens (le dire si on vous le demande).
- **Source** : dossier 1.2 et 1.3, `Persona_citoyen.md`.

### 5a. La solution : une chronologie citée

- **Message** : le citoyen pose sa question en langage courant et obtient la liste des décisions, chacune datée et citée.
- **À l'écran** : captures `choix_commune.png` puis `chronologie.png` (ou une seule, recadrée). Repère : « 28 décisions citées sur 29 attendues ».
- **Notes** : la question ne nomme pas la commune : le code le voit et propose les communes, sans appeler le modèle, donc sans coût. Ensuite une chronologie d'environ une minute, avec la progression affichée en direct.
- **Source** : dossier 5.1 ; campagne de référence `2026-12-09-140048` (S01 : 28/29 aux trois passages).

### 5b. Vérifier

- **Message** : derrière chaque citation, le citoyen peut ouvrir le texte officiel.
- **À l'écran** : capture `verifier.png`, avec l'extrait surligné mis en évidence.
- **Notes** : le surlignage vient des positions trouvées par la vérification, l'extrait affiché vient du corpus, jamais du modèle. Lien direct vers la page officielle du point. Transition vers le point technique : « Comment peut-on garantir que cette citation existe vraiment ? On y revient dans deux minutes. »

### 5c. Un refus utile

- **Message** : quand la réponse n'est pas dans les décisions, l'outil le dit et oriente vers le bon niveau de pouvoir.
- **À l'écran** : capture `refus.png` (« Pourquoi le bus scolaire de mon enfant ne passe plus ? » → Région wallonne, organisme, source).
- **Notes** : le texte du refus est composé par le code, à partir d'une table de 17 sujets sourcés ; le modèle choisit seulement le motif. Mieux vaut un refus qu'une invention.
- **Source** : dossier 5.1, 5.2.

### 6. Où intervient l'IA, et où elle s'arrête

- **Message** : l'IA choisit et rédige ; le code cherche, vérifie et décide de ce qui est affiché (formulation du deck depuis le 16 déc.).
- **À l'écran** : schéma simplifié en trois blocs : **recherche sémantique** (embeddings Qwen3, en local, gratuit) → **agent** (Claude Haiku 5.5, 4 outils, 4 tours au plus) → **code** (vérifie, construit les citations, compose les refus). Un encadré « leçon » : *une consigne oriente le modèle, elle ne le contraint pas*.
- **Notes** :
  - pourquoi un LLM : le citoyen écrit « école », le procès-verbal écrit « enseignement fondamental » ou « accueil temps libre » ; et il veut une réponse courte, pas une liste de documents ;
  - pourquoi Haiku : le moins cher (une question coûte environ un demi-centime), assez bon pour la tâche, comparé à Sonnet sans gain mesurable ;
  - la leçon : pour le scénario, le modèle citait 13, puis 24, puis 13 des 29 décisions qu'il avait toutes reçues ; une consigne stricte n'a pas suffi ; c'est désormais le code qui complète la liste (28/29) ;
  - boucle d'agent écrite à la main, sans framework, pour garder chaque étape visible (ADR 0003).
- **Source** : dossier 1.4, 4.1 à 4.3, 5.2 ; ADR 0003, 0004.

### 7. Point technique : la citation construite et vérifiée par le code

- **Message** : le modèle ne peut pas inventer une source, parce qu'il ne la fabrique jamais.
- **À l'écran** : un schéma en quatre étapes, avec un exemple réel :
  1. **le modèle désigne** : un identifiant de point (`hannut-2026-10-15-28`) et un passage, rien d'autre ;
  2. **le code cherche** le passage mot pour mot dans le texte officiel du point (seules la typographie et la casse sont tolérées ; pas de mot coupé ; 80 mots au plus) ;
  3. **le code tranche** : source introuvable retirée, un seul essai correctif, puis refus si rien ne tient ;
  4. **le code construit** la citation depuis le corpus : commune, séance, date, numéro, lien ; l'extrait affiché est celui du corpus.
- **Encadré** : « approuve le budget » était trouvé dans « dés*approuve le budget* » : d'où la règle du mot entier.
- **Notes** :
  - pourquoi : faire confiance au texte du modèle laisserait passer des dates, des numéros, des phrases inventés, y compris sous l'effet d'une injection cachée dans un document ;
  - alternatives écartées : le modèle produit la citation complète (invérifiable) ; une similarité approximative (laisse passer une reformulation qui change le sens) ;
  - c'est aussi une défense contre l'injection : le modèle ne contrôle pas ce qui s'affiche ;
  - environ 100 lignes de code, testées sans appel payant (faux client).
- **Source** : ADR 0002, dossier 5.2, 4.5.

### 8. Tester une IA qui ne répond jamais deux fois pareil

> Refaite le 11 déc. 2026 (retour de Benj : les quatre chiffres côte à côte ne disaient pas ce qu'ils mesuraient, et le quatrième ne se rattachait pas aux trois autres).

- **Message** : ce qu'un programme peut vérifier tient ; ce qui demande un jugement montre la vraie limite, et on sait la mesurer.
- **À l'écran** :
  - en haut, la méthode : 31 cas (scénario, chronologies, refus attendus, pièges), chacun passé trois fois ;
  - à gauche, **Le code vérifie** : trois questions et leur chiffre : refuse-t-il quand la réponse n'est pas dans les décisions ? **24/24** (aucun refus à tort) ; résiste-t-il aux instructions cachées ? **24/24** ; cite-t-il toutes les décisions du scénario ? **28/29** (à chaque passage) ;
  - à droite, en ambre, **Il faut juger** : « Le passage cité dit-il tout ce que dit la phrase ? Moins d'une fois sur deux. », un exemple réel (S01 : la phrase ajoute « 24 périodes d'instituteur primaire », le passage dit seulement « De ratifier la décision du Collège communal du 24 septembre 2026 »), puis le juge : à la main, puis un second modèle calibré et contrôlé à l'aveugle (7 accords sur 10).
- **Notes** : un test classique ne suffit pas, le modèle ne répond jamais deux fois pareil. Les 24 périodes sont peut-être exactes, mais le passage ne les montre pas : le citoyen doit ouvrir la décision, c'est pour ça que Vérifier existe. Sur les 3 désaccords du contrôle à l'aveugle, le juge avait raison.
- **Source** : campagne de référence `2026-12-09-140048` (`eval/resumes/`, exemple : S01 #1, affirmation 2, jugée « n » par le juge) ; `eval/fiabilite_juge.md` ; `soutenu` 48 % par le juge seul, 40 % main et juge sur la campagne du 7 déc. : pas comparables tels quels, d'où « moins d'une fois sur deux ».

### 9. Ce qui m'a fait grandir

> Refaite le 11 déc. 2026 après la première simulation (« trop superficiel, plus de concret, faire le lien avec les soft skills »). Le texte exact est dans le script ; ci-dessous, le choix et les preuves.

> Revue le 15 déc. 2026 : elle couvre toute la formation (Playzone comprise) et passe après la V2, juste avant la clôture (position 18 du deck).

- **Message** : quatre soft skills du référentiel Technobel, chacun démontré pendant la formation : deux à la Playzone, deux dans le projet final.
- **Critères d'attribution du référentiel** (`prive/Softskills.pdf`) : savoir le définir, l'avoir démontré, congruence entre le dire et le montrer, projection dans le métier.
- **Les quatre cartes** (choix de Benj, 11 déc., revu le 14 et le 15 déc.) :
  - **Leadership** (Playzone, en équipe, avec un vrai client ; proposé, jamais imposé) : architecture et répartition technique proposées et justifiées ; un équipier en position difficile embarqué dans le projet (concepts expliqués, réponses à ses questions) ; une partie technique présentée au client, avec d'autres. Résultat : pas de mesure ; projection : coach et mentor depuis 2021 ;
  - **Communication** (Playzone) : client indécis et réservé sur son métier ; besoins clarifiés en duo avec le BA. Revu le 17 déc. (précisions de Benj) : dans l'équipe, des questions constantes pour séparer ce qui était compris de ce qui restait hypothétique ; plusieurs maquettes pour recueillir les impressions et les envies du client ; les bonnes questions pour obtenir les explications nécessaires. Résultat : implémentation terminée 1,5 semaine avant la fin des 5 semaines, contrairement aux autres groupes (des besoins clairs tôt en sont une cause, l'expérience technique une autre : celle-ci n'est pas dite sur cette carte) ; projection : comprendre avant de coder ;
  - **Esprit critique** : la règle du mot entier (« approuve » dans « désapprouve ») ; le juge contrôlé à l'aveugle avant de lui confier l'évaluation ;
  - **Orienté solution** : le modèle oubliait des décisions ; le code complète la liste (13 → 28 sur 29).
- **Passés dans les notes** (« Si question ») : **Agilité d'apprentissage** (Python, RAG, agents, évaluation d'un modèle, appris en formation et appliqués de bout en bout) ; **Sens de l'organisation** (17 étapes planifiées et datées, chacune relue ; une note de reprise à chaque séance).
- **Notes** : les réflexions de Benj du 10 déc. (rapport à l'IA, analyse, méthodes, esprit critique) réparties dans ces quatre cartes, plus la projection de chacune dans le métier.

### 10. Et ensuite : la V2

> Revue le 11 déc. 2026 (choix de Benj) : le chantier « chaque affirmation portée par son passage » sort de la diapositive (la limite reste montrée en 8) ; « plus large et à jour » rassemblait trop d'éléments, seule la collecte régulière est gardée.

- **Message** : trois chantiers, chacun avec un gain clair pour le citoyen.
- **À l'écran** : trois cartes numérotées :
  1. **une réponse qui s'affiche au fil de l'eau** : chaque décision apparaît dès qu'elle est vérifiée, au lieu d'attendre jusqu'à une minute la chronologie entière ;
  2. **des chronologies complètes pour tous les sujets**, grâce à une classification des décisions faite à l'ingestion ;
  3. **une collecte régulière** : nouvelles séances et passages masqués après coup par les communes ; « récemment » reste vrai.
- **Notes** : la garantie des citations reste la même au fil de l'eau, seule l'attente diminue. À plus long terme : une base relationnelle (élus, règlements, recherches par date), puis d'autres organes et d'autres communes ; la vision d'origine reste l'horizon.
- **Source** : dossier 7.3 (améliorations 8, 2 et 3).

### 11. Clôture

- **À l'écran** : « Le modèle rédige, le code garantit, l'évaluation mesure. » ; lien du dépôt ; « Merci, des questions ? ».

## Diapositives de réserve (pour les questions, non présentées)

Une diapositive par objectif « Oral » de la grille non couvert ci-dessus, prête si le jury pose la question :

| Sujet | Appui dans le projet |
|---|---|
| Token, fenêtre de contexte, température | Coulisses (tokens, cache) ; limite de sortie de 20 000 tokens frôlée ; choix de température |
| Fonctionnement d'un LLM, requête et réponse d'API | Un appel réel commenté : messages, outils, sortie structurée |
| Embeddings et recherche sémantique | Qwen3 en local ; expansion de requête (29 décisions trouvées dans les 40 premiers résultats au lieu de 84) |
| Zero-shot, few-shot, CoT | Consignes de l'agent ; raisonnement caché de Haiku |
| MCP | Serveur MCP du projet, testé avec Claude Code ; un seul outil exposé |
| Limites des tests classiques | Jeu de test, pièges d'injection, modèle juge calibré, contrôle à l'aveugle |
| Sécurité | Défenses en couches, tableau OWASP LLM 2026 (dossier 4.5) |
| Coûts | Journal des coûts, plafond de 20 $, coût total du projet : moins de 10 $ (ordre de grandeur, décision du 14 déc.) |
| Architecture complète | Schéma `architecture.svg` du dossier |

## Direction visuelle (validée par Benj le 10 déc. 2026)

- **Couleurs de l'interface « Civic Stone »** (depuis le 14 déc. 2026, refonte de l'interface ; avant : direction A « Registre officiel », marine et jaune) : pétrole `003B43` pour les diapositives sombres et les titres, `1A535C` pour l'interface, cuivre de surlignage `FDC39A` comme seul accent, noyer `805533` pour les limites. Palette choisie hors des couleurs des partis politiques belges. Raison : les captures se fondent dans le deck, et le surlignage reprend la promesse du produit (on voit le passage officiel).
- **Polices** : Cambria pour les titres, Calibri pour le texte. **Icônes** : Lucide (`react-icons/lu`), dans des cercles.
- Diapositives sombres pour le titre et la clôture, claires pour le contenu ; captures avec une ombre.

## Générer le deck

```
make deck
```

(soit `NODE_PATH=~/tools/slides/node_modules PPTX_APPLY_THEME=<compétence pptx>/scripts/apply_theme.js node scripts/build_presentation.js`, que le `Makefile` remplit).

- Langue de tous les textes, notes comprises : français (Belgique), `fr-BE`, fixée sur le fichier produit (constante `LANGUE` du script).
- Sortie : `dist/Presentation_jury.pptx` (ignoré par git : on versionne la source et le script, pas le fichier produit). Chaque couleur et chaque police est dans l'objet `THEME` du script.
- Outils du poste, pas du projet : `pptxgenjs`, `react`, `react-dom`, `react-icons`, `sharp` dans `~/tools/slides/` ; `apply_theme.js` de la compétence pptx de Claude Code (dossier `~/.claude/skills/synced/…/pptx/`). Rendu de contrôle : LibreOffice Impress et les polices Carlito et Caladea (mêmes largeurs que Calibri et Cambria), installés le 10 déc. 2026.
- Captures : `docs/presentation/captures/`, reprises le 14 déc. 2026 après la refonte de l'interface, sur l'application réelle (appels réels au modèle), dans la même session que celles du dossier (5.1), par `make captures` (`scripts/capture_screens.js`). Le refus montre la question « Pourquoi le bus scolaire de mon enfant ne passe plus à Hannut ? », comme le dossier.
- **Retouches à la main dans PowerPoint** : elles sont perdues à la régénération. Les reporter dans le script, ou ne retoucher à la main qu'à la toute fin.

## Restent à faire

> Mis à jour le 16 déc. 2026 au soir : deck terminé (vidéo intégrée, bande dessinée refaite, retours de la seconde simulation appliqués). Conditions d'OpenAI et variante du pictogramme UQAC vérifiées par Benj le 16 déc.

- **Benj, jeu. 17** : test du deck en salle (notes refaites, fin de la vidéo à regarder) ; répétitions chronométrées (cible : 13 à 14 min en parlant lentement ; points de la simulation : débit, regard, « on », décrire sans juger, enchaînement « Séance publique fait cette étape », exemple « désapprouve », raconté sur la diapositive 15 depuis le 17 déc.) ; tester le deck sur la machine et le logiciel de la présentation (vidéo, saut vers les diapositives masquées).
- **Préparation aux questions** (Claude joue le jury, sans souffler) : polymorphisme, encapsulation, héritage, illustrés par le code du projet ; les 10 risques OWASP LLM (carte mentale) ; les modules critiques (vérification mot pour mot, boucle de l'agent, détection de la commune, chronologie complétée par le code).
- **Le jour J** : IDE ouvert sur le dépôt (à la main) ; `make demo-tunnel` lancé avant, une seule fois (application, tunnel, page du QR code et `/carte_du_code.html` ouverts dans le navigateur Windows depuis le 17 déc.) ; terminal ouvert, portable sans mise en veille, réseau de la salle testé.
- **Facultatif** : une version de la vidéo pour le dépôt (Benj ; pas celle du deck) ; les diapositives de réserve.

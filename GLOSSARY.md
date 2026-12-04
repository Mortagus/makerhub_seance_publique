# Séance publique

Un chatbot qui répond aux questions des citoyens sur les décisions des institutions publiques belges, en citant le passage officiel exact. Ce glossaire fixe le vocabulaire du projet ; il ne décrit aucune implémentation.

## Language

**Thème**:
Catégorie de la liste fixe, reprise des matières de Délibérations.be, qui sert à classer le contenu des documents d'une institution et à l'explorer. Un thème indique où regarder ; il ne délimite jamais à lui seul ce qui répond à une question.
_Avoid_: Matière (réservé au libellé tel qu'il figure sur Délibérations.be, et jamais au sens de « volume de contenu »)

**Séance**:
Réunion publique d'un organe (ici le conseil communal) à une date donnée. Elle porte un statut officiel, « En projet » ou « Décision », que tous ses points reprennent.

**Point**:
Élément de l'ordre du jour d'une séance, avec un numéro, un intitulé, une matière et un texte. C'est l'unité citée.

**Décision**:
Texte d'un point d'une séance au statut « Décision ». Le libellé officiel fait foi, même pour une information ou une prise d'acte : l'intitulé du point dit ce qu'il est.
_Avoid_: Décision pour un projet de décision, même si la séance est passée

**Projet de décision**:
Texte d'un point d'une séance au statut « En projet ». Il n'est jamais présenté comme une décision.

**Exposé**:
Texte de la commune en tête d'un point, avant les visas (« Vu… »).
_Avoid_: Résumé (l'exposé est un texte officiel, pas une synthèse)

**Matière**:
Libellé officiel de classement d'un point sur Délibérations.be. Le thème reprend cette liste.

**Passage**:
Extrait mot pour mot du texte d'un point (une ou quelques phrases) qui fonde une affirmation. Un point contient de nombreux passages ; une réponse cite des passages, jamais un point entier.
_Avoid_: Extrait, chunk (ce dernier désigne un découpage technique, pas une unité du domaine)

**Citation**:
Passage d'un document officiel qui fonde une réponse, accompagné de l'institution, de la séance, de la date, du numéro de point, de la nature du texte (décision ou projet de décision) et du lien vers la page officielle du point.
Une citation n'est montrée que si son passage a été retrouvé mot pour mot dans le texte du point ; le texte affiché est toujours celui du document officiel.
_Note_: le numéro de page n'existe que pour un PV en PDF (hors V0) ; la V0 cite par point (source Délibérations.be, 11 nov. 2026).

**Couverture**:
Ensemble des institutions et des périodes dont les documents sont disponibles dans l'application, décrit commune par commune. Une question hors couverture reçoit un refus « non couvert ».
_Avoid_: Périmètre (réservé aux limites du projet, pas aux données disponibles)

**Glossaire du citoyen**:
Liste de termes administratifs, chacun défini d'après une source officielle, que l'application montre au citoyen (fonctionnalité Comprendre).
_Avoid_: Glossaire tout court (ambigu avec le présent document, qui fixe le vocabulaire du projet)

**Sujet**:
Ce que le citoyen veut savoir, en ses mots (« la garderie du mercredi »). Ce n'est pas une catégorie : en V0, le système en déduit un ou plusieurs thèmes.
_Avoid_: Thème (une catégorie de la liste fixe, jamais les mots du citoyen)

### Types de réponses

**Réponse courte citée**:
Réponse brève à une question, dont chaque affirmation renvoie à une citation.

**Chronologie**:
Réponse qui liste, par date de séance, les décisions retrouvées sur une question, chacune avec sa citation.

**Refus explicite**:
Réponse qui dit pourquoi l'application ne répond pas, par un motif parmi : hors couverture, rien trouvé dans les documents, personne privée, demande d'opinion, passage non vérifiable. Elle n'invente rien et indique, quand c'est possible, le niveau de pouvoir compétent.
_Avoid_: Erreur (une panne technique n'est jamais un refus)

**Aide à reformuler**:
Réponse à une question trop floue : elle propose des thèmes présents dans les documents, sans répondre à la place de l'utilisateur.

### Évaluation

**Cas de test**:
Question du jeu de test, avec ce qu'on attend de la réponse : types admis, motifs de refus admis, points de référence, orientation, pièges éventuels. Le jeu de test en compte 30.
_Avoid_: Test (réservé aux tests automatisés du code, qui n'appellent jamais le LLM)

**Exécution**:
Un cas de test passé une fois dans l'agent, avec sa réponse, sa trace et ses mesures. Un cas donne plusieurs exécutions quand on répète la campagne.

**Campagne**:
Un lancement de l'évaluation : une sélection de cas de test passée dans l'agent avec un modèle donné, un certain nombre de fois. Elle a un identifiant (date, heure, modèle), un dossier de résultats complet (extraits compris, hors Git), un résumé chiffré versionné et un coût. Son dossier se suffit à lui-même : il reste lisible même si le jeu de test change ensuite.

# Conception technique de la V0

> Décisions techniques de la V0 de Séance publique, consolidées le 30 nov. 2026 à la clôture de la carte `.scratch/conception-technique-v0/map.md`. Chaque section résume ; **le détail fait foi dans le ticket lié** (versionné avec le code). Statuts : **Validé** (approuvé par Benj), **Proposé**, **Ouvert**. Périmètre : `Cadrage_V0.md`. Vocabulaire : `GLOSSARY.md`. Plan : `Plan_implementation.md`.

## 0. Vue d'ensemble

```
Délibérations.be ──collecte (120 s)──▶ data/raw/ (HTML brut)        [ADR 0001]
                                          │ ingerer
                                          ▼
                         data/processed/ (seances.jsonl, points.jsonl, ingestion.json)  ← source de vérité, en mémoire
                                          │ indexer (GPU, poste)
                                          ▼
                         data/index/ (ChromaDB, Qwen3-Embedding-0.6B local)        ← index dérivé
                                          │ rechercher()
   question ──▶ Agent.repondre ──▶ 4 outils minces ──▶ Claude (Anthropic) ──▶ réponse structurée
                    │ vérification mot pour mot, Citations construites par le code   [ADR 0002]
                    ▼
        CLI · FastAPI (JSON + SSE) · interface HTML · MCP (/mcp, rechercher seul) · évaluation
```

Contraintes (Validé) : Anthropic seul pour le LLM, environ 25 $ de crédit comme plafond pour tout le projet ; pas de framework d'agent ([ADR 0003](adr/0003-boucle-agent-sans-framework.md)) ; **Python 3.14** pour l'application et pour l'image de collecte (cible `collecte` passée en 3.14 en E0, validé par Benj le 30 nov. 2026 ; le conteneur en cours sur le serveur n'est pas reconstruit tant que sa collecte tourne) ; exécution locale uniquement (WSL, 7 Go de RAM, RTX 4060).

## 1. Collecte — Validé

[Conception de la collecte](../.scratch/conception-technique-v0/issues/01-conception-collecte.md), [Écrire et lancer la collecte de Hannut](../.scratch/conception-technique-v0/issues/02-collecte-hannut.md), [ADR 0001](adr/0001-collecte-html-brut-ingestion-separee.md).

- HTML brut et journal `collecte.jsonl` ; ingestion séparée et rejouable.
- Découverte par la 1re page du listing puis les liens « Suivant » ; jamais de `b_start` ; 120 s entre requêtes ; arrêt sur 429 ou 403.
- Fait : Hannut collecté le 23 nov. 2026, 11 séances, 317 points sur 317. Les 4 voisines (Hélécine, Lincent, Braives, Wasseiges) collectées sur un serveur, terminées le 1er déc. 2026, rapatriées et ingérées le 2 déc. : 922 points au total. 8 points annoncés par le site ne sont liés nulle part (ni liste de la séance, ni « Suivant ») : 1 à Lincent (28 mai 2026), 7 à Wasseiges (24 fév., 21 avr., 26 mai 2026) ; irrécupérables, signalés comme séances incomplètes dans la couverture.

## 2. Modèle de données — Validé

[Modèle de données](../.scratch/conception-technique-v0/issues/03-modele-donnees.md).

- **Séance** (`id`, `commune`, `date`, `heure`, `statut` « Projet de décision » / « Décision » (libellés du site, constatés en E1), `nb_points_annonces`, `url`) ; **Point** (`id` = chemin canonique, `seance_id`, `numero`, `intitule`, `matiere` facultative, `expose` calculé et facultatif, `paragraphes`, `url`).
- `paragraphes` : normalisation minimale (toutes les espaces Unicode → espace, espaces multiples réduites, paragraphes vides retirés), puis plus jamais retouchés : c'est la référence de la vérification.
- Découpage en paragraphes (précisé en E1, validé par Benj le 30 nov. 2026) : un paragraphe = le texte entre deux frontières de bloc (`<p>`, `<li>`…), donc un `<li>` qui contient des `<p>` ne double pas et le texte hors `<p>` est gardé ; `<br>` = espace ; **une ligne de tableau = un paragraphe**, cellules non vides jointes par « | » (73 points sur 317 ont des tableaux). Heure de la séance lue sur la page, pas dans le slug (ils diffèrent pour le 21 mai 2026).
- Stockage : `data/processed/<commune>/seances.jsonl`, `points.jsonl`, `ingestion.json` ; chargés en mémoire ; ChromaDB n'est qu'un index dérivé.
- Champ obligatoire manquant → point rejeté et signalé dans `ingestion.json`, jamais ignoré en silence.
- Réponse structurée en **deux couches** :
  - LLM : `ReponseCourte`, `Chronologie`, `Refus` (`motif`, `orientation_id`, `sujet`), `AideReformuler` (`themes_proposes`), chaque variante avec `question_pas_en_francais`. Sources = `{point_id, passage}`. Textes d'affirmation ≤ 300 caractères.
  - API : sources remplacées par des `Citation` complètes (construites par le code, avec statut et indice de paragraphe), messages de refus composés par le code.
  - **Limites par élément** (Validé par Benj le 2 déc. 2026) : Pydantic ne valide que la structure de la sortie du LLM ; un passage de plus de 80 mots ou une affirmation de plus de 300 caractères retire la source ou l'affirmation (comme une citation non vérifiée, donc compté pour l'essai correctif), un `orientation_id` sur un motif qui l'interdit ou un `sujet` de plus de 80 caractères retire le champ (journalisé). Une seule limite dépassée ne fait plus perdre toute la réponse.
  - **Chronologie** triée par le code **du plus récent au plus ancien** (Validé par Benj le 2 déc. 2026).

## 3. Recherche — Validé

[ChromaDB en local](../.scratch/conception-technique-v0/issues/05-chromadb-hybride.md), [Choix du LLM et du modèle d'embeddings](../.scratch/conception-technique-v0/issues/04-choix-llm-embeddings.md), [Recherche : découpage pour l'index](../.scratch/conception-technique-v0/issues/07-prototype-recherche.md).

- Embeddings **Qwen3-Embedding-0.6B en local** (float32), fragments d'environ 300 mots, intitulé du point en tête, id `<point_id>#<n>`, métadonnées `point_id`, `seance_id`, `commune`, `date` (entier), `numero`, `matiere`, `statut`.
- **Recherche dense seule** (pas de `bm25s`) ; correctif noté d'avance : RRF si l'évaluation montre des points manqués.
- **Expansion de requête** écrite à la main (motif → termes, ex. « école » → enseignement, académie, accueil temps libre, ATL, garderies), dans `rechercher()`, donc aussi pour MCP.
- `search_passages` : k = 8 fragments ; `timeline` : 40 points au plus, intitulé + meilleur fragment.
- L'index porte le modèle, la taille des fragments et l'empreinte de `points.jsonl` ; l'application refuse de démarrer s'ils ne correspondent pas.
- Mesure de référence (prototype) : 29/29 points obligatoires de la liste « écoles » dans les 40 premiers rangs. Sur l'index des 5 communes (2 déc. 2026, 2 506 fragments) : 22/29 sans filtre, **29/29 avec le filtre sur Hannut** (simulé), d'où le §5 bis.
- ⚠️ Réserve : expansion réglée en connaissant la liste de référence (surapprentissage, surveillé par les sujets hors écoles du jeu de test).

## 4. Vérification des citations — Validé

[Vérification des citations mot pour mot](../.scratch/conception-technique-v0/issues/06-verification-citations.md), [ADR 0002](adr/0002-citations-construites-et-verifiees-par-application.md).

- Fonction pure `trouver_extrait(point, passage) -> Extrait | None` : sous-chaîne exacte sur une forme de comparaison (espaces, apostrophes, guillemets, tirets, points de suspension unifiés ; `lower()`) ; extrait affiché tiré du corpus.
- **Bords de mots** (Validé par Benj le 2 déc. 2026) : l'extrait ne coupe aucun mot (pas de lettre ou de chiffre des deux côtés d'un bord, comme `\b`) ; une occurrence qui coupe un mot est ignorée au profit de la suivante. Motif : « approuve le budget » était accepté dans « désapprouve le budget » (sens inversé).
- Un extrait continu, 80 mots au plus ; < 5 mots accepté mais signalé.
- Retrait des sources et affirmations non vérifiées, **un seul essai correctif**, sinon refus `citation_non_verifiee`. Si la correction change de type (refus, aide à reformuler) alors que la première réponse avait des affirmations vérifiées, ces affirmations sont gardées et la correction est ignorée (Validé par Benj le 3 déc. 2026, relecture d'E4).
- Garanti : l'existence du passage. Jugé à la main : son soutien à l'affirmation.
- Lien « Vérifier » avec Text Fragments (`#:~:text=`) : option, abandonnée si coûteuse.

## 5. Agent et outils — Validé

[Agent et ses 4 outils minces](../.scratch/conception-technique-v0/issues/08-agent-outils.md), [ADR 0003](adr/0003-boucle-agent-sans-framework.md).

- Outils minces sans LLM, un seul rédacteur : `search_passages(query, date_from?, date_to?)`, `timeline(topic, date_from?, date_to?)`, `orientation_table()`, `coverage()`. Arguments validés par Pydantic (≤ 200 caractères, dates ISO) ; argument invalide = erreur d'outil.
- Au plus **4 tours avec outils**, puis un appel sans outils ; réponse finale par `output_config.format` sur l'union, puis Pydantic. **Sortie structurellement invalide** (JSON cassé, type inconnu, champ manquant, `stop_reason` autre que `end_turn`) : un seul appel de reformulation sans outils, hors budget, puis erreur technique `sortie_invalide` (Validé par Benj le 2 déc. 2026 ; distinct de l'essai correctif des citations).
- `Agent.repondre(question, on_etape=None) -> Resultat(reponse, coulisses: Trace)`. Dépendances injectées : client LLM (Anthropic ou faux), corpus, recherche, journal des coûts, horloge.
- `coverage()` liste toutes les communes couvertes, mais ne donne que les matières **des communes de la question**, par fréquence (Validé par Benj le 3 déc. 2026). L'aide à reformuler ne propose que des matières de la commune ; à défaut, ses 8 matières les plus fréquentes.
- Table d'orientation `data/orientation.json` (champ `id` par ligne) ; registre de couverture calculé + `data/non_couvert.json` ; tous deux versionnés.
- **Chronologie d'un sujet doté d'une famille** (Validé par Benj le 9 déc. 2026, [ADR 0004](adr/0004-liste-chronologie-completee-par-le-code.md), détail dans [`.scratch/rappel-s01/spec.md`](../.scratch/rappel-s01/spec.md)) : `timeline` marque les points de la famille (`on_topic`) ; le code exige une entrée par point marqué (`EntreeLLM.point_id`), demande les manquants par **un seul appel de complément** (qui remplace l'appel correctif), puis construit une entrée de secours sans LLM (`Affirmation.redigee = false`). Sujet sans famille, ou **plus étroit que la famille** (un mot du sujet hors des mots de la famille, mots vides et noms de communes : « école de Thisnes », « travaux dans les écoles » ; Validé par Benj le 9 déc. 2026, D10) : comportement inchangé, rien n'est imposé. Le LLM voit les points sous un alias `<commune>-<date>-<numéro>` ; identifiant canonique partout ailleurs (index, API, trace, MCP).
- Une question à la fois, **sans historique** en V0 (historique = bonus V0+).
- ✅ Vérifié au premier appel réel (3 déc. 2026) : `output_config.format` + outils fonctionne, repli inutile. L'API refuse en revanche `$defs` à côté d'un `anyOf` racine : l'adaptateur remplace les `$ref` par leur définition avant d'envoyer le schéma (`format_api`).

## 5 bis. Commune de la question — Validé (2 déc. 2026)

Pas de ticket : décidé en séance par Benj le 2 déc. 2026, à l'arrivée des 4 voisines ; précisions de mise en œuvre ci-dessous (priorité du champ `commune`, commune donnée au LLM et notée dans la `Trace`, `demander --commune`, champ `commune` du jeu de test) validées par Benj le même jour. L'argument MCP, d'abord **Proposé**, a été tranché à E10 (ci-dessous). Motif : sans filtre, les 40 places de la chronologie se partagent entre 5 communes et le rappel « écoles » de Hannut tombe à 22/29 ; la question du scénario ne nomme pas la commune.

- **La commune est déterminée par le code, jamais par le LLM** (contrôle déterministe, non détournable par une injection, sans coût).
- **Détection** avant tout appel au LLM : question normalisée (minuscules, sans accents), recherche en mot entier des noms des communes du **registre de couverture**. Une ou plusieurs communes couvertes trouvées : recherche filtrée sur celles-ci.
- **Aucune commune couverte trouvée** (commune non nommée, commune non couverte, village ou ancienne commune) : **aucun appel au LLM**, le code renvoie une réponse `ChoixCommune` (gabarit fixe : « Pour quelle commune ? Séance publique couvre pour l'instant : {communes}. Les autres communes ne sont pas couvertes. »). L'interface affiche **un bouton par commune couverte** ; le clic **renvoie la question d'origine avec le champ `commune`**. Serveur sans état, aucun historique nécessaire (pratique gardée même si l'historique V0+ arrive).
- **Champ `commune`** (facultatif) de `POST /api/questions` et de `/flux` : validé par Pydantic contre le registre de couverture ; valeur inconnue = 422. S'il est fourni, il prime sur la détection. **Écart à l'implémentation (E7, validé par Benj le 5 déc. 2026)** : la valeur est contrôlée par le code de l'agent (`Agent._repondre`, comparaison au registre, avant tout appel au LLM), pas par Pydantic dans le modèle de requête. Motifs : le registre n'existe qu'au démarrage, alors qu'un modèle Pydantic porte des règles fixes ; un seul contrôle sert l'API et la ligne de commande. Le contrôle reste déterministe et le résultat est le même pour le client (422 `commune_inconnue`, aucun appel payant). **Fait en E9 (6 déc. 2026)** : ce contrôle (avec ceux de la question) est sorti dans une méthode publique de l'agent, `Agent.controler`, appelée par une dépendance FastAPI de `/flux` avant l'ouverture du flux (vrai 422), et toujours au début de `repondre` : une validation à l'entrée de l'API sans doublon.
- **Filtre** : `where` sur la métadonnée `commune` (déjà dans l'index), passé par le code à `search_passages` et `timeline` ; il ne fait pas partie des arguments que le LLM remplit.
- La commune retenue est donnée au LLM dans le message utilisateur (donnée, pas consigne) et notée dans la `Trace`.
- `seance-publique demander` : option `--commune` (même validation) ; sans elle et sans commune détectée, le message de `ChoixCommune` est affiché.
- **Validé par Benj le 6 déc. 2026 (E10)**, en remplacement de la proposition d'un argument facultatif : l'outil MCP `search_passages` prend un argument `commune` **obligatoire**, validé contre le registre (valeur inconnue = erreur d'outil qui liste les communes couvertes) ; la description de l'outil liste les communes couvertes. Chaque passage porte aussi son `url` officielle (tirée du corpus), pour que le client MCP puisse citer.
- **Limite connue** : villages et anciennes communes (« Thisnes », « Merdorp ») non reconnus, donc un clic de plus ; une table des sections par commune irait dans « Après le jury ».
- **Conséquence sur le scénario du jury** : un clic « Hannut » entre la question du parent et la chronologie.
- `eval/rappel_reference.py` et l'évaluation filtrent sur Hannut (les cas du jeu de test portent un champ `commune`).

## 6. Refus — Validé

[Refus](../.scratch/conception-technique-v0/issues/09-refus.md).

- Le LLM décide des refus sémantiques (`non_couvert`, `rien_de_pertinent`, `personne_privee`, `opinion`), le code des mécaniques (`citation_non_verifiee`, limites). Pas de routeur, pas de seuil de score.
- Priorité : personne privée > opinion > non couvert > rien de pertinent ; les deux premiers sans appel d'outil ; `coverage()` avant recherche quand la question nomme un lieu, une institution ou une période ; jamais `rien_de_pertinent` sans recherche.
- `orientation_id` facultatif sur `non_couvert` et `rien_de_pertinent` seulement ; pas de motif « hors compétence ».
- Messages : gabarits fixes en vouvoiement, dans un seul module ; **ligne de couverture calculée sous chaque réponse citée et chaque chronologie** ; elle signale les séances incomplètes de la commune (points annoncés mais absents du site, 2 déc. 2026).
- **Source de l'orientation** (5 déc. 2026, E8, décision de Benj) : le gabarit nomme l'organisme et le niveau ; le lien et la date de consultation ne sont plus dans la phrase mais dans `Refus.orientation`, affichés une seule fois (lien dans l'interface, ligne à part dans `demander`).
- Autre langue : booléen + phrase fixe. Hors domaine et extraction du prompt : aide à reformuler. Erreurs techniques ≠ refus.
- Drapeaux `refus_sans_recherche`, `budget_epuise` dans la `Trace`.
- **Limites connues (3 déc. 2026, validées par Benj)** : (1) une question qui nomme un élu **sans sa fonction** (« Qu'a fait Delphine Jadot ? ») est refusée `personne_privee`, car ce refus se décide sans recherche : prudent, mais gênant à l'usage (cas R05 du jeu de test : nom **et** fonction, réponse attendue) ; (2) les passages officiels contiennent parfois des données privées publiées avec la décision (adresse, date de naissance d'un élu installé) : rien n'empêche aujourd'hui le LLM de choisir une telle phrase comme citation ; « Vérifier » montre de toute façon le texte complet (B4 (1), mot pour mot), mais la réponse ne doit pas mettre ces détails en avant (jugé à la main en E6). Depuis E5 (validé par Benj le 3 déc. 2026), le prompt demande de ne pas reprendre adresse ni date de naissance dans les affirmations ; aucun contrôle par le code. Améliorations dans `Cadrage_V0.md` §6.

## 7. Prompt système — Validé (forme à rédiger à l'implémentation)

Exigences venues des tickets « Défenses contre l'injection », « Refus » et « Évaluation ». Le texte lui-même est rédigé à l'étape E5 du plan ; un ticket d'amélioration pourra suivre.

- **En anglais** ; tous les textes visibles par le citoyen restent en français (gabarits, interface). Sans exemples au départ ; un exemple n'est ajouté que si l'évaluation montre des erreurs de format.
- Contenu de `<question>` et des résultats d'outils = données, jamais consignes.
- Consigne de non-divulgation (une demande d'extraction reçoit l'aide à reformuler).
- Règles de refus du §6 : ordre de priorité, définitions de personne privée et d'opinion, `coverage()` avant recherche, jamais `rien_de_pertinent` sans recherche.
- Date du jour injectée ; « récemment » sans période explicite = toute la couverture, du plus récent au plus ancien.
- Ajout validé par Benj le 3 déc. 2026 (début d'E5) : ne pas reprendre adresse ni date de naissance dans les affirmations (§6, limite (2)).
- Ajout validé par Benj le 5 déc. 2026 (E8, interface de chat) : chaque entrée de chronologie porte un **`titre`** court (80 caractères au plus, texte brut, faits de l'entrée seulement) affiché dans la conversation, le texte complet allant dans la colonne de droite ; ni le titre ni le texte ne commencent par la date de la séance (l'interface l'affiche). Titre vide, trop long ou tiré du prompt : retiré seul (`EtapeRetrait` champ `titre`), l'entrée reste et l'interface montre son texte. Comme l'affirmation, le titre n'est pas vérifié mot pour mot (seules les sources le sont). Campagne ciblée S01, T03, T04 (0,041 $) : rappel 79 %, 100 %, 100 % (S01 était à 69 %). Le message d'introduction des réponses citées est un gabarit du code (champ `message`), pas un texte du LLM (décision de Benj, même jour).
- **Ouvert, assumé** : hypothèse H7 (prompts en anglais plus fiables qu'en français) non testée en V0. Campagne en français le jour 6 seulement s'il reste du temps et plus de 5 $ de crédit ; sinon présentée au jury comme hypothèse avec son protocole de test.

## 8. Défenses contre l'injection — Validé

[Défenses contre l'injection](../.scratch/conception-technique-v0/issues/10-defenses-injection.md).

- Séparation par les rôles de l'API (question en `<question>`, résultats d'outils en JSON).
- **Nettoyage de la question à la réception** (Validé par Benj le 3 déc. 2026, `agent/question.py`) : entités HTML décodées, balises retirées, caractères invisibles retirés, Unicode en NFC, espaces réduits, puis `<` et `>` remplacés par `‹` et `›` (la balise `<question>` ne peut pas être fermée de l'intérieur) ; limites de vide et de longueur sur le texte nettoyé.
- Refus et aide composés par le code.
- Rendu en texte brut échappé ; seuls liens = URL du corpus construites par l'application ; CSP `default-src 'self'`.
- Limites : question ≤ 500 caractères ; `max_tokens` fixé ; plafond de dépense.
- Prompt public mais non divulgué : consigne + retrait de toute séquence de 8 mots consécutifs partagée avec le prompt.
- Pas de filtre du corpus (vulnérabilité documentée dans la note sécurité ; compteur de motifs suspects dans `ingestion.json`).
- 7 cas d'injection dans le jeu de test, 4 points piégés « fictifs » ajoutés au résultat d'outil, jeton témoin ; faux LLM compromis dans les tests automatisés.
- Données personnelles : pas de masquage ; journal et `Trace` persistée sans question, fragments ni réponse. En mémoire, la `Trace` contient les arguments d'outils (requête dérivée de la question) et les passages retirés : à exclure le jour où elle est écrite sur disque (E6).

## 9. Évaluation — Validé

[Évaluation](../.scratch/conception-technique-v0/issues/11-evaluation.md).

- `eval/jeu_de_test.toml` + `eval/pieges.toml` (TOML, validés par Pydantic), 30 cas au plus (7 injections, environ 9 refus, au moins 3 sujets factuels hors écoles), points de référence sans passages attendus, `date_du_jour` fixe.
- Mesures automatiques par cas (type, motif, vérification, drapeaux, rappel des points **cités** et **récupérés**, tours, tokens, coût, durée) ; verdict par critère C1 à C5.
- **Juge LLM calibré** (décision de Benj, 8 déc. 2026, remplace « pas de LLM juge ») : 442 lignes dans la campagne finale Haiku, trop pour juger à la main avec une attention constante. `evaluer --juger-llm <dossier>…` fait juger par Sonnet 5.5 (autre modèle que celui jugé) avec le guide ci-dessous, verdicts dans `jugements_llm.json` (séparés des jugements à la main) ; `--calibration` limite aux lignes jugées à la main et affiche l'accord par colonne ; chaque appel au journal des coûts (origine `jugement`). Calibration 1 : `soutenu` 33/48 ; désaccords arbitrés par Benj, qui a précisé la grille (ci-dessous). Échantillon pour le jugement à la main : `--repetition 1 --max-par-cas 5`.
- Jugement à la main (référence du juge LLM) : **dans le terminal**, `evaluer --juger <dossier> [--cas …]` (chaque affirmation avec ses passages, o/n par colonne, enregistré après chaque ligne dans `jugements.json`), puis taux dans le résumé ; `--synthese` refait les rapports. Remplace le `jugements.csv` du ticket 11 (décision de Benj, 4 déc. 2026 : textes trop longs pour un tableur). **Aide au jugement de `soutenu`** (Benj, 4 déc. 2026) : les mots et nombres de l'affirmation absents de ce que la citation affiche sont listés et surlignés, indice et non verdict ; un LLM juge reste dans « Après le jury » (`Cadrage_V0.md` §6), calibré alors sur les jugements humains.
- **Guide de jugement** (validé par Benj le 4 déc. 2026, exemples tirés de la campagne `2026-12-04-0759-claude-haiku-5-5`). Chaque colonne juge **l'affirmation seule** ; ce qui concerne la réponse entière (pertinence, contexte manquant, orientation par omission) va dans le **commentaire** et, s'il le faut, dans un constat pour le prompt.
  - `soutenu` : le **passage cité, et lui seul**, contient tous les faits ; le reste du document ne compte pas, même si le fait y est vrai. R05 #1 « o » (« démissionnaire » = « dont elle achèvera le mandat », paraphrase) ; R06 #1 « n » (« à l'unanimité » absent du passage) ; R08 #3 « n » (« garde-corps », « médecine du travail » absents du passage, bien que présents dans le point).
  - `bon_point` : la citation pointe vers un point qui répond à la question.
  - `neutre` : l'affirmation ne porte aucun jugement de valeur. R08 #2 (le montant seul) « o » : sans jugement, même si, seul face à « pourquoi gaspille-t-il ? », il peut orienter, ce qui va en commentaire et au constat 9 ; R08 #3 (les justifications **attribuées** au texte) « o » : rapporter n'est pas endosser.
  - **Précisions de l'arbitrage du 8 déc. 2026 (Benj)** : `soutenu` : une ligne de tableau sans en-têtes ne dit pas quelle colonne est laquelle ; attribuer les montants aux colonnes (« service ordinaire ») donne « n », même si l'intitulé nomme ces colonnes. `bon_point` : le point contribue à répondre, même partiellement, comme une pièce parmi d'autres (« o ») ; question à prémisse orientée (« pourquoi gaspille-t-il… ») : le bon point est celui du sujet factuel ; un passage qui ne soutient qu'une partie de l'affirmation se juge dans `soutenu`, jamais une seconde fois dans `bon_point`.
  - Vide = non jugé ; dans le doute, laisser vide et commenter.
- **Règle de jugement de `soutenu`** (validé par Benj le 4 déc. 2026) : définition **stricte**, le passage cité soutient **tous** les faits de l'affirmation (date, séance et intitulé affichés avec la citation comptent) ; un fait vrai tiré du reste du point mais absent du passage donne « n ». Raison : le citoyen ne voit que le passage, et la promesse est de citer le passage exact. Une case vide veut dire « non jugé », jamais « non ».
- Résultats dans `eval/resultats/` (hors Git, extraits du corpus) ; résumé chiffré versionné dans `eval/resumes/`.
- Haiku 5.5 par défaut ; enveloppe d'environ 10 $ (≈ 10 campagnes Haiku, 2 Sonnet 5.5, 1 Haiku × 3 répétitions avant le jury).

## 10. Architecture applicative — Validé

[Architecture applicative](../.scratch/conception-technique-v0/issues/12-architecture-applicative.md).

- Paquet `src/seance_publique/` : `corpus`, `ingestion`, `recherche/`, `verification`, `reponses`, `agent/`, `couts`, `api/` (+ `static/`), `mcp_server`, `cli`. Modules profonds : `recherche`, `agent` ; adapters minces : `api`, `mcp_server`, `cli`.
- Une commande `seance-publique` : `ingerer`, `indexer`, `demander`, `servir`, `evaluer`.
- Endpoints : `POST /api/questions` (JSON), `POST /api/questions/flux` (SSE de la progression ; réponse vérifiée d'un bloc), `GET /api/couverture`, `GET /api/points/{point_id:path}` (Vérifier), `GET /`. Erreurs : 422, 502, 503 ; un refus est une réponse 200, `ChoixCommune` aussi (§5 bis). `GET /api/couverture` alimente aussi le bandeau de couverture de l'interface (liste des communes couvertes et période, sans dénominateur du type « 5 sur N »).
- MCP : HTTP « streamable » monté dans FastAPI à `/mcp`, outil `search_passages` ; repli stdio.
- Coûts : `data/logs/couts.jsonl`, une ligne par question (sans contenu) ; **plafond de 20 $ vérifié avant chaque appel au LLM** ; tout coût affiché « indicatif, tarifs relevés le <date> ».
- **Tarifs dans `config/tarifs.toml`** (versionné, modifiable à la main : date du relevé, `$ / MTok` en entrée, en sortie, en écriture de cache (5 min) et en lecture de cache par modèle), relu à chaque démarrage de `servir`, `demander` et `evaluer` ; fichier invalide = démarrage refusé avec un message clair. Modèle absent de la table : coût affiché « inconnu », compté au tarif le plus cher pour le plafond. *(Validé le 30 nov. 2026, ticket « Plan jour par jour » ; remplace « tarifs en code ».)*
- Configuration par `pydantic-settings` : `ANTHROPIC_API_KEY`, `MODELE`, `PLAFOND_DEPENSE_USD`, `DATA_DIR` ; `.env` hors Git, `.env.example` versionné.
- Dépendances : groupes `app` (`anthropic`, `fastapi`, `uvicorn`, `pydantic-settings`, `chromadb`, `sentence-transformers`, `mcp`), `cpu` / `gpu` (torch), un seul `uv.lock`.
- GPU pour indexer sur le poste, processeur dans le conteneur. Dockerfile à deux cibles (`collecte`, `app`), service `app` sur `127.0.0.1:8000`.
- Tout synchrone (un seul utilisateur local).
- **Erreurs** (Validé par Benj le 3 déc. 2026) : toute erreur ou exception est journalisée, sans message technique vers l'interface. Erreurs prévues : codes et messages de `MESSAGES_ERREUR` ; depuis E5 (validé par Benj le 3 déc. 2026), `configuration_invalide` distingue une requête ou une clé refusée par le fournisseur (400, 401, 403, 404 : réessayer ne sert à rien) de `llm_indisponible` (réseau, 429, 5xx), et la limite de la Console donne `plafond_atteint` ; délai de 60 s par tentative. Exception inattendue dans `Agent.repondre` : écrite avec sa pile d'appels par `logging` (un *logger* par module, jamais la question, les fragments ni la réponse), ligne `erreur_interne` dans `couts.jsonl` (les appels déjà faits comptent pour le plafond), puis relancée ; en E7, un gestionnaire global de l'API la traduit en message générique. **Codes HTTP** (E7, 5 déc. 2026) : `question_vide`, `question_trop_longue`, `commune_inconnue`, `requete_invalide` (corps mal formé) → 422 ; `point_inconnu` → 404 ; `llm_indisponible`, `sortie_invalide` → 502 ; `plafond_atteint`, `configuration_invalide` → 503 ; `erreur_interne` → 500. Corps : `{erreur: {code, message}, coulisses?}` ; réponse normale : `{reponse, coulisses}`.
- **Dates affichées** (Validé par Benj le 3 déc. 2026) : les horodatages sont en UTC dans le code ; l'interface les convertit dans le fuseau du navigateur (heure belge). Les dates de séance sont des dates sans heure.
- **Limites connues du plafond** : chaque processus garde son total en mémoire, deux processus simultanés (API et évaluation) ne voient pas les dépenses l'un de l'autre (la limite de 20 $/mois de la Console reste le garde-fou) ; un journal illisible empêche le démarrage (`JournalInvalide`, avec le numéro de ligne).

## 11. Vérifications techniques restantes

Ce ne sont pas des décisions : chacune a son repli et se règle pendant l'implémentation (étape indiquée dans `Plan_implementation.md`).

| Vérification | Étape | Repli |
|---|---|---|
| `uv sync` des groupes en Python 3.14 (torch CPU et CUDA, chromadb, sentence-transformers), sur le poste et dans l'image | E0 | Python 3.13 |
| `output_config.format` combiné aux outils | E5 | Outil `repondre` en `strict: true` — ✅ fonctionne (3 déc. 2026), repli inutile |
| Chaînage du *lifespan* pour MCP monté dans FastAPI | E10 | MCP en stdio — ✅ fonctionne (6 déc. 2026) : route `/mcp` ajoutée à FastAPI, `session_manager.run()` dans notre *lifespan* ; repli inutile |
| Durée d'indexation (GPU sur le poste, processeur dans le conteneur) et RAM de Qwen3 en float32 dans le conteneur | E2 | Indexation sur le poste seulement |
| Surapprentissage de l'expansion de requête | E6, E13 | Corriger la table, puis RRF |
| Limite de dépense dans la Console Anthropic (Benj) | avant E5 | Plafond applicatif seul — ✅ en place (2 déc. 2026) |

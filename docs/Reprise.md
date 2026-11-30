# Reprise du projet

> **Fichier de reprise unique du projet.** Mis à jour en fin de chaque séance, sur place : on ne crée pas d'autre document de suivi. Dernière mise à jour : 30 novembre 2026. Chaque point est **Ouvert** tant qu'il n'est pas tranché.

## Prochaine étape (à lire en premier)

**L'analyse fonctionnelle est close (19 nov. 2026) et le périmètre de la V0 est figé** : `Cadrage_V0.md` (à lire en premier), décisions détaillées dans `Analyse_fonctionnelle.md` §3 nonies (Q24 à Q43). Toute nouvelle idée va dans la liste « Après le jury » de `Cadrage_V0.md`.

**Carte de conception tracée le 19 nov. 2026** : `.scratch/conception-technique-v0/map.md` (13 tickets, frontière : « Conception de la collecte » à clore avant le 28 nov., « Modèle de données » ; deux recherches lancées sur des branches locales `research/choix-llm-embeddings` et `research/chromadb-hybride`). Reprendre avec `/wayfinder .scratch/conception-technique-v0/map.md`.

**23 nov. 2026 : ticket « Conception de la collecte » clos** (détail dans `.scratch/conception-technique-v0/issues/01-conception-collecte.md`, premier ADR : `docs/adr/0001-collecte-html-brut-ingestion-separee.md`). Tickets disponibles : **« Écrire et lancer la collecte de Hannut »** (prioritaire : essai sur la séance du 22 janv. 2026, environ 45 min, puis collecte complète d'environ 11 h lancée **au plus tard le 1er déc.**) et « Modèle de données » (peut avancer pendant la collecte). Contraintes nouvelles : Anthropic seul, environ 25 $ de crédit comme plafond ; pas de framework d'agent ; « Passage » ajouté au glossaire.

**23 nov. 2026 (suite) : script de collecte écrit, essai réussi** (ticket « Écrire et lancer la collecte de Hannut », **réclamé, pas encore clos**). Essai sur la séance du 22 janv. 2026 : 22 points sur 22, tout en HTTP 200. **Reste à faire par Benj : lancer la collecte complète** (10 autres séances, environ 305 requêtes, un peu plus de 10 h, donc deux nuits environ ; **au plus tard le 1er déc.**). ✅ Fait le 23 nov. (voir le bloc du 29 nov.). ⚠️ Les commandes de lancement de cette époque ne marchent plus (`--commune` est obligatoire depuis le 29 nov.) : voir le bloc « 29 nov. 2026 (suite) ».

**23 nov. 2026 (suite 2) : ticket « Modèle de données » clos** (détail dans `.scratch/conception-technique-v0/issues/03-modele-donnees.md`). Collecte complète lancée par Benj (en cours, séance 1 sur 11 à 10:45 UTC). Frontière suivante : « Vérification des citations mot pour mot » (débloquée). « Écrire et lancer la collecte de Hannut » reste réclamé jusqu'au bilan `done`.

**23 nov. 2026 (suite 3) : ticket « Vérification des citations mot pour mot » clos** (détail dans `.scratch/conception-technique-v0/issues/06-verification-citations.md`) : sous-chaîne exacte sur une forme de comparaison tolérante sur la typographie et la casse, extrait affiché toujours pris dans le corpus, un seul essai correctif, 5e motif de refus `citation_non_verifiee` ; règle ajoutée à **Citation** dans `GLOSSARY.md`. Frontière suivante : **« Agent et ses 4 outils minces »** (débloqué). ⚠️ **Collecte** : `bilan.json` signale deux séances incomplètes (19 nov. et 15 oct. 2026) sur une coupure DNS vers 11 h UTC ; le script continue les autres. ✅ Rattrapées le jour même par les passes de reprise du script (voir le bloc du 29 nov.).

**23 nov. 2026 (suite 4) : ticket « Agent et ses 4 outils minces » clos** (détail dans `.scratch/conception-technique-v0/issues/08-agent-outils.md`) : outils minces sans LLM, un seul rédacteur ; réponse finale par `output_config.format` puis Pydantic (⚠️ combinaison avec les outils à vérifier au premier essai) ; 4 tours avec outils au plus ; table d'orientation et registre de couverture en JSON ; orchestrateur `Agent.repondre -> (réponse, Trace)` avec faux client LLM pour les tests. **Historique de conversation** : premier bonus (V0+, `Cadrage_V0.md` §4), hors V0 minimale. Frontière suivante : « Défenses contre l'injection », « Évaluation : format du jeu de test et script », « Architecture applicative » (débloqués) ; « Recherche : découpage pour l'index » attend la fin de la collecte.

**23 nov. 2026 (suite 5) : ticket « Défenses contre l'injection » réclamé, grilling en cours** : tour 1 (8 questions avec recommandations) posé, **en attente des réponses de Benj**, consigné dans `.scratch/conception-technique-v0/issues/10-defenses-injection.md` (section Comments). Reprendre avec `/wayfinder .scratch/conception-technique-v0/map.md` en nommant ce ticket. Collecte toujours en cours à ce moment-là (séance 6 sur 11 vers 13:30 UTC), terminée le soir même.

**29 nov. 2026 : ticket « Écrire et lancer la collecte de Hannut » clos** (détail dans `.scratch/conception-technique-v0/issues/02-collecte-hannut.md`). La collecte complète s'est terminée le **23 nov. 2026 à 22:27 UTC** (la doc ne l'avait pas encore consigné) : `bilan.json` en `"state": "done"`, **11 séances sur 11 complètes, 317 points sur 317**, 330 requêtes en 200, 3 erreurs réseau (2 coupures DNS, 1 délai de lecture) rattrapées par les passes de reprise, aucun 429 ni 403. Corpus dans `data/raw/deliberations/hannut/` (environ 12 Mo, ignoré par git). Les 54 publications ne sont pas collectées. Conséquence : **« Recherche : découpage pour l'index » est débloqué** (le corpus réel est disponible). Benj souhaite modifier le script de collecte (objet à préciser).

**29 nov. 2026 (suite) : script de collecte étendu à plusieurs communes** (`--commune` à répéter, `--since` au 1er nov. 2025 par défaut, `--persist` pour un serveur sans surveillance ; détail dans `.scratch/conception-technique-v0/issues/01-conception-collecte.md`, section Comments). Périmètre validé par Benj : Hannut et **4 voisines**, séances depuis nov. 2025, décisions seulement. 23 tests passent ; relecture du corpus de Hannut (copie, aucune requête) : 11 séances, 317 points, `done`. **Reste à faire par Benj** :
- ✅ Communes choisies le 29 nov. : `helecine`, `lincent`, `braives`, `wasseiges` (parmi les 14 présentes ; ⚠️ volume publié depuis nov. 2025 non vérifié).
- Lancer sur le serveur : avec Docker, voir `docs/Guide_collecte_serveur.md` (bloc « suite 2 » ci-dessous). Hannut n'y est pas : déjà collecté.
- **Une seule machine à la fois** (le délai de 120 s vaut pour le site entier). Fini quand chaque `data/raw/deliberations/<commune>/bilan.json` est en `"state": "done"`. Un état `stopped` (429 ou 403) n'est jamais relancé sans en discuter.
- Corpus hébergé sur le serveur d'un proche : il contient des données personnelles (élus, particuliers), à mentionner dans la note légale (Q34 : copie non redistribuée).

**29 nov. 2026 (suite 2) : collecte confiée au serveur d'un proche, avec Docker** (validé par Benj) :
- **Transmission** : le proche est invité comme collaborateur sur le dépôt privé (il a un compte GitHub ; accès en écriture, inévitable sur un dépôt personnel), il clone puis `git pull` pour les corrections. `main` poussé le 29 nov.
- **Docker** : `Dockerfile` (image `uv` 0.13.0, Python 3.12), `compose.yaml` (`restart: on-failure`, volume `./data`), `.dockerignore` (n'embarque que le script). Image construite et testée ici : relecture de la copie de Hannut, aucune requête.
- **Script** : avec `--persist`, toute fin normale sort en 0 (seul un plantage relance le conteneur) ; après un refus du site (429, 403, `Crawl-delay` augmenté), le script **refuse de redémarrer** sans `--resume-after-refusal` (champ `site_refused` dans `bilan.json`). 26 tests passent.
- **Guide** : `docs/Guide_collecte_serveur.md`, lié depuis le nouveau `README.md` à la racine ; essai d'une séance, lancement, suivi, envoi des données par archive (environ 10 Mo), vérification à la réception (`--max-requests 0`).
- **Hannut ne passe pas par le serveur** (déjà collecté, 12 Mo, 2 Mo compressé) : le serveur ne collecte que les 4 voisines ; fusion = copie des dossiers.
- **Communes choisies par Benj** : Hélécine, Lincent, Braives, Wasseiges (`compose.yaml` et guide à jour).
- **Reste à faire par Benj** : inviter le proche sur le dépôt (Settings, Collaborators) ; lui transmettre le lien du guide.

**30 nov. 2026 : ticket « Défenses contre l'injection » clos** (détail dans `.scratch/conception-technique-v0/issues/10-defenses-injection.md`). Messages de refus et d'aide composés par le code (le LLM ne renvoie que `motif` / `orientation_id`) ; rendu en texte brut ; prompt système public mais non divulgué (consigne + contrôle par le code) ; pas de filtre du corpus, **vulnérabilité à documenter dans la note sécurité** ; 7 cas d'injection dans le jeu de test, points piégés « fictifs » ajoutés au résultat d'outil par le script d'évaluation. Conséquences propagées en commentaires dans « Modèle de données », « Agent et ses 4 outils minces », « Refus », « Évaluation », « Architecture applicative » ; trois idées ajoutées à « Après le jury » (`Cadrage_V0.md` §6). Frontière suivante : **« Recherche : découpage pour l'index »** (prototype, débloqué), « Évaluation », « Architecture applicative ». Carte à clore au plus tard le **sam. 5 déc.**

**30 nov. 2026 (suite) : ticket « Recherche : découpage pour l'index, sémantique ou hybride » clos** (détail dans `.scratch/conception-technique-v0/issues/07-prototype-recherche.md` ; prototype jetable sur la branche locale `prototype/recherche`, jamais poussée). **Liste de référence du critère 3 validée** (29 points obligatoires, Académie et ATL compris ; 8 bonus). Choix : **embeddings Qwen3-Embedding-0.6B en local** (le LLM reste Anthropic, distant, avec journal des coûts), fragments d'environ 300 mots avec intitulé en tête, recherche dense seule (pas de `bm25s` en V0, RRF en correctif), **expansion de requête** écrite à la main (« école » → ATL, garderies…), décisive pour retrouver les points ATL ; `timeline` 40 points, `search_passages` k = 8. ⚠️ Expansion réglée sur la liste de référence (risque de surapprentissage, à surveiller par le jeu de test). Conséquences propagées en commentaires dans « Agent et ses 4 outils minces », « Évaluation », « Architecture applicative » (torch processeur seul dans Docker à trancher). Frontière suivante : **« Refus »** (débloqué), « Évaluation », « Architecture applicative ». Le dossier non suivi `prototypes/` (environ 5 Go avec son `.venv`) peut être supprimé : tout est sur la branche. Carte à clore au plus tard le **sam. 5 déc.**

Reprise concrète, dans l'ordre (ce sont les **préalables au développement**, Q32 : on peut coder dès qu'ils sont tous prêts, même avant le 10 déc.) :
1. **Conception technique minimale**, dans le cadre de `~/.ai-context/project-start.md` **phases 3 et 4** (**approuvé par Benj le 19 nov. 2026**), menée avec **`/wayfinder` que Benj invoque lui-même** (carte et tickets de décision dans `.scratch/`, voir `docs/agents/issue-tracker.md`). Destination : conception technique validée et plan d'implémentation approuvé explicitement par Benj. Décisions consolidées à la fin dans `docs/Conception_technique.md` (français, Validé / Proposé / Ouvert), ADR pour les décisions difficiles à défaire ; branches `research/…` locales, jamais poussées. Décisions à trancher, par ordre de dépendance : modèle de données d'un point ; collecte ; recherche (sémantique ou hybride, rappel « écoles » à mesurer par prototype) ; **vérification des citations mot pour mot** (cœur du « zéro invention ») ; agent et ses 4 outils minces ; détection du « non couvert » ; choix du LLM et du modèle d'embeddings ; évaluation ; journal des coûts, transport MCP, défenses contre l'injection. Imposé par le PDF : voir `Grille_competences_Masterbadge.md`. Skills utiles : `prototype`, `research`, `codebase-design`, puis `to-tickets` (phase 4) ; `owasp-llm-security-review`, `data-privacy-review`, `eu-ai-act-risk-assessment` pour la note.
2. ✅ **Script de collecte et collecte de Hannut** : script écrit, essai réussi et collecte complète terminée le 23 nov. 2026 (317 points sur 317).
3. **Jeu de test** : 20 à 30 questions pour Hannut, réponses de référence vérifiées par Benj (critères : `Analyse_fonctionnelle.md` §3 octies).
4. **Table d'orientation** (environ 10 lignes sourcées ; ligne du bus scolaire : relire la page wallonie.be).
5. **Premiers jets** de la note sécurité, éthique et légale et de la note de choix du modèle.
6. **Plan jour par jour** avec les points de contrôle de `Cadrage_V0.md` §5 (11 et 15 déc.) et du temps de relecture du code chaque jour.

**Actions de Benj hors séance** :
- ✅ **Courrier à iMio envoyé le 18 nov. 2026** (copie : Ville de Hannut), à partir de `docs/Brouillon_courrier_iMio.md` revu le jour même (copie locale et envoi à un LLM externe mentionnés, collecte au délai de 120 s en attendant, volume d'environ 1 100 à 1 900 pages). Réponse demandée avant le 1er déc. 2026. **Réponse : en attente** (la noter ici, puis dans `Analyse_fonctionnelle.md` §3 sexies et `Suivi_selection_source.md`). Conduite à tenir décidée : Q34, Q36.
- Relire la page wallonie.be sur le transport scolaire (source de la ligne d'orientation).

**Fait le 23 nov. 2026** :
- Grilling du ticket « Conception de la collecte », **tout validé par Benj** : HTML brut et journal `collecte.jsonl`, ingestion séparée et rejouable (ADR 0001) ; identifiant d'un point = chemin canonique de l'URL ; découverte par la 1re page du listing puis les liens « Suivant » des pages de points (environ 330 requêtes, 11 h) ; respect de la lettre et de l'intention de `robots.txt` (aucune pagination `b_start`) ; arrêt sur 429 ou 403 ; User-Agent avec l'adresse de contact de Benj ; `uv`, `httpx`, `beautifulsoup4`.
- Faits vérifiés sur le site (4 requêtes au délai de 120 s) : `robots.txt` (`Disallow: /*?b_start*`, `Disallow: /*@@get_item*`) ; le flux RSS ne liste que les séances ; la page d'une séance est vide (listing chargé par `@@faceted_query`) ; la page d'un point, sans cookie, contient numéro, statut, matière, séance, exposé, texte et liens « Précédent / Suivant ». ✅ Corrigé après l'essai : le HTML brut ne contient ni « N sur M » ni le nombre de points des séances dans le `<select>` (ajoutés par le JavaScript) ; le nombre de points d'une séance se lit dans `<x-meeting-agenda count="N">` de chaque page de point.
- Script `scripts/collect_deliberations.py` et ses tests (`tests/`, 16 passent avec `uv run pytest`) ; projet `uv` créé (`pyproject.toml`, Python 3.12 géré par uv, compatible 3.10). Résistance aux coupures : empreintes sha256 vérifiées au démarrage, ligne de journal coupée ignorée, attente de 120 s au redémarrage, `bilan.json` écrit de façon atomique avec un état (`running`, `done`, `stopped`, `crashed`). Progression affichée par séance et par point.
- Essai réel sur la séance du 22 janv. 2026 (09:32 à 10:16 UTC) : 25 requêtes, toutes en 200, aucun 429 ni 403 ; corpus dans `data/raw/deliberations/hannut/` (ignoré par git).

**Fait le 19 nov. 2026** :
- Grilling de l'étape 7, **tout validé par Benj** : V0 = minimum qui coche chaque objectif obligatoire et fait passer le scénario sur Hannut avec des données réelles ; bonus V1 communes voisines, V2 Explorer, V3 Comprendre ; agent à 4 outils comme point d'entrée ; panneau « coulisses » et vidéo de secours ; gel du périmètre ; journal de relecture abandonné ; préalables au développement ; points de contrôle (11 et 15 déc.) ; conduite à tenir sur A2 et données simulées marquées « fictives » ; exécution locale ; dépôt public sans corpus ; persona retenu sans entretiens ; aide à reformuler comme point d'entrée en V0.
- `Cadrage_V0.md` réécrit ; colonne « Version » de la grille revue (tous les objectifs obligatoires en V0 ou à l'oral).
- Faits vérifiés par un sous-agent : liste des communes de Délibérations.be, compétence du transport scolaire (voir ci-dessous).
- Mentions légères retirées des documents (prénom du coordinateur, proches de Benj) ; les deux documents de Technobel déplacés dans `prive/` (ignoré par git) et **retirés de tout l'historique git** (Q41), sauvegarde préalable : `../makerhub-avant-nettoyage.bundle`.

**Fait le 15 nov. 2026** :
- Alignement des documents sur la source unique (`Contexte_technique_et_conventions.md`, `Cadrage_V0.md` en bandeau, **Citation** par point, Vérifier, Q20).
- Grilling, **tout validé par Benj** sauf Q22 à Q24 : date butoir au 30 nov. ; **matière = indice, jamais filtre** (pas de classification maison en V0) ; scénario « écoles communales » gardé mot pour mot, liste sans tri par réseau ; Explorer = intitulés mot pour mot (Q15 close) ; **V0 = décisions et projets de décision** (publications après le jury), textes de loi cités sans lien ; Comprendre = glossaire du citoyen manuel ; couverture **par commune**, refus « non couvert » ; S'orienter (environ 10 lignes, au refus et à la demande, exemple du bus scolaire ⚠️ compétence à vérifier) ; règle « Thème déduit » remplacée ; question libre définie ; plus de présélection de Hannut ; **3 communes visées (5 maximum)**, voisines de Hannut ; stratégie de collecte (courrier, collecte continue au délai de 120 s, repli sur les séances depuis janv. 2026) ; données personnelles (B4) et neutralité ; « information » et « prise d'acte » suivent le libellé officiel ; Q19 réduite à la liste « non couvert » ; cas d'échec (étape 5) ; critères de succès (étape 6).
- `GLOSSARY.md` : Séance, Point, Décision, Projet de décision, Exposé, Matière, Couverture, Glossaire du citoyen ; Thème précisé.
- ✅ `robots.txt` revérifié : `Crawl-delay: 120`, pages de décisions non interdites. Aucune API, aucun export ni jeu de données ouvert trouvé.

**Points ouverts à surveiller** :
- **A2 (réutilisation)** : dépend de la réponse d'iMio (courrier envoyé le 18 nov. 2026, réponse attendue avant le 1er déc.). Conduite à tenir décidée le 19 nov. : sans réponse, collecte quand même (copie locale non redistribuée) ; refus explicite, on en rediscute (`Analyse_fonctionnelle.md` Q34, Q36).
- ✅ **Liste des communes présentes sur Délibérations.be** (19 nov. 2026, une seule requête sur la page d'accueil, qui contient la liste en JSON : 219 institutions dont 206 communes). Voisines présentes : Hélécine, Lincent, Wasseiges, Braives, Héron, Geer, Berloz, Waremme, Ramillies, Éghezée (aussi Faimes, Donceel, Oreye, Remicourt). **Absentes** : Orp-Jauche, Burdinne. ⚠️ Le volume et l'ancienneté des publications de chaque commune restent à vérifier (une page par commune, au délai de 120 s).
- ✅ **Compétence du transport scolaire** : Région wallonne (SPW Mobilité + TEC), source dans `Analyse_fonctionnelle.md` §3 ; page à relire par Benj.
- **Exposé présent sur tous les points ?** Confirmé sur le point 2 seulement (plus bloquant depuis Q15, simple constat).
- ✅ **Entretiens persona** : abandonnés le 19 nov. 2026 (`Analyse_fonctionnelle.md` Q39), persona retenu tel quel.

**État du dépôt** : tout est commité au 23 nov. 2026 (local, pas encore poussé) ; au 19 nov. 2026, historique réécrit (identifiants de commit changés). **Dépôt distant GitHub privé** créé le 19 nov. 2026 (`origin`), seul `main` y est poussé ; passage en public au plus tard le mer. 16 déc., après relecture des fichiers suivis (dont `Brouillon_courrier_iMio.md`, à ne pas publier tant qu'iMio n'a pas répondu). (`Cadrage_V0.md` §5). Ignorés par git : `echantillons/` (pages enregistrées de Délibérations.be et hannut.be, contenu tiers), `prive/` (documents de Technobel) et `data/` (corpus collecté, jamais redistribué).

- **Méthode** : `/grill-with-docs`, questions par tours avec recommandation, résultats dans `docs/` en français, marqués Validé / Proposé / Ouvert.
- **Ordre validé le 26 oct. 2026** : (1) personas ; (2) fonctionnalités ; (3) règles métier transverses ; (4) entités et vocabulaire ; (5) cas d'échec ; (6) critères de succès ; (7) versions. **Les 7 étapes sont faites au 19 nov.** (persona retenu sans entretiens).
- **Garde-fou** : levé le 19 nov. (analyse close). Remplacé par le gel du périmètre (Q27).

**Changements du 24 oct.** Commune de départ : Hannut au lieu d'Hélécine (`Suivi_selection_source.md` §6). Règle de reprise ci-dessus ajoutée à `CLAUDE.md`.

**Changements du 11 nov.** Source de la V0 : **Délibérations.be uniquement** (hannut.be hors V0) ; couverture V0 = 11 séances du 20 nov. 2025 au 19 nov. 2026 (`Suivi_selection_source.md` §6). Conséquences traitées le 15 nov. (citation par point, pas d'étiquetage maison, séances « en projet » signalées comme telles).

## 1. Décisions à prendre

| N° | Question | Recommandation | Statut |
|---|---|---|---|
| Q1 | Lancer le workflow `~/.ai-context/project-start.md` en version allégée (consolider phases 1-2, puis conception technique minimale, puis plan jour par jour) ? | Oui : le déroulé général n'est écrit nulle part | **Approuvé le 24 oct. 2026** ; phases 1-2 = analyse fonctionnelle (close le 19 nov.) ; **phases 3 et 4 lancées le 19 nov. 2026** avec accord explicite de Benj |
| Q2 | Faire les vérifications A1 et A3 sur Hélécine avant que le plan soit écrit, ou écrire un plan qui couvre les deux cas ? | Les faire d'abord (environ 15 min) : elles conditionnent « Suivre les dernières décisions » | **Sans objet** : A1 et A3 sont faites (voir Résultats §2) |
| Q3 | Limite du nombre de communes pour la V0/V1 | 3 visées, 5 maximum, chiffre fixé après la première collecte de Hannut | **Validé le 15 nov. 2026** (`Analyse_fonctionnelle.md` §3, « Communes de la V0 ») |
| Q4 | Journal de relecture : « lecture » = relecture du code généré ? Format fichier structuré + rendu HTML plutôt qu'interface web dédiée ? | Oui aux deux | **Abandonné** (Benj, 19 nov. 2026) : pas de journal ; relire réellement le code et savoir l'expliquer au jury (`Analyse_fonctionnelle.md` Q31) |
| Q5 | Préparer le gabarit du jeu de test et un premier lot de questions candidates pour Hannut ? | Oui ; 20 à 30 questions pour Hannut, au moins un tiers de refus attendus, réponses de référence vérifiées par Benj | **Validé le 15 nov. 2026** (critères : `Analyse_fonctionnelle.md` §3 octies) ; à produire **avant de coder** (préalable, Q32 du 19 nov. 2026) |

### Analyse fonctionnelle : questions en attente (tour du 26 oct. 2026)

> Numérotation propre à la session `/grill-with-docs` (elle ne reprend pas Q1 à Q5 ci-dessus). Les décisions des tours précédents (Q1 à Q14) sont dans `Analyse_fonctionnelle.md`. Les réponses à Q15 à Q20 y seront reportées.

| N° | Question | Recommandation | Statut |
|---|---|---|---|
| Q15 | Que contient le « résumé » d'Explorer ? (a) intitulés des points d'ordre du jour, mot pour mot ; (b) texte officiel de description s'il existe sur Délibérations.be ; (c) résumé rédigé par le LLM | (a) seulement pour Explorer, aucune prose générée. (b) reste ouvert : à vérifier dans le navigateur si Délibérations.be fournit des résumés (A1 ne tranche pas entre décision complète et résumé) et si la réutilisation est permise. (c) réservé à Suivre, plus tard, avec citations | **Validé le 15 nov. 2026** : option (a), intitulés mot pour mot ; l'exposé reste visible à l'ouverture du point |
| Q16 | Explorer sans lieu : que fait l'application ? | Elle demande l'institution (aide à reformuler, avec la liste des institutions couvertes) et ne devine jamais. Hannut seule couverte : pré-sélectionnée mais visible. Commune non couverte : refus avec état de la couverture | **Validé le 11 nov. 2026** (option A) ; présélection de Hannut supprimée le 15 nov. dès que plusieurs communes sont couvertes |
| Q17 | Suivre : décisions seulement, ou aussi règlements ? | Suivre = chronologie de décisions (événements datés). Le contenu d'un règlement (un état) se consulte par la question libre et par le lien vers la règle. La chronologie signale quand une décision modifie un règlement et y renvoie | **Validé le 11 nov. 2026** (option A ; la règle de base fait partie du corpus) |
| Q18 | « Sujet » et « thème » | Thème = catégorie de la liste fixe (filtre fiable). Sujet = ce que le citoyen veut suivre, en ses mots (« écoles communales »), qui peut traverser plusieurs thèmes (recherche libre). Suivre accepte les deux. Limite : un sujet mal défini ramène du bruit. Ajouter « Sujet » au glossaire | **Validé le 11 nov. 2026** (option B : thème seul en V0, le système déduit le thème des mots du citoyen ; « Sujet » ajouté au glossaire) ; **révisé le 15 nov. 2026** : la matière est un indice, jamais un filtre, et le thème déduit ne sert plus qu'à l'aide à reformuler |
| Q19 | Inventaire des institutions : granularité et moment | Tableau par type d'organe (niveau, organe, documents publiés, où), complet et vérifié pour Hannut (conseil, collège, CPAS, zone de police, intercommunales, asbl communales), sommaire ailleurs et marqué ⚠️. À l'étape « entités et vocabulaire », en reprenant `Cadrage_institutionnel.md` | **Validé le 15 nov. 2026** pour la V0 : réduit à la liste « non couvert » de la Couverture ; inventaire complet après le jury |
| Q20 | Vérifier : que se passe-t-il à l'ouverture d'une citation ? | Passage cité avec son contexte immédiat (séance, date et point n° indiqués) et lien vers la page officielle du point sur Délibérations.be. Pas de ré-hébergement des documents ; citations courtes avec source. Le lien vers une règle suit le même mécanisme | **Validé le 11 nov. 2026** (option A ; « page » et « site de la commune » remplacés le 15 nov. 2026, conséquence de la source unique) |

## 2. Vérifications à faire (dans un navigateur)

| N° | Action | Pourquoi |
|---|---|---|
| A1 | Ouvrir `deliberations.be/helecine/decisions`, filtrer « Enseignement » : le texte des décisions est-il visible ? pièces téléchargeables ? | Seule source possible des décisions récentes si les PV s'arrêtent en 2023 |
| A3 | Existe-t-il des PV d'Hélécine après novembre 2023 sur le site communal ? | Les PV s'arrêtent à nov. 2023 alors que les ordres du jour vont jusqu'en août 2026 |
| A2 | Lire les conditions de réutilisation du site d'Hélécine | H1 / E5 : réutilisation non vérifiée |

### Résultats (24 octobre 2026, constatés par Benj dans le navigateur)

- **A1 ✅ fait** : sur Délibérations.be, les décisions d'une journée de séance sont toutes visibles (navigation entre décisions, affichage de l'ordre du jour, changement de date de séance dans le listing). **Aucun fichier téléchargeable.** Le texte n'est donc accessible que par la page HTML, séance par séance. ⚠️ Non vérifié : le texte affiché est-il la décision complète ou un résumé ?
- **A3 ✅ fait** : le site communal ne contient que **1 PV pour 2022 et 9 PV pour 2023**, aucun après. Le risque du §3 se confirme.
- **A2 ⚠️ partiel** : la déclaration d'accessibilité (helecine.be, mise à jour juillet 2026) ne dit **rien sur la réutilisation** des contenus. Elle indique seulement que le site est géré avec iMio (iA.SmartWeb, Plone 6), et que les anciens PDF ou scans ne sont pas toujours accessibles. **Reste à lire : la page des mentions légales.**

### Résultats sur Hannut (11 novembre 2026)

Détail dans `Analyse_fonctionnelle.md` §3 quater.
- **A1 (Hannut) ✅** : le texte des décisions est **complet** (visas, considérants, vote, articles), précédé d'un exposé de la commune. Aucun fichier téléchargeable constaté.
- **A2 (Délibérations.be) ⚠️** : aucune condition de réutilisation trouvée (FAQ, pied de page sans « Mentions légales », page Accessibilité). **Ouvert.**
- **A4 ✅ en partie** : la page de hannut.be commence en janvier 2025.
- **Couverture** : Délibérations.be, 11 séances du 20 nov. 2025 au 19 nov. 2026 ; hannut.be, 19 séances (30 janv. 2025 au 15 oct. 2026), 17 PV. Deux séances de nov. et déc. 2025 sont restées « en projet » (anormal selon la FAQ).

## 3. Risque à garder en tête

> **Mis à jour le 24 octobre 2026 : Hannut remplace Hélécine comme commune de départ** (voir `Suivi_selection_source.md` §6). Le risque ci-dessous est la raison du changement. Les questions et vérifications Hélécine restent à titre de trace ; A2 (mentions légales) et Q3 sont à refaire pour Hannut.

Sans PV après 2023 ni accès exploitable à Délibérations.be, Hélécine ne permet de répondre aux questions de type « dernières décisions » que sur 2022-2023 (un ordre du jour annonce des points, il ne contient pas de décisions). La règle de départage initiale (`Suivi_selection_source.md` §5) donnait Hannut. Le choix d'Hélécine dépendait de A1 et A3 ; ils sont faits et ont conduit à l'abandonner (voir la note ci-dessus).

## 4. Éléments à produire (non commencés)

- Document de référence consolidé (statuts Validé / Proposé / Ouvert).
- Conception technique minimale : schéma de passage et de citation, découpage par point d'ordre du jour, agent ou pipeline fixe, place du serveur MCP.
- Plan d'implémentation sur les jours 10, 11, 14, 15, 16, 17 (+ 12 et 13 en charge légère), avec critères de vérification liés à `Grille_competences_Masterbadge.md`.
- Checklist d'inventaire par commune (types de documents, URL, période, format).
- Journal de relecture du code généré, journal tokens et coûts, note sécurité / éthique / légale.

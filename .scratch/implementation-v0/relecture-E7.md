# Relecture d'E7 — API JSON

Préparée le 5 déc. 2026. Commits `b958bf6` (E7) et `45659b4` (Swagger UI en local). Environ 280 lignes de code (dont 200 dans `api/app.py`) et 220 de tests. **Relecture allégée** (calendrier révisé, environ 30 min) : ce résumé, la démo, les tests verts.

## Déjà tranché par Benj (5 déc. 2026)

- Swagger UI servi en local sous `/docs/` (option A : fichiers copiés depuis `swagger-ui-dist`, sans dépendance Python, CSP stricte gardée).

## Démo (10 min)

```bash
export HF_HUB_OFFLINE=1
uv run seance-publique servir --port 8001   # le port 8000 est pris par un serveur Symfony sur le poste
```

Attendre `Uvicorn running` (environ 20 s : chargement du modèle). Puis, dans un autre terminal ou dans le navigateur :

1. `http://127.0.0.1:8001/docs/` : les 3 routes, « Try it out » possible (une icône manque, voir limites).
2. Scénario du jury (environ 0,01 $) :

```bash
B=http://127.0.0.1:8001
curl -s $B/api/couverture | python3 -m json.tool | head -20
curl -s -H 'Content-Type: application/json' \
  -d '{"question":"Qu'"'"'a décidé le conseil récemment sur les écoles communales ?"}' \
  $B/api/questions | python3 -m json.tool | head -20                       # choix_commune, 0 appel
curl -s -H 'Content-Type: application/json' \
  -d '{"question":"Qu'"'"'a décidé le conseil récemment sur les écoles communales ?","commune":"hannut"}' \
  $B/api/questions > /tmp/hannut.json                                       # 25 à 45 s
python3 -m json.tool /tmp/hannut.json | less                               # chronologie + coulisses
curl -s -H 'Content-Type: application/json' \
  -d '{"question":"Qui organise le transport scolaire pour les élèves de Hannut ?"}' \
  $B/api/questions | python3 -m json.tool | head -20                       # refus + orientation Région
curl -s -i -H 'Content-Type: application/json' -d '{"q":"x"}' $B/api/questions   # 422 requete_invalide
```

Pour Vérifier : copier un `point_id` d'une citation de `/tmp/hannut.json` dans `GET $B/api/points/<point_id>` (les `/` passent tels quels ou encodés en `%2F`).

Rejoué par Claude le 5 déc. 2026 : chronologie de 17 entrées en 27 s (0,009 $), refus du transport scolaire (0,0024 $), extrait de la 1re citation retrouvé dans le paragraphe indiqué, aucune question dans le journal du serveur.

## Ordre de lecture

### 1. `src/seance_publique/api/app.py` (le cœur d'E7)

- `creer_app(charger)` : la fabrique. `charger` est appelé une seule fois, dans le *lifespan* (équivalent d'un service initialisé au démarrage du kernel Symfony, mais explicite : pas de conteneur de services). Les tests passent un `charger` qui renvoie le faux agent et les points fictifs.
- `lifespan` : `@asynccontextmanager`, le code avant `yield` tourne au démarrage, celui d'après à l'arrêt. Le résultat est rangé dans `app.state` (un sac d'attributs libre, comme un paramètre de conteneur).
- Middleware `en_tetes_securite` : ajoute la CSP et `nosniff` à chaque réponse (équivalent d'un *listener* sur `kernel.response`).
- Deux gestionnaires d'exceptions : `RequestValidationError` (corps qui ne correspond pas à `RequeteQuestion`) → 422 `requete_invalide` ; `Exception` → 500 `erreur_interne`. Particularité de Starlette : après le gestionnaire de `Exception`, l'exception est relancée pour que uvicorn l'écrive avec sa pile d'appels dans le journal du serveur ; le client ne reçoit que le message générique.
- Routes en `def` et non `async def` : FastAPI les exécute dans un *thread* à part, donc l'agent synchrone (appels HTTP bloquants, encodeur) ne bloque pas la boucle d'événements. Une route `async def` qui appellerait l'agent figerait tout le serveur pendant 30 s.
- `response_model=` explicite : la route renvoie soit le modèle, soit une `JSONResponse` d'erreur. FastAPI refuse une union « modèle | Response » comme annotation seule ; `response_model` fixe le schéma OpenAPI et la sérialisation.
- `CODES_HTTP` : la table code d'erreur → statut HTTP, en un seul endroit.

### 2. `src/seance_publique/demarrage.py`

`construire_services` : le câblage de `construire_agent` (ex-`cli.py`), qui renvoie aussi le corpus et le registre. Aucun changement de comportement pour `demander` et `evaluer`.

### 3. `src/seance_publique/cli.py` (`servir`) et `reponses.py` (2 codes)

`servir` journalise « Démarrage impossible : … » si les tarifs, le journal ou l'index sont invalides, puis uvicorn s'arrête (« Application startup failed »).

### 4. `src/seance_publique/api/docs/`

`index.html` et `demarrer.js` sont à nous (14 et 7 lignes) ; le reste est Swagger UI tel quel (`LISEZMOI.md` : version, mise à jour).

### 5. Tests : `tests/test_api.py`

`TestClient` (client HTTP de Starlette, sans réseau) utilisé dans un `with` : c'est ce qui déclenche le *lifespan*. `raise_server_exceptions=False` pour voir le 500 que reçoit le citoyen au lieu de l'exception.

## Bilan de la relecture (5 déc. 2026, avec Benj)

- **Démo** jouée par Benj dans Swagger : couverture, `choix_commune` (0 appel), chronologie de Hannut (22 entrées, 22 sources vérifiées au 1er essai, 38 s, 0,0099 $), Vérifier sur la 1re citation (extrait au paragraphe 8 comme annoncé). Console du navigateur : icône `data:` bloquée (connue), `favicon.ico` en 404 (sans effet), un script en ligne bloqué venant d'une **extension** de Firefox (disparu en fenêtre privée).
- **Code** relu en trois morceaux (démarrage et en-têtes, format des erreurs, routes) : validé.
- **Ajouts demandés pendant la relecture** : tests qui vérifient que chaque code d'erreur a un message (`MESSAGES_ERREUR`) et un statut HTTP (`CODES_HTTP`), mypy ne contrôlant pas qu'un dictionnaire couvre toutes les valeurs d'un `Literal` (`f5d27d5`) ; statuts nommés avec `http.HTTPStatus` (`11ab5dc`).
- **Choix** : tous validés. 5 (verrou) : gardé, le projet n'est pas en exploitation avec des requêtes simultanées. 8 (commune) : gardé ; écart avec le §5 bis noté et justifié dans `Conception_technique.md` ; la validation est déjà déterministe (code, pas LLM), elle sortira dans une méthode publique de l'agent en E9.

## Choix faits seul (validés le 5 déc. 2026)

1. **Corps de réponse `{reponse, coulisses}`**, sans le champ `couverture` séparé du ticket d'architecture (`{reponse, couverture, coulisses}`) : la ligne de couverture est déjà dans chaque réponse citée, et le registre complet est servi par `GET /api/couverture`. Alternative : ajouter le registre à chaque réponse (redondant).
2. **La `Trace` entière comme coulisses**, aussi dans les corps d'erreur de l'agent (422, 502, 503), pour que le panneau « coulisses » d'E8 montre ce qui s'est passé avant l'échec. Elle contient les arguments des outils (requêtes dérivées de la question) et les passages retirés par la vérification, comme prévu par le ticket ; elle n'est jamais écrite sur disque par l'API.
3. **Deux codes ajoutés** : `requete_invalide` (corps mal formé : 422 dans notre format au lieu du `{"detail": [...]}` de FastAPI, qui expose les noms des champs et des messages en anglais) et `point_inconnu` (404).
4. **Statuts** : `configuration_invalide` → 503 (le service ne peut pas répondre, réessayer ne sert à rien), `llm_indisponible` et `sortie_invalide` → 502 (le fournisseur a failli).
5. **Un verrou : une question à la fois**. Le plafond est tenu en mémoire et l'encodeur est partagé ; avec un seul utilisateur local, sérialiser ne coûte rien et évite toute course. Une 2e question attend la fin de la 1re.
6. **`/docs` en local** (tranché, voir plus haut) ; `/redoc` coupé ; `/openapi.json` gardé.
7. **`X-Content-Type-Options: nosniff`** en plus de la CSP (une ligne, empêche le navigateur de deviner le type d'un fichier).
8. **La commune est validée par l'agent**, pas par Pydantic dans `RequeteQuestion` comme écrit au §5 bis : le registre n'existe qu'au démarrage. Même résultat pour le client (422 `commune_inconnue`), et une seule règle pour l'API et la ligne de commande.
9. **Erreur de démarrage** : message clair dans le journal, puis arrêt par uvicorn (code de sortie 3), plutôt que de charger les services avant uvicorn (ce qui contournerait le *lifespan* prévu).

## Points ouverts et limites (pas à trancher maintenant)

- **Pour E9 (SSE)** : les contrôles de question et de commune devront être faits avant l'ouverture du flux (vrais 422 et 503). Il faudra les sortir de `Agent._repondre` dans une méthode publique de validation.
- **Swagger UI** : quatre petites icônes en `data:` dans `swagger-ui.css` sont bloquées par la CSP (une seule visible sur la page, une erreur dans la console). Sans effet sur l'usage.
- **Port 8000** pris par un serveur Symfony sur le poste : `--port 8001` pour la démo. Sans effet sur le conteneur (E11).
- **`GET /`** : rien encore, l'interface arrive en E8.
- Avertissement Hugging Face au démarrage (déjà connu depuis E5).

## Après la relecture

Statut d'E7 → « relue » dans `Plan_implementation.md`, choix validés ou corrigés reportés dans la fiche E7 et dans `Conception_technique.md` si besoin, `Reprise.md` à jour, puis **E8**.

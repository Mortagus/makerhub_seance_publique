# Relecture d'E9 — Progression en direct (SSE)

Préparée le 6 déc. 2026. Commit `a61d12e`. Environ 290 lignes de code (agent 65, API 85, interface 140) et 120 de tests. **Relecture allégée** (calendrier révisé, environ 30 min) : la démo, le code en trois morceaux, les 7 choix.

## Démo (10 min)

Serveur déjà lancé sur http://127.0.0.1:8000/?demo (code d'E9). Sinon :

```bash
export HF_HUB_OFFLINE=1
uv run seance-publique servir --port 8000
```

1. Dans le navigateur, menu « Démo » → « Écoles, sans nommer la commune », puis Hannut : regarder la bulle d'attente (une ligne par étape, ligne animée « en cours »), 40 à 50 s, environ 0,013 $.
2. « Transport scolaire » : refus en environ 5 s, peu d'étapes.
3. Le flux brut et le vrai 422, en `curl` :

```bash
B=http://127.0.0.1:8000
curl -s -i -H 'Content-Type: application/json' \
  -d "{\"question\":\"$(printf 'x%.0s' $(seq 1 501))\"}" $B/api/questions/flux | head -8   # 422, application/json, pas de flux
curl -s -N -H 'Content-Type: application/json' \
  -d '{"question":"Qui organise le transport scolaire des enfants vers les écoles de Hannut ?"}' \
  $B/api/questions/flux | cut -c1-140                                                    # event: etape … event: reponse
```

## Code en trois morceaux

1. **Agent** (`agent/agent.py:299` à `:360`) : `controler` (publique, journalise un refus), `_controler` (les trois contrôles, partagés avec `_repondre`), `_nouvelle_trace`.
2. **API** (`api/app.py:112` `requete_controlee`, `:164` gestionnaire d'`ErreurAgent`, `:209` `poser_question_flux`) : dépendance avant l'envoi du 200 ; thread `travailler` sous le verrou ; `queue.Queue` ; `None` comme marque de fin ; générateur qui lit la file.
3. **Interface** (`api/static/app.js:228` `poser`, `:287` `lireFlux`, `:310` à `:370` libellés) : lecture du corps par morceaux, découpage des événements sur la ligne vide, libellés en français.

Point d'idiome Python à regarder : le **générateur** de la route (`yield`). C'est l'équivalent d'un `yield` dans une fonction PHP qui retourne un `Generator` ; FastAPI l'itère dans un thread de travail et écrit chaque valeur dans la réponse au fil de l'eau (comme un `StreamedResponse` de Symfony dont le callback ferait `flush()` à chaque étape). L'agent, lui, **pousse** ses étapes par un rappel (`on_etape`) : le thread et la file inversent le sens (pousser → tirer).

## Choix faits seul, à valider

| # | Choix | Recommandation |
|---|---|---|
| 1 | SSE natif de FastAPI 0.165 (`EventSourceResponse`, `ServerSentEvent`) plutôt qu'un `StreamingResponse` écrit à la main | Garder : pas de dépendance nouvelle, *ping* de maintien toutes les 15 s fourni (un appel au LLM peut durer 40 s sans événement) |
| 2 | Validation dans une **dépendance** FastAPI | Garder : le corps d'une route générateur ne s'exécute qu'après l'envoi du 200 ; c'est le seul endroit pour un vrai 422 |
| 3 | Citoyen qui ferme la page : l'agent finit la question, le coût compte | Garder pour la V0 : un appel au LLM ne s'annule pas ; arrêter entre deux appels compliquerait la boucle pour un gain de quelques centimes |
| 4 | `plafond_atteint` arrive en événement `erreur`, pas en 503 avant le flux | Garder : le plafond est contrôlé avant chaque appel ; une question sans commune n'appelle pas le LLM et reste possible |
| 5 | Libellés de progression pour le citoyen ; étapes `retrait` et commune absente non affichées | À juger dans la démo (texte) |
| 6 | Ligne animée « en cours », déduite de la dernière étape finie | À juger dans la démo ; sans elle, 30 à 40 s sur « 40 points » sans signe de vie autre que les points |
| 7 | La bulle suit le défilement quand la liste grandit | Garder |

## Limites

- La rédaction de la chronologie reste un bloc de 30 à 40 s sans nouvelle ligne. La diffuser jeton par jeton demanderait le *streaming* de l'API d'Anthropic (et un JSON partiel non vérifiable) : hors périmètre.
- Un événement `erreur` arrive avec un statut HTTP 200 (déjà envoyé) : le code de l'erreur est dans le corps de l'événement.
- `/api/questions` (JSON) est gardé à côté du flux : `curl`, Swagger, futur MCP.

## Décisions de Benj

6 déc. 2026 : démo jouée par Benj dans son navigateur ; E9 et les 7 choix approuvés « pour le moment » (à rouvrir si un retour vient à l'usage).

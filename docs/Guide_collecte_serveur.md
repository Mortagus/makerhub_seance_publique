# Guide : lancer la collecte sur un serveur

> Pour la personne qui fait tourner la collecte de Délibérations.be sur son serveur, avec Docker. Mis à jour le 29 nov. 2026. Durée de lecture : 5 minutes.

## En bref

Le script télécharge, page par page, les décisions des conseils communaux publiées sur [deliberations.be](https://www.deliberations.be) pour 4 communes voisines de Hannut : Hélécine, Lincent, Braives et Wasseiges. Le site demande **120 secondes entre deux requêtes** : une commune prend environ 10 h, les 4 communes **environ 2 jours**. Le script reprend tout seul là où il s'est arrêté : on peut couper le conteneur ou redémarrer le serveur à tout moment sans rien perdre.

Résultat attendu : environ 50 Mo de pages HTML dans `data/raw/deliberations/<commune>/`, à envoyer ensuite à Benj sous forme d'archive (environ 10 Mo).

## Les 4 règles à ne jamais enfreindre

1. **Une seule collecte à la fois**, toutes machines confondues. Le délai de 120 s vaut pour le site entier : deux conteneurs, ou ce serveur et le PC de Benj en même temps, et on le viole.
2. **Ne jamais modifier le délai** ni lancer plusieurs conteneurs pour aller plus vite.
3. **Si le site nous refuse** (bilan en `"state": "stopped"` avec `"site_refused": true`), **ne pas relancer** : prévenir Benj. Le script refuse d'ailleurs de redémarrer tout seul dans ce cas.
4. **Ne pas diffuser les données** : elles contiennent des noms de personnes. Elles servent uniquement au projet de Benj.

## 1. Récupérer le projet (une seule fois)

Le dépôt est privé : Benj t'invite comme collaborateur sur GitHub. Accepte l'invitation (e-mail ou https://github.com/notifications), puis clone avec ton compte :

```bash
git clone git@github.com:Mortagus/makerhub_seance_publique.git seance-publique
cd seance-publique
```

Ton accès permet aussi d'écrire dans le dépôt : n'y pousse rien, tout passe par Benj.

## 2. Préparer le dossier des données

```bash
mkdir -p data          # à créer avant Docker, sinon il appartient à root
id -u; id -g           # si ce n'est pas 1000 et 1000 :
echo "COLLECTE_UID=$(id -u)" >  .env
echo "COLLECTE_GID=$(id -g)" >> .env
```

La liste des communes est dans `compose.yaml`, ligne `command:` (`helecine`, `lincent`, `braives`, `wasseiges`).

## 3. Essai court (environ 1 h)

Une seule séance d'une seule commune (Hélécine), pour vérifier que tout fonctionne avant de lancer 2 jours de collecte :

```bash
docker compose build
docker compose run --rm collecte --commune helecine --seance "Octobre 2026"
```

`--seance` garde les séances dont l'intitulé contient ce texte. Si le script répond `No session matches`, essayer un autre mois (`"Septembre 2026"`…).

**Réussi** si les dernières lignes ressemblent à ceci (le même nombre des deux côtés de `/`, et `[]` à la fin) :

```
STATE: done
## helecine: 1 sessions, 23 points []
OK  15 Octobre 2026 (19:45) — Décision: 23/23 []
```

Sinon (`INCOMPLETE`, `STOPPED`, ou une erreur Python) : ne pas aller plus loin, envoyer la sortie complète à Benj. Les pages déjà collectées ne sont pas perdues : la collecte complète les reprendra.

## 4. Lancer la collecte complète

```bash
docker compose up -d
docker compose logs -f          # Ctrl-C quitte l'affichage, pas la collecte
```

Le conteneur ne redémarre automatiquement qu'en cas de plantage (`restart: on-failure`). Une fin normale (tout collecté, ou refus du site) l'arrête pour de bon.

## 5. Suivre l'avancement

- `docker compose ps` : le conteneur tourne-t-il ?
- `docker compose logs --tail 20` : la dernière page demandée (`GET [<commune> 2/4 · séance 3/11 · point 7/24] …`).
- `data/raw/deliberations/<commune>/bilan.json`, champ `state` :

| `state` | Signification | Que faire |
|---|---|---|
| `running` | En cours (ou interrompu si le conteneur ne tourne plus) | Rien ; si le conteneur est arrêté : `docker compose up -d` |
| `done` | Fini pour cette commune | Rien ; vérifier que chaque séance a `"complete": true` |
| `stopped` | Arrêt. Avec `"site_refused": true` : le site nous a refusés | **Ne pas relancer**, prévenir Benj |
| `crashed` | Plantage inattendu | Docker relance seul ; si ça se répète, envoyer `docker compose logs` à Benj |

Les coupures réseau ne sont pas des plantages : le script réessaie seul (attentes de 10 min, 30 min, puis 1 h), sans fin.

**Après un redémarrage du serveur** : ⚠️ selon la configuration de Docker, le conteneur ne repart pas forcément seul. Vérifier avec `docker compose ps` ; s'il est arrêté alors que la collecte n'est pas finie, `docker compose up -d` (sans risque : le script reprend où il en était et attend d'abord 120 s).

**Si Benj annonce une correction du script** : `git pull`, puis `docker compose up -d --build`. Le conteneur en cours est remplacé ; la collecte reprend sans rien perdre.

**Sinon, ne pas reconstruire l'image pendant la collecte.** Un `git pull` seul ne touche pas au conteneur en cours. Depuis le 30 nov. 2026, le `Dockerfile` a deux cibles (`collecte` et `app`, l'application) et la collecte tourne en Python 3.14 ; `compose.yaml` ne construit que la cible `collecte`.

## 6. Envoyer les données à Benj

La collecte est finie quand **tous** les `bilan.json` sont en `"state": "done"` et que `docker compose ps` montre le conteneur arrêté. Alors :

```bash
docker compose logs --no-color > data/raw/deliberations/collecte-docker.log
tar czf collecte-deliberations-$(date +%F).tar.gz -C data/raw deliberations
```

Envoyer le fichier `.tar.gz` à Benj (environ 10 Mo). Une fois la réception confirmée par Benj, supprimer les données du serveur (`rm -rf data collecte-deliberations-*.tar.gz`).

## Côté Benj : réception et vérification

```bash
tar xzf collecte-deliberations-<date>.tar.gz -C data/raw
uv run python scripts/collect_deliberations.py --commune helecine --commune lincent --commune braives --commune wasseiges --max-requests 0
```

`--max-requests 0` garantit qu'aucune requête ne part : le script vérifie l'empreinte sha256 de chaque page reçue et réécrit les bilans. Attendu : `STATE: done` et une ligne `OK` par séance. Une page manquante ou abîmée donne `STATE: stopped (--max-requests 0 reached)`. L'archive ne contient pas Hannut, qui reste intact.

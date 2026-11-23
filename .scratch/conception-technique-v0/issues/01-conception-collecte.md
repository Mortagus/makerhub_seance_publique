# Conception de la collecte

Type: grilling
Status: resolved
Blocked by: 

## Question

Comment le script collecte-t-il Délibérations.be pour Hannut ? À trancher : ce qui est stocké (recommandation : HTML brut de chaque page + URL, date de collecte, statut HTTP, sans interprétation ; découpage en points et passages dans une ingestion séparée et rejouable, à consigner en ADR), format et emplacement sur disque, découverte des séances puis des points, identifiant stable d'un point, reprise après erreur ou interruption, respect du délai de 120 s, journal de collecte. S'appuyer sur `echantillons/echantillons_deliberations/`. **À clore avant le 28 nov.**

## Answer

Tranché avec Benj le 23 nov. 2026 (grilling).

**Faits constatés** (échantillons, une lecture de `robots.txt`, du flux RSS, d'une page de séance et d'une page de point, en respectant le délai de 120 s) :
- `robots.txt` (`*`) : `Crawl-delay: 120` ; pages de points, `/decisions` et `RSS` autorisés ; `Disallow: /*?b_start*` (pagination) et `Disallow: /*@@get_item*`.
- La page `/hannut/decisions` liste les 11 séances dans un `<select name="seance">` : UID, statut, nombre de points (317 au total).
- La page d'une séance est une coquille vide ; le listing passe par `@@faceted_query?seance[]=<uid>`, 20 points par page.
- La page d'un point, servie sans cookie, contient tout : « 9 sur 22 », « Point N° 9 », statut, matière, séance et date, exposé et texte, liens « Précédent / Suivant », `count` de l'ordre du jour. Pas d'UID de point.
- Le flux RSS ne liste que les séances (pas de points ni de statut).

**Décisions** :
1. **robots.txt** : on respecte la lettre et l'intention ; délai de 120 s entre toutes les requêtes vers le domaine ; aucune requête paginée avec `b_start`, même après un `&`.
2. **Stockage** : HTML brut sans interprétation, ingestion séparée et rejouable ([ADR 0001](../../../docs/adr/0001-collecte-html-brut-ingestion-separee.md)).
3. **Format** : `data/raw/deliberations/hannut/<séance>/<slug>.html` (ignoré par git), pages de découverte conservées aussi ; journal `collecte.jsonl`, une ligne par requête (URL, statut HTTP, horodatage, chemin, sha256), qui sert aussi de manifeste et de base de reprise.
4. **Identifiant d'un point** : chemin canonique `hannut/decisions/<séance>/<slug>`. Numéro, statut et matière sont des attributs lus dans la page. Limite assumée : un intitulé corrigé change le slug.
5. **Découverte** : `/decisions` donne les séances, la 1re page du listing (sans `b_start`) donne le point n° 1, puis on suit « Suivant » jusqu'à « N sur N ». Contrôle de complétude contre le nombre annoncé ; un écart est journalisé et la séance marquée incomplète (complément à la main si besoin). Environ 1 + 11 + 317 = 330 requêtes, à peu près 11 h.
6. **Reprise et erreurs** : idempotente (saute ce qui est déjà en 200 au journal) ; erreur réseau ou 5xx réessayée en fin de passe, 2 fois au plus ; 429 ou 403 arrêtent la collecte ; délai mémorisé entre deux exécutions.
7. **Séances en projet** : collecte unique, statut noté ; la séance du 19 nov. 2026 est recollectée avant la démo si elle est passée en « Décision » et s'il reste du temps (environ 1 h 10).
8. **User-Agent** : `SeancePublique-collecte/0.1 (projet de formation; contact: benjamin@lemin.be)`, en clair dans le code (accord de Benj).
9. **Périmètre** : pages de décisions du conseil communal de Hannut uniquement (ni publications, ni pièces jointes, ni hannut.be).
10. **Essai** : séance du 22 janv. 2026 d'abord (22 points, environ 45 min), vérification, puis les 10 autres, au plus tard le 1er déc.
11. **Dépendances** : projet `uv`, `httpx` (requêtes) et `beautifulsoup4` (liens de découverte, puis ingestion).

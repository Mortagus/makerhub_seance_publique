# Écrire et lancer la collecte de Hannut

Type: task
Status: resolved
Blocked by: 01

## Question

Écrire le script décidé par « Conception de la collecte », le tester sur quelques pages, puis lancer la collecte complète de Hannut (environ 10,5 h) **au plus tard le 1er déc.** Résolu quand la collecte est terminée ; la réponse consigne le nombre de séances et de points collectés, les erreurs, l'emplacement du corpus.

## Answer

Collecte complète terminée le 23 nov. 2026 (09:32 à 22:27 UTC), constatée le 29 nov. 2026 dans `bilan.json` (`"state": "done"`) et le journal.

- **11 séances sur 11 complètes, 317 points sur 317** (nombre collecté égal à `<x-meeting-agenda count>` pour chaque séance, aucun problème signalé). Trois séances sont « Projet de décision » (20 nov. 2025, 16 déc. 2025, 19 nov. 2026), les huit autres « Décision ».
- **333 requêtes journalisées** : 330 en 200 (robots, page des décisions, 11 listings, 317 points) et 3 erreurs réseau, toutes rattrapées par les passes de reprise : deux coupures DNS vers 11:17 UTC, un délai de lecture dépassé vers 20:50 UTC. **Aucun 429 ni 403.**
- **Corpus** : `data/raw/deliberations/hannut/` (ignoré par git, environ 12 Mo) : un dossier par séance, `_decouverte/` (robots, décisions, listings), `collecte.jsonl` (journal et manifeste), `collecte.log`, `bilan.json`.
- Les 54 publications (règlements, taxes, ordonnances) ne sont pas collectées : hors de ce ticket.

## Comments

**23 nov. 2026, essai fait.** Script `scripts/collect_deliberations.py` (tests : `tests/test_collect_deliberations.py`, 11 passent). Essai sur la séance du 22 janv. 2026 : 25 requêtes (robots, décisions, listing, 22 points), toutes en 200, 09:32 à 10:16 UTC, aucun 429 ni 403. 22 points sur 22, numéros 1 à 22. Relance sans aucune requête (reprise vérifiée).

Constats sur le HTML brut (différent de la page rendue par le navigateur) : ni « N sur M » sur la page d'un point, ni le nombre de points dans le `<select>` des séances. Le contrôle de complétude s'appuie donc sur `<x-meeting-agenda count="N">` des pages de points ; l'arrêt du parcours, sur « Point N° » égal à ce `count`.

Reste : collecte des 10 autres séances (environ 305 requêtes, un peu plus de 10 h), au plus tard le 1er déc.

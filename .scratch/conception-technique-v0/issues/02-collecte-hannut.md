# Écrire et lancer la collecte de Hannut

Type: task
Status: claimed
Blocked by: 01

## Question

Écrire le script décidé par « Conception de la collecte », le tester sur quelques pages, puis lancer la collecte complète de Hannut (environ 10,5 h) **au plus tard le 1er déc.** Résolu quand la collecte est terminée ; la réponse consigne le nombre de séances et de points collectés, les erreurs, l'emplacement du corpus.

## Comments

**23 nov. 2026, essai fait.** Script `scripts/collect_deliberations.py` (tests : `tests/test_collect_deliberations.py`, 11 passent). Essai sur la séance du 22 janv. 2026 : 25 requêtes (robots, décisions, listing, 22 points), toutes en 200, 09:32 à 10:16 UTC, aucun 429 ni 403. 22 points sur 22, numéros 1 à 22. Relance sans aucune requête (reprise vérifiée).

Constats sur le HTML brut (différent de la page rendue par le navigateur) : ni « N sur M » sur la page d'un point, ni le nombre de points dans le `<select>` des séances. Le contrôle de complétude s'appuie donc sur `<x-meeting-agenda count="N">` des pages de points ; l'arrêt du parcours, sur « Point N° » égal à ce `count`.

Reste : collecte des 10 autres séances (environ 305 requêtes, un peu plus de 10 h), au plus tard le 1er déc.

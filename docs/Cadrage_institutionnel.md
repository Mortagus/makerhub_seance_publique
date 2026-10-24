# Cadrage institutionnel : qui décide quoi ?

> Support du brainstorm « application citoyenne » (voir `Brainstorm_app_citoyenne.md`). Objectif : **clarifier quel niveau de pouvoir décide de quoi**. Brainstorm : rien ici n'est un avis juridique.
>
> **Statut mis à jour** : ce document est devenu **secondaire**. Le thème « écoles communales » n'est plus une limite du périmètre mais un **exemple de démonstration** (l'application ingère tous les ordres du jour et procès-verbaux des communes retenues). Il reste utile pour deux fonctions : l'**orientation entre niveaux de pouvoir** (« cette question relève de la Fédération Wallonie-Bruxelles ») et la compréhension du **glossaire** (pouvoir organisateur, tutelle…). Les sections 3 et 6 décrivent l'exemple des écoles.

**Fiabilité de ce document** : les éléments marqués ✅ ont été recoupés avec au moins une source consultée pendant la session ; ceux marqués ⚠️ sont des **connaissances générales ou des suppositions à vérifier** avant de s'appuyer dessus.

## 1. Le paysage belge en une page

| Niveau | Ce qu'il décide (grandes lignes) | Lien avec notre sujet |
|---|---|---|
| **État fédéral** | Compétences résiduelles : ce qui n'a pas été attribué aux autres niveaux (justice, défense, sécurité sociale, fiscalité nationale…) ✅ | Faible |
| **Communautés** (ici : Communauté française, appelée **Fédération Wallonie-Bruxelles**) | Culture, **enseignement**, matières dites « personnalisables » ✅. Compétences fixées **en fonction de la langue** ✅ | **Fort** : décrets sur l'enseignement, subventions des écoles, statut du personnel |
| **Régions** (ici : Région wallonne) | Compétences **territoriales**, surtout économiques au sens large : économie, emploi, environnement, aménagement du territoire, énergie, logement ✅ ; tutelle sur les pouvoirs locaux ⚠️ | Moyen : cadre légal des communes, bâtiments (énergie, urbanisme) |
| **Provinces** | Niveau intermédiaire ; organisent aussi de l'enseignement ⚠️ | Hors périmètre V0 |
| **Communes** | Services de proximité : voirie communale, état civil, propreté, urbanisme local, **écoles communales** (comme pouvoir organisateur) ⚠️ | **Cœur du projet** |

**Idée-clé** : deux niveaux se superposent sur le même territoire sans être le même : la **Région wallonne** (territoire, économie, environnement…) et la **Communauté française** (personnes, enseignement, culture). Pour l'école, c'est la Communauté qui légifère et la commune qui, si elle organise des écoles, **les gère**.

## 2. Zoom sur la commune : qui fait quoi ?

| Organe | Rôle (version simplifiée) | Ce qu'il produit |
|---|---|---|
| **Conseil communal** | Assemblée élue ; vote notamment budget, comptes, règlements, taxes et **décisions de principe** ⚠️ | Ordre du jour, **procès-verbal**, **délibérations** |
| **Collège communal** | Exécutif (bourgmestre + échevins) ; prépare et exécute les décisions, gère le quotidien ⚠️ | Décisions du collège (publicité variable ⚠️) |
| **Bourgmestre** | Préside le collège ; pouvoirs propres de police administrative ⚠️ | Arrêtés |
| **Directeur général** | Dirige les services sous le contrôle du collège ; chef du personnel ; dans l'enseignement subventionné, agit dans le cadre du **mandat donné par le pouvoir organisateur** ✅ | Documents administratifs |
| **Pouvoir organisateur (PO)** | Pour une école communale, c'est la **commune** qui organise l'école ✅ ; les PO communaux sont représentés par un conseil dédié (Conseil de l'enseignement des communes et des provinces) ✅ | Décisions relatives aux écoles |
| **CPAS, zone de police** | Entités distinctes, avec leurs propres organes ⚠️ | Hors périmètre V0 |

**Question ouverte importante** : pour une école communale, qui décide au sein de la commune ? Le **conseil communal** (en tant que PO), le **collège**, ou une répartition entre les deux selon le type de décision ? Je n'ai pas trouvé de source claire sur ce point précis. **C'est un des points à tracer sur un cas réel** (voir section 5).

## 3. Les écoles communales : quelle question, quel niveau ?

Matrice indicative des questions qu'un citoyen pourrait poser. La colonne « Dans les documents communaux ? » indique ce qu'on peut **attendre** d'un corpus de conseil communal.

| Question du citoyen | Niveau qui décide (probable) | Dans les documents communaux ? |
|---|---|---|
| « Quels travaux dans les écoles communales ? » | Commune ⚠️ | **Oui**, probablement (budgets, marchés) |
| « Que décide la commune pour la cantine, les repas ? » | Commune (si PO) ⚠️ | Probablement |
| « Quelles mesures de sécurité aux abords des écoles ? » | Commune (voirie, police) ⚠️ | Probablement |
| « Comment s'organise l'accueil extrascolaire ? » | Commune, dans un cadre fixé au niveau communautaire ⚠️ | Partiellement |
| « Quelles écoles ou quelles classes ouvre-t-on ? » | PO (commune) dans un cadre communautaire ⚠️ | Partiellement |
| « Quel est le budget alloué aux écoles ? » | Commune (budget) + subventions de la Communauté ⚠️ | Oui pour la part communale |
| « Quelles sont les conditions de travail des enseignants ? » | **Communauté française** ✅ | **Non**, sauf mentions indirectes |
| « Que contient le programme d'enseignement ? » | **Communauté française** ✅ | **Non** |
| « Quand sont les vacances scolaires ? » | **Communauté française** ⚠️ | **Non** |
| « Comment inscrire mon enfant ? » | Cadre communautaire + PO ⚠️ | Partiellement |

**Idée de produit à retenir** : pour les questions de la zone « Non », l'outil ne devrait pas seulement refuser, il pourrait **expliquer quel niveau de pouvoir est compétent** (« Cette question relève de la Fédération Wallonie-Bruxelles, pas de la commune »). Un tel « refus utile » répond directement à ta remarque sur la complexité institutionnelle belge : l'outil aiderait le citoyen à **s'orienter**. À considérer pour la V1 (il suppose une table de correspondance question → niveau, à construire et tester).

## 4. Du processus décisionnel au document

Pour savoir **quels documents indexer**, il faut comprendre comment une décision naît et quelles traces elle laisse. Exemple hypothétique (⚠️ à valider sur un cas réel) : **travaux dans une école communale**.

```
Besoin (école, services)
   → proposition / dossier préparé par l'administration
   → décision du collège (choix du projet, marché public)       [trace : décision du collège ?]
   → budget voté ou modifié par le conseil communal               [trace : délibération]
   → décision du conseil (si requise) + ordre du jour + PV        [trace : ordre du jour, PV, délibération]
   → publication (site communal, Délibérations.be)
   → exécution (traces : marchés, factures — hors corpus)
```

**Conséquences pour la V0** :
- Une même décision peut apparaître dans **plusieurs documents** (ordre du jour, PV, délibération) : prévoir le regroupement.
- Les décisions du **collège** ne sont peut-être pas publiées de la même manière que celles du **conseil** ⚠️. Le corpus V0 pourrait donc se limiter au **conseil communal**, ce qui est une limite à expliciter à l'utilisateur.
- Les budgets et les décisions financières sont souvent des **tableaux**, plus difficiles à indexer que du texte.
- Une décision peut avoir été **modifiée ou abrogée** ensuite (déjà noté pour l'historique).

## 5. Méthode : « tracer une décision » (nouvelle étape de sélection)

Plutôt que de choisir la commune à partir d'une liste, on part du **processus décisionnel réel** :

1. Choisir **un cas concret** lié aux écoles (par exemple un projet de travaux ou une décision sur l'accueil), si possible dans **une commune que tu connais**.
2. **Retrouver chaque étape** : qui a décidé, à quelle date, dans quel organe, avec quel document.
3. Noter pour chaque étape : le document existe-t-il en ligne ? en quel format ? est-il lisible ?
4. Répéter sur **2 ou 3 cas** et **2 ou 3 communes**.

Ce que cela apporte :
- on **valide la compréhension** des rôles (conseil, collège, PO) sur un exemple vrai plutôt que sur un schéma théorique ;
- on voit directement **si le corpus permet de répondre** à une vraie question de citoyen ;
- on obtient les **premières questions du jeu de test**, avec leurs réponses connues.

Cette étape complète la règle des 5 minutes de `Methode_selection_commune.md` : la règle élimine vite les communes inutilisables, « tracer une décision » départage celles qui restent.

## 6. Ce que cela implique pour le périmètre de la V0 (exemple des écoles)

*Section historique : le périmètre V0 actuel est décrit dans `OnePager_projet.md` (toutes les données des communes du scope, classées par thème).*

**Dans le périmètre (proposition)** :
- Thème : **écoles communales** (infrastructure, organisation, accueil, sécurité aux abords, budget communal).
- Source : **décisions du conseil communal** d'une commune wallonne.
- Questions : celles que la commune décide réellement.
- Comportement attendu : **refuser** quand l'information n'est pas dans les documents ; **orienter** (si la table de correspondance est faite) quand la question relève d'un autre niveau.

**Hors périmètre V0** :
- Conditions de travail des enseignants, programmes, calendrier scolaire (Communauté française).
- Décisions du collège si elles ne sont pas publiées de la même façon.
- Autres communes, autres niveaux, enseignement provincial.

## 7. À vérifier

| N° | Point | Comment |
|---|---|---|
| I1 | Qui décide quoi pour une école communale (conseil, collège, PO) | **Partiellement confirmé** à Hélécine : le conseil décide de la réorganisation de l'enseignement (voir `Cas_test_Helecine.md`) ; à confirmer dans d'autres communes |
| I2 | Les décisions du collège sont-elles publiées ? Où ? | **Indice** à Hélécine : le conseil **ratifie** certaines décisions du collège, qui laissent donc une trace ; publication directe des décisions du collège non vérifiée |
| I3 | Répartition exacte des compétences autour de l'accueil extrascolaire et du transport scolaire | Documents officiels (communauté, commune) |
| I4 | Délibérations.be couvre-t-il les décisions du conseil seulement, ou aussi celles du collège ? | Test sur le portail |
| I5 | Statut des provinces et leur rôle dans l'enseignement | Hors V0, à noter |

## 8. Sources consultées pendant la session

- Principes de la répartition des compétences (résiduelles pour le fédéral, attribuées pour les Communautés et Régions ; enseignement aux Communautés) : articles universitaires et du Sénat trouvés par recherche.
- Rôle du directeur général dans l'enseignement subventionné, conseil des pouvoirs organisateurs communaux : Union des Villes et Communes de Wallonie (UVCW) et textes de la Fédération Wallonie-Bruxelles.
- Aucune source n'a été trouvée sur la répartition exacte entre conseil et collège pour les décisions scolaires : à tracer sur le terrain.

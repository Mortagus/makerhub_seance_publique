# Vocabulaire officiel : approche et premiers termes

> Le citoyen visé ne connaît pas le jargon administratif. Or les documents officiels en regorgent. Ce document cadre **comment l'application explique les mots** et amorce une liste de termes, repérés dans 4 documents réels (Hélécine : ordre du jour du 13 déc. 2022, PV des 23 mai et 4 juil. 2023 ; Hannut : PV du 16 déc. 2025 et ordre du jour du 15 oct. 2026, soit environ 36 600 mots).

## 1. Le principe

Un terme difficile apparaît dans une réponse : l'application le **signale** et propose une **explication en langage courant**, clairement séparée de la citation officielle.

```
Citation officielle : « Ratification de la décision prise par le Collège communal… »
Explication (glossaire) : Ratifier, c'est confirmer après coup une décision déjà prise.
```

## 2. Le choix important : d'où vient l'explication ?

| Option | Principe | Pour | Contre |
|---|---|---|---|
| **A. Glossaire maîtrisé** | Une liste de termes avec des définitions écrites et validées par nous | Fiable, vérifiable, pas d'hallucination | Couvre seulement les termes listés ; travail de rédaction |
| **B. Explication générée par le LLM** | Le modèle explique les mots à la volée | Couvre tout | Risque d'inventer ou d'être inexact sur un point juridique |
| **C. Mixte** | Glossaire d'abord ; le LLM explique le reste, avec un avertissement | Bon équilibre | Plus complexe |

**Recommandation provisoire** : **option A pour la V0**. C'est cohérent avec l'angle « citations vérifiables, pas d'invention », et le glossaire peut se constituer à partir du corpus lui-même. Les termes hors glossaire sont affichés tels quels, sans explication inventée.

## 3. Comment constituer la liste

1. **Repérer** les termes fréquents dans le corpus (comptage sur les documents ingérés, comparé à un français courant).
2. **Trier** : garder ce qui est jargon administratif ou juridique.
3. **Rédiger** une définition courte, sans autre jargon, à partir de sources fiables (textes officiels).
4. **Valider** chaque définition (relecture, idéalement par une personne qui connaît le domaine).
5. **Mesurer** : proportion de termes difficiles d'un document qui sont couverts par le glossaire.

## 4. Premiers termes repérés

Fréquences sur l'échantillon de 36 600 mots. Les définitions sont des **propositions à valider** ; celles marquées ✅ se déduisent du contexte des documents, les autres (⚠️) relèvent de connaissances générales.

| Terme | Occurrences | Définition proposée | |
|---|---|---|---|
| subvention | 166 | Aide financière accordée par la commune, par exemple à une association. | ⚠️ |
| délibération | 76 | Décision prise par un organe (le conseil) après discussion, consignée par écrit. | ⚠️ |
| exercice (budgétaire) | 76 | L'année pour laquelle un budget ou des comptes sont établis. | ⚠️ |
| arrêté | 58 | Décision écrite d'une autorité (bourgmestre, gouvernement). | ⚠️ |
| avenant | 39 | Modification d'un contrat ou d'un marché déjà conclu, par exemple des travaux supplémentaires. | ✅ |
| tutelle | 24 | Contrôle exercé par une autorité supérieure (la Région) sur certaines décisions de la commune. | ⚠️ |
| ratification | 13 | Confirmation par le conseil d'une décision déjà prise par le collège. | ✅ |
| dotation | 11 | Somme versée par la commune à un organisme (par exemple la zone de police). | ⚠️ |
| règlement d'ordre intérieur (ROI) | 9 | Règles de fonctionnement d'une instance ou d'un service (par exemple d'une école). | ✅ |
| COPALOC | 5 | Commission paritaire locale : instance de concertation pour l'enseignement. | ✅ |
| huis clos | 2 | Séance non publique, sans le public ni la presse. | ⚠️ |
| modification budgétaire | 3 | Ajustement du budget en cours d'année. | ✅ |
| pouvoir organisateur | 1+ | L'autorité qui organise et gère une école (pour une école communale : la commune). | ✅ |
| CPAS | 21 | Centre public d'action sociale. | ⚠️ |
| RGCC | présent | Règlement général de la comptabilité communale. | ✅ |
| SPW, ORES, SDT… | 11 à 13 | Sigles d'organismes (Service public de Wallonie, gestionnaire de réseau d'énergie…) à vérifier. | ⚠️ |

**Constat** : ces mots sont **très présents** (jusqu'à 166 occurrences pour « subvention » dans 4 documents), ce qui confirme que le vocabulaire est un sujet de fond. Le comptage a aussi fait ressortir des noms propres écrits en majuscules (élus) qui ne sont pas du vocabulaire : à exclure du glossaire.

## 5. Ce que cela implique

- **Fonction** : « Explique-moi ce mot » devient un outil de l'agent (consultation du glossaire).
- **Interface** : un terme du glossaire est repérable dans la réponse (soulignement ou info-bulle).
- **Évaluation** : on peut tester que l'explication fournie est bien celle du glossaire, et que l'agent ne l'invente pas.
- **Travail** : une trentaine de termes bien définis suffit probablement pour la V0 ; la liste s'enrichit avec les communes ajoutées.

## 6. À décider

1. Option A (glossaire maîtrisé) pour la V0 ?
2. Qui valide les définitions ? (le formateur, une personne qui connaît l'administration communale)
3. Niveau de langue visé pour les explications (voir `Persona_citoyen.md`).

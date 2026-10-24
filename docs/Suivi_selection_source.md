# Suivi : sélection de la source de données

> Document de suivi du processus de sélection (commune, thème, source). Mis à jour le 23 octobre 2026. Cadrage de la V0 (périmètre des 6 jours) : `Cadrage_V0.md` ; le one-pager (`OnePager_projet.md`) présente la vision complète. Documents liés : `Methode_selection_commune.md`, `Cadrage_institutionnel.md`, `Cas_test_Helecine.md`, `Comparatif_sources_Helecine_Hannut.md`, `Brainstorm_app_citoyenne.md`.

## 1. Décisions prises

| Sujet | Décision | Statut |
|---|---|---|
| Idée de projet | Application citoyenne sourcée (E5 + A1) | Décidé |
| Niveau d'institution | Une commune wallonne | Décidé |
| Thème | **Pas de thème imposé** : les « écoles communales » servent d'exemple de démonstration ; tous les ordres du jour et procès-verbaux des communes du scope sont ingérés | Décidé |
| Classification | **Liste fixe de thèmes de Délibérations.be** (matières), étiquetage par LLM à l'ingestion | Décidé |
| Fonctions | **Explorer** (thèmes d'une commune), **Suivre** (dernières décisions sur un sujet), **Comprendre** (glossaire) | Décidé |
| Types de documents V0 | Ordres du jour et procès-verbaux du conseil ; autres types plus tard (`Typologie_documents.md`) | Décidé |
| Citoyen visé | Sans présupposé de niveau de connaissance ; ni journalistes spécialisés ni analyse politique | Décidé ; persona à définir (`Persona_citoyen.md`) |
| Vocabulaire | Glossaire maîtrisé proposé pour la V0 (`Glossaire_vocabulaire.md`) | Proposé |
| Utilisateur | Citoyen qui suit un sujet, peu au courant de la vie locale | Décidé |
| Niveau 3 « tendance » | Écarté du MVP, mentionné comme version future | Décidé |
| Serveur MCP | Optionnel, tâche retirable | Décidé |
| Langue | Documents de présentation en français ; prompts des agents en anglais (H7 à tester) | Décidé |
| Méthode de sélection | Validée (règle des 5 minutes, grille pondérée, tracer une décision) | Décidé |
| Source | Sites communaux (PDF) comme base de la V0 ; Délibérations.be en complément | Provisoire |
| Commune | **Hannut d'abord** ; Hélécine mise de côté (voir journal §6, 24 oct. 2026). L'échantillon pourra s'élargir ensuite à d'autres communes avec les mêmes étapes d'extraction et d'analyse. Limite du nombre de communes à fixer et à annoncer au jury | Décidé le 24 oct. 2026 (remplace « Hélécine d'abord », décidé le même jour) |
| Base vectorielle | ChromaDB (vue en cours) | Décidé |
| Interface | HTML/CSS/JS servie par FastAPI (Streamlit écarté pour limiter les nouveautés) | Proposé |
| Registre des communes | Communes wallonnes avec statut disponible / en préparation / non couverte, code Statbel comme identifiant | Proposé |
| Nom du projet | **Séance publique** (dimension nationale, commune comme premier échelon) | Décidé ; disponibilité non vérifiée |
| One-pager | Brouillon dans `OnePager_projet.md`, destiné à Simon | En cours |

## 2. Ce qui a été fait

| Étape | Résultat | Document |
|---|---|---|
| Méthode de sélection rédigée | Étapes, critères, grille, fiche de test | `Methode_selection_commune.md` |
| Longue liste de 15 communes avec populations Statbel 2026 | Faite, non vérifiée quant aux publications | idem |
| Cadrage des niveaux de pouvoir | Fait, avec marqueurs de fiabilité | `Cadrage_institutionnel.md` |
| Test Hélécine, site communal (3 documents) | E1, E2, E3 validés ; chaîne de décisions sur les écoles retrouvée (réorganisation, règlement, repas) | `Cas_test_Helecine.md` |
| Test Hélécine, Délibérations.be | 28 séances listées (oct. 2023 à août 2026) ; **contenu non vérifié** | `Comparatif_sources_Helecine_Hannut.md` |
| Test Hannut, site communal (2 documents) | 19 séances (2025-2026) ; texte exploitable ; nombreux points sur l'enseignement fondamental | idem |
| Test Hannut, Délibérations.be | 10 séances (nov. 2025 à oct. 2026) ; **contenu non vérifié** | idem |
| Contrôle des règles d'accès du portail | API fermée, délai de 120 s dans robots.txt | idem |

## 3. Statut des hypothèses

| N° | Hypothèse | Statut |
|---|---|---|
| H1 | Corpus téléchargeable légalement et proprement | Partiel : techniquement oui, **conditions de réutilisation non lues** |
| H2 | Documents en texte exploitable | **Confirmée** sur 5 documents (Hélécine et Hannut) |
| H3 | Jeu de 20 à 30 questions réalisable à la main | Amorcé : 6 questions candidates pour Hélécine |
| H6 | Formats différents selon le niveau de pouvoir, niveau communal exploitable | Communal exploitable ; comparaison entre niveaux non faite |
| H7 | Prompts en anglais plus fiables qu'en français | Non testée (se teste pendant le développement) |
| H8 | Délibérations.be plus complet que les sites communaux | **Non confirmée** : Hannut, site plus complet ; Hélécine, complémentaires ; contenu du portail non vérifié |
| I1 | Qui décide pour une école communale | Partiellement confirmé (conseil, à Hélécine) |
| I2 | Décisions du collège publiées | Indice : le conseil les ratifie |

## 4. Reste à faire

### Priorité haute (débloque la décision)

| N° | Action | Qui | Durée |
|---|---|---|---|
| A1 | Ouvrir Délibérations.be dans un navigateur (Hélécine puis Hannut), filtrer sur « Enseignement » : le texte des décisions est-il visible ? des pièces sont-elles téléchargeables ? | Benj | 5 à 10 min |
| A2 | Lire les conditions de réutilisation des sites d'Hélécine et de Hannut | Benj ou Claude | 10 min |
| A3 | Vérifier s'il existe des PV d'Hélécine après novembre 2023 | Claude | 5 min |
| A4 | Vérifier les archives de Hannut avant 2025 | Claude | 5 min |

### Priorité moyenne (affine le choix)

| N° | Action | Qui |
|---|---|---|
| B1 | Compter les points relatifs aux écoles sur 5 séances de chaque commune | Claude |
| B2 | Tracer une décision complète sur Hannut (par exemple l'organisation 2026/2027) | Claude |
| B3 | Écrire 5 questions de test par commune avec réponses vérifiées dans les documents | Claude + Benj |
| B4 | Évaluer les données personnelles présentes (désignations du personnel enseignant) | Claude |

### Cadrage produit (nouveau)

| N° | Action | Qui |
|---|---|---|
| D1 | Valider ou corriger le persona (`Persona_citoyen.md`), puis faire 3 courtes conversations de validation | Benj |
| D2 | Récupérer la liste complète des « matières » de Délibérations.be (30 thèmes) et la figer comme liste fixe | Benj ou Claude |
| D3 | Choisir l'option du glossaire (maîtrisé, généré, mixte) et valider une première trentaine de définitions | Benj + Claude |
| D4 | Vérifier le contenu de la rubrique « Publications » de Délibérations.be et le sort des décisions du collège (`Typologie_documents.md`) | Benj ou Claude |
| D5 | Refaire la notation Hélécine / Hannut avec le critère « Exhaustivité et diversité » | Claude |

### Priorité basse

| N° | Action |
|---|---|
| C1 | Tester une troisième commune si Hélécine et Hannut ne départagent pas |
| C2 | Compléter les ⚠️ du cadrage institutionnel (accueil extrascolaire, transport scolaire) |
| C3 | Appliquer l'analyse de sensibilité des poids (tous les poids à 1) |

## 5. Critères d'arrêt (pour ne pas dépasser la demi-journée)

La sélection s'arrête dès que :
1. A1 et A2 sont faits, **et**
2. une commune a un score de faisabilité supérieur d'au moins 5 points **ou** satisfait plus d'indicateurs d'intérêt.

Si rien ne départage les deux communes, on retient **Hannut** si les conditions de réutilisation le permettent (plus de matière sur les écoles), sinon **Hélécine**, en documentant le choix dans le journal de décision.

## 6. Journal des décisions de source

| Date | Décision | Raison |
|---|---|---|
| 23 oct. 2026 | Base de la V0 : PDF des sites communaux ; Délibérations.be en complément | Accès automatisé au portail contraint ; contenu non vérifié |
| 23 oct. 2026 | Commune : encore ouverte entre Hélécine et Hannut | Écart de score trop faible pour trancher, échantillons minuscules |
| 24 oct. 2026 | Commune : **Hélécine d'abord** | Commune de résidence du porteur (vérification des réponses de référence sur place) |
| 24 oct. 2026 (plus tard) | Commune : **Hannut d'abord**, Hélécine mise de côté (remplace la décision précédente) | A1 et A3 faits : PV d'Hélécine seulement 2022-2023 (1 + 9), décisions récentes uniquement sur Délibérations.be (HTML, sans fichier, délai de 120 s). Le porteur veut des données récentes. Le critère « commune de résidence » n'est plus retenu. ⚠️ À vérifier pour Hannut : PV 2026 (pas seulement des ordres du jour), archives avant 2025 (A4), conditions de réutilisation, données personnelles (B4) |

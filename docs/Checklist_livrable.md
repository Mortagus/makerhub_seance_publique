# Checklist du livrable Maker Hub

> Source : `docs/Consignes maker hub_ devIA.docx` (consignes Technobel), extraite le 3 déc. 2026. Les objectifs de compétences évalués sont dans `Grille_competences_Masterbadge.md` ; le calendrier de travail est dans `Plan_implementation.md`. La colonne « Matière existante » indique où puiser, pas un contenu déjà prêt.

## 1. Échéances

- [x] **10 déc.** au plus tard : One Pager soumis (sujet choisi). Source : `OnePager_projet.md` / `.docx`. Fait (confirmé par Benj le 3 déc. 2026).
- [ ] **ven. 11 déc.** : 1re simulation de jury (coach et service d'accompagnement). Il faut une présentation, même provisoire.
- [ ] **mer. 16 déc., avant 16 h** : rendu final dans le dossier SharePoint `DEVIA_Projet` :
  - [ ] version digitale du projet, **en PDF** (le dossier projet ci-dessous) ;
  - [ ] **CV en PDF** ;
  - [ ] **lien vers le dépôt Git** (public à cette date : E12).
- [ ] **mer. 16 déc.** : 2e simulation de jury.
- [ ] **ven. 18 déc.** : jury (présentation des points clés du projet).
- [x] Tout au long du Maker Hub : **au moins 3 rendez-vous de suivi par semaine** avec le coach, inscrits dans le planning (deux plages si 40 min). Inscriptions faites (confirmé par Benj le 3 déc. 2026).

Le jury lit les PDF **sur tablette** : le dossier doit se suffire à lui-même (captures plutôt que « voir la démo », liens cliquables, pas de dépendance à un fichier local).

## 2. Dossier projet (contenu minimum)

| Partie | Ce qui est demandé | Matière existante |
|---|---|---|
| **Présentation du projet** | [ ] problème à résoudre · [ ] utilisateurs visés · [ ] objectif · [ ] intérêt de l'IA dans la solution | `OnePager_projet.md`, `Persona_citoyen.md`, `Cadrage_institutionnel.md` |
| **Périmètre réalisé** | [ ] fonctionnalités prévues · [ ] fonctionnalités réellement développées · [ ] hors périmètre · [ ] **un parcours utilisateur principal** · [ ] **critères pour vérifier qu'il fonctionne** | `Cadrage_V0.md`, `Analyse_fonctionnelle.md`, scénario de test de `CLAUDE.md`, statuts de `Plan_implementation.md` |
| **Données utilisées** | [ ] origine · [ ] nature et format · [ ] préparation ou nettoyage · [ ] **exemples fictifs ou anonymisés** · [ ] précautions sur les données sensibles | `Typologie_documents.md`, `Comparatif_sources_Helecine_Hannut.md`, `Methode_selection_commune.md`, `Guide_collecte_serveur.md`, ingestion (E1) |
| **Solution technique et IA** | [ ] **schéma simple de l'architecture** · [ ] technologies · [ ] modèle ou service IA retenu **et justification** · [ ] échanges application ↔ données ↔ composant IA | `Conception_technique.md`, `docs/adr/`, note de choix du modèle (E13), schémas prévus en E15 |
| **Réalisation** | [ ] fonctionnalités principales **avec captures d'écran** · [ ] explication des traitements importants · [ ] **lien vers le dépôt** · [ ] **distinguer ce qui fonctionne de ce qui est simulé** | interface (E8), coulisses, Vérifier ; vérification des citations (E3), agent (E4-E5) |
| **Tests et évaluation de l'IA** | [ ] cas de test · [ ] résultats attendus et obtenus · [ ] réussites **et échecs** · [ ] comment la qualité des réponses a été appréciée · [ ] limites observées | jeu de test, script d'évaluation (E6), résumés `eval/resumes/` et jugements à la main (E13) |
| **Bilan et perspectives** | [ ] difficultés rencontrées · [ ] solutions apportées · [ ] limites connues · [ ] améliorations prioritaires · [ ] bilan des apprentissages | `Reprise.md` (historique), relectures dans `.scratch/`, `Cadrage_V0.md` §6 « Après le jury », `Idees_projets_complementaires.md` |

## 3. Points d'attention propres à Séance publique

- [ ] **Données sensibles** : les délibérations publiques peuvent nommer des personnes (agents, citoyens, élus). Dire ce qu'on en fait, et utiliser des extraits où ce n'est pas le cas, ou anonymisés, dans le dossier.
- [ ] **Fonctionnel ou simulé** : dire explicitement ce qui tourne réellement (corpus, index, agent réel, citations vérifiées) et ce qui ne l'est pas (faux client des tests, couverture limitée à quelques communes, bonus non faits).
- [ ] **Échecs** : les montrer avec leurs chiffres (cas ratés de l'évaluation, refus abusifs, vulnérabilité d'injection par le corpus documentée dans la note sécurité).
- [ ] **Coûts** : journal des coûts et plafond, coût total des campagnes.
- [ ] Le dépôt public ne contient ni corpus, ni index, ni `.env`, ni résultats bruts d'évaluation (vérification d'E12).

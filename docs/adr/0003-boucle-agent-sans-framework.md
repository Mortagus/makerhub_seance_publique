# Boucle d'agent écrite à la main, sans framework d'agent

Statut : accepté (19 nov. 2026, carte « Conception technique de la V0 » ; forme précisée le 23 nov. 2026 par le ticket « Agent et ses 4 outils minces »)

L'agent est une boucle écrite à la main avec le SDK Python d'Anthropic et Pydantic : au plus 4 tours avec outils, puis une réponse finale contrainte par les sorties structurées (`output_config.format`) sur une union discriminée, validée par Pydantic. Pas de LangChain, LlamaIndex, LangGraph ni SDK d'agent. Le client LLM est une dépendance injectée avec deux adapters : Anthropic, et un faux client scripté pour les tests.

Raison : c'est un projet de formation ; Benj doit pouvoir expliquer chaque ligne au jury (objectif de la grille : agent et appel d'outils). Une boucle à 4 outils minces tient en peu de code, alors qu'un framework ajoute des abstractions à apprendre, des versions qui bougent vite et du comportement caché (relances, prompts implicites) qui gênerait la vérification des citations, le budget de tours, le plafond de dépense et la `Trace` des coulisses. Le fournisseur est imposé (Anthropic seul), donc l'abstraction multi-fournisseurs d'un framework ne sert à rien.

Conséquences : la gestion des tours, des erreurs d'outils, du budget, du repli si `output_config.format` ne se combine pas avec les outils, et plus tard de l'historique (bonus V0+) est à écrire et à tester soi-même. Le faux client permet de tester tout cela sans crédit. Passer plus tard à un framework demanderait de réécrire l'orchestrateur et ses tests.

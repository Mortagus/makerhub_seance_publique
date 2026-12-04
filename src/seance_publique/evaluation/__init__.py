"""Evaluation of the agent on the test set (Conception_technique.md §9, ticket 11).

`seance-publique evaluer` runs a campaign: every case of `eval/jeu_de_test.toml`
goes through `Agent.repondre`, the traps of `eval/pieges.toml` are added to the
tool results, and each run is measured automatically. Hand judgements are
asked in the terminal (`--juger`) and their rates added to the summary.
"""

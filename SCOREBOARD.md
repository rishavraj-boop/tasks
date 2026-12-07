# OriginBench 30-Task Scoreboard

7 models evaluated across 30 tasks (Trivial / Easy / Medium / Hard / Expert).
Scores are the **best** reward across all attempts per task-model pair.

## Best Score per Task x Model

| # | Task | Tier | opus-5.5 | fable-5.1 | gemini-4-neon | grok-4.7 | muse-spark-1.3 | muse-wonder-1.0 | sol-6.1 |
|---|------|------|------|------|------|------|------|------|------|
| 1 | w-voluptuous-0.14.0-to-0.16.0 | Trivial | **1.000** | **1.000** | **1.000** | ERR | **1.000** | ERR | **1.000** |
| 2 | click-8.3.0-to-8.3.1 | Trivial | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** |
| 3 | click-8.4.1-to-8.4.2 | Trivial | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** |
| 4 | dacite-v1.8.1-to-v1.9.0 | Trivial | **1.000** | **1.000** | **1.000** | ERR | **1.000** | **1.000** | **1.000** |
| 5 | cattrs-v25.3.0-to-v26.1.0 | Easy | 0.000 | **1.000** | **1.000** | **1.000** | 0.000 | **1.000** | **1.000** |
| 6 | w-box-7.0.0-to-7.4.0 | Easy | **1.000** | **1.000** | **1.000** | ERR | **1.000** | ERR | **1.000** |
| 7 | w-tabulate-v0.8.10-to-v0.10.0 | Easy | **1.000** | **1.000** | **1.000** | ERR | 0.000 | ERR | **1.000** |
| 8 | w-typer-0.26.2-to-0.27.1 | Easy | **1.000** | ERR | **1.000** | ERR | **1.000** | ERR | **1.000** |
| 9 | dplyr-v121-release | Easy | **1.000** | **1.000** | 0.995 | 0.000 | ERR | 0.995 | 0.993 |
| 10 | zigimg-v017-release | Easy | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** |
| 11 | gosqlx-parity | Medium | **1.000** | **1.000** | **1.000** | ERR | **1.000** | ERR | **1.000** |
| 12 | ygo-textformat-parity | Medium | 0.000 | ERR | 0.000 | ERR | 0.000 | ERR | 0.000 |
| 13 | posthorn-v2-hard | Medium | ERR | 0.991 | 0.990 | 0.982 | 0.991 | ERR | 0.990 |
| 14 | task-strata-restore | Medium | **1.000** | **1.000** | **1.000** | ERR | **1.000** | **1.000** | **1.000** |
| 15 | zod-v46-release | Medium | 0.962 | ERR | 0.968 | ERR | 0.925 | ERR | 0.945 |
| 16 | jq-v182-release | Hard | 0.995 | 0.981 | 0.997 | **1.000** | ERR | 0.890 | 0.992 |
| 17 | jsoup-v123-release | Hard | 0.832 | ERR | 0.815 | 0.674 | 0.657 | ERR | 0.792 |
| 18 | cookcli-server-leaks | Hard | **1.000** | **1.000** | **1.000** | ERR | ERR | **1.000** | **1.000** |
| 19 | nginx-formatter-parity | Hard | **1.000** | **1.000** | **1.000** | ERR | 0.000 | ERR | **1.000** |
| 20 | skillscript-lint-port | Hard | **1.000** | ERR | **1.000** | 0.000 | 0.000 | ERR | 0.000 |
| 21 | langchain-structured-agent | Hard | **1.000** | **1.000** | **1.000** | **1.000** | **1.000** | ERR | **1.000** |
| 22 | markdig-v142-release | Hard | 0.884 | ERR | 0.850 | 0.585 | 0.501 | ERR | 0.774 |
| 23 | ocamlformat-v029-release | Expert | 0.834 | ERR | 0.855 | 0.675 | 0.665 | ERR | 0.806 |
| 24 | ormolu-v090-release | Expert | 0.883 | 0.814 | 0.882 | 0.825 | 0.683 | ERR | 0.844 |
| 25 | minijinja-v302-release | Expert | 0.932 | ERR | 0.930 | 0.842 | 0.841 | ERR | 0.911 |
| 26 | cli11-v272-release | Expert | 0.890 | 0.943 | 0.967 | 0.946 | ERR | 0.860 | **1.000** |
| 27 | headscale-magicdns | Expert | **1.000** | ERR | **1.000** | 0.000 | 0.000 | 0.000 | **1.000** |
| 28 | oasdiff-parity | Expert | **1.000** | **1.000** | **1.000** | ERR | 0.000 | ERR | 0.000 |
| 29 | rich-parity | Expert | **1.000** | **1.000** | **1.000** | **1.000** | 0.000 | ERR | **1.000** |
| 30 | jsonargparse-v452-release | Expert | 0.996 | 0.998 | 0.988 | 0.916 | 0.887 | ERR | 0.968 |

## Summary by Model

| Metric | opus-5.5 | fable-5.1 | gemini-4-neon | grok-4.7 | muse-spark-1.3 | muse-wonder-1.0 | sol-6.1 |
|--------|------|------|------|------|------|------|------|
| Tasks scored | 29/30 | 21/30 | 30/30 | 18/30 | 26/30 | 11/30 | 30/30 |
| Perfect (1.0) | 18/29 | 16/21 | 18/30 | 7/18 | 10/26 | 7/11 | 17/30 |
| Best >= 0.95 | 21/29 | 19/21 | 24/30 | 8/18 | 11/26 | 8/11 | 21/30 |
| Best >= 0.80 | 27/29 | 21/21 | 29/30 | 12/18 | 14/26 | 10/11 | 25/30 |
| Mean of best | 0.904 | 0.987 | 0.941 | 0.747 | 0.621 | 0.886 | 0.867 |
| Total cost ($) | $570 | $849 | $758 | $564 | $0 | $0 | $94 |

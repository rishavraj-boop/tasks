# OriginBench 30-Task Scoreboard

7 models evaluated across 30 tasks (Easy / Medium / Hard / Expert).
Scores are the **best** reward across all attempts per task-model pair.

## Best Score per Task x Model

| # | Task | Tier | opus-5.5 | fable-5.1 | gemini-4-neon | grok-4.7 | muse-spark-1.3 | muse-wonder-1.0 | sol-6.1 |
|---|------|------|------|------|------|------|------|------|------|
| 1 | argparse-v31-release | Easy | 0.994 | **1.000** | **1.000** | 0.994 | 0.975 | 0.974 | **1.000** |
| 2 | cmarkit-v040-release | Easy | 0.956 | 0.956 | 0.956 | 0.956 | 0.975 | **1.000** | **1.000** |
| 3 | fluid-v241-release | Easy | 0.993 | 0.993 | 0.996 | 0.000 | 0.947 | 0.851 | 0.997 |
| 4 | megaparsec-v983-release | Easy | **1.000** | **1.000** | **1.000** | ERR | 0.998 | ERR | 0.938 |
| 5 | ron-v0123-release | Easy | **1.000** | **1.000** | **1.000** | **1.000** | 0.997 | ERR | **1.000** |
| 6 | cmj-v026-release | Medium | 0.994 | **1.000** | 0.971 | 0.000 | 0.844 | 0.000 | 0.954 |
| 7 | cmdliner-v200-release | Medium | 0.888 | 0.938 | 0.956 | 0.000 | 0.760 | 0.800 | 0.956 |
| 8 | fmt-v1220-release | Medium | 0.825 | **1.000** | **1.000** | 0.000 | 0.816 | 0.938 | 0.938 |
| 9 | gosqlx-parity | Medium | **1.000** | **1.000** | **1.000** | ERR | **1.000** | ERR | **1.000** |
| 10 | tomlyn-v2111-release | Medium | 0.958 | ERR | 0.958 | 0.866 | 0.884 | ERR | 0.884 |
| 11 | ygo-textformat-parity | Medium | 0.000 | ERR | 0.000 | ERR | 0.000 | ERR | 0.000 |
| 12 | zod-v46-release | Medium | 0.962 | ERR | 0.968 | ERR | 0.925 | ERR | 0.945 |
| 13 | comrak-v059-release | Hard | 0.912 | 0.909 | 0.947 | 0.000 | 0.807 | 0.768 | 0.930 |
| 14 | cookcli-server-leaks | Hard | **1.000** | **1.000** | **1.000** | ERR | ERR | **1.000** | **1.000** |
| 15 | gjf-v137-release | Hard | 0.975 | 0.975 | 0.991 | 0.000 | 0.825 | 0.925 | 0.966 |
| 16 | hct-v081-release | Hard | 0.998 | **1.000** | **1.000** | 0.006 | ERR | 0.927 | 0.998 |
| 17 | jaq-v312-release | Hard | **1.000** | ERR | **1.000** | 0.988 | ERR | 0.925 | **1.000** |
| 18 | jsoup-v123-release | Hard | 0.832 | ERR | 0.815 | 0.674 | 0.657 | ERR | 0.792 |
| 19 | langchain-structured-agent | Hard | **1.000** | **1.000** | **1.000** | ERR | **1.000** | ERR | **1.000** |
| 20 | nginx-formatter-parity | Hard | **1.000** | **1.000** | **1.000** | ERR | 0.000 | ERR | **1.000** |
| 21 | re-v1140-release | Hard | 0.990 | ERR | **1.000** | 0.870 | 0.944 | ERR | 0.990 |
| 22 | skillscript-lint-port | Hard | **1.000** | ERR | **1.000** | 0.000 | 0.000 | ERR | 0.000 |
| 23 | sqlp-v062-release | Hard | 0.985 | ERR | 0.996 | ERR | 0.912 | ERR | 0.976 |
| 24 | toml11-v440-release | Hard | **1.000** | ERR | 0.995 | ERR | 0.000 | ERR | **1.000** |
| 25 | cli11-v272-release | Expert | 0.890 | 0.943 | 0.967 | 0.946 | ERR | 0.860 | **1.000** |
| 26 | headscale-magicdns | Expert | **1.000** | ERR | **1.000** | 0.000 | 0.000 | 0.000 | **1.000** |
| 27 | minijinja-v302-release | Expert | 0.932 | ERR | 0.930 | 0.842 | 0.841 | ERR | 0.911 |
| 28 | oasdiff-parity | Expert | **1.000** | **1.000** | **1.000** | ERR | 0.000 | ERR | 0.000 |
| 29 | ormolu-v090-release | Expert | 0.883 | 0.814 | 0.882 | 0.825 | 0.683 | ERR | 0.844 |
| 30 | rich-parity | Expert | **1.000** | **1.000** | **1.000** | **1.000** | 0.000 | ERR | **1.000** |

## Summary by Model

| Metric | opus-5.5 | fable-5.1 | gemini-4-neon | grok-4.7 | muse-spark-1.3 | muse-wonder-1.0 | sol-6.1 |
|--------|------|------|------|------|------|------|------|
| Tasks scored | 30/30 | 19/30 | 30/30 | 20/30 | 26/30 | 13/30 | 30/30 |
| Perfect (1.0) | 12/30 | 12/19 | 15/30 | 2/20 | 2/26 | 2/13 | 12/30 |
| Best >= 0.95 | 22/30 | 15/19 | 25/30 | 5/20 | 6/26 | 3/13 | 19/30 |
| Best >= 0.80 | 29/30 | 19/19 | 29/30 | 10/20 | 16/26 | 10/13 | 26/30 |
| Mean of best | 0.932 | 0.975 | 0.944 | 0.498 | 0.646 | 0.767 | 0.867 |
| Total cost ($) | $731 | $999 | $966 | $541 | $0 | $0 | $113 |

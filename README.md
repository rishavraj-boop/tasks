# OriginBench Tasks

30 coding tasks evaluated across 7 frontier models.

## Structure

```
tasks/
  Trivial/        # 4 tasks
  Easy/           # 6 tasks
  Medium/         # 5 tasks
  Hard/           # 7 tasks
  Expert/         # 8 tasks
    <task-name>/
      task.toml         # task configuration
      instruction.md    # task prompt
      tests/            # evaluation test suite
      solution/         # reference solution
      environment/      # Docker environment + repo snapshot

results/
  <task-name>/
    <model>/
      run_N/
        result.json     # scores, cost, timing, eval metrics
        job.log         # full execution log
        config.json     # run configuration
        lock.json       # timing metadata

SCOREBOARD.md           # summary table of best scores
scoreboard.json         # machine-readable results
```

## Tasks

| # | Task | Tier |
|---|------|------|
| 1 | w-voluptuous-0.14.0-to-0.16.0 | Trivial |
| 2 | click-8.3.0-to-8.3.1 | Trivial |
| 3 | click-8.4.1-to-8.4.2 | Trivial |
| 4 | dacite-v1.8.1-to-v1.9.0 | Trivial |
| 5 | cattrs-v25.3.0-to-v26.1.0 | Easy |
| 6 | w-box-7.0.0-to-7.4.0 | Easy |
| 7 | w-tabulate-v0.8.10-to-v0.10.0 | Easy |
| 8 | w-typer-0.26.2-to-0.27.1 | Easy |
| 9 | dplyr-v121-release | Easy |
| 10 | zigimg-v017-release | Easy |
| 11 | gosqlx-parity | Medium |
| 12 | ygo-textformat-parity | Medium |
| 13 | posthorn-v2-hard | Medium |
| 14 | task-strata-restore | Medium |
| 15 | zod-v46-release | Medium |
| 16 | jq-v182-release | Hard |
| 17 | jsoup-v123-release | Hard |
| 18 | cookcli-server-leaks | Hard |
| 19 | nginx-formatter-parity | Hard |
| 20 | skillscript-lint-port | Hard |
| 21 | langchain-structured-agent | Hard |
| 22 | markdig-v142-release | Hard |
| 23 | ocamlformat-v029-release | Expert |
| 24 | ormolu-v090-release | Expert |
| 25 | minijinja-v302-release | Expert |
| 26 | cli11-v272-release | Expert |
| 27 | headscale-magicdns | Expert |
| 28 | oasdiff-parity | Expert |
| 29 | rich-parity | Expert |
| 30 | jsonargparse-v452-release | Expert |

## Models Evaluated

| Model | Provider |
|-------|----------|
| opus-5.5 | Anthropic |
| fable-5.1 | Anthropic |
| gemini-4-neon | Google |
| grok-4.7 | xAI |
| muse-spark-1.3 | Muse |
| muse-wonder-1.0 | Muse |
| sol-6.1 | OpenAI |

See [SCOREBOARD.md](SCOREBOARD.md) for the full results matrix.

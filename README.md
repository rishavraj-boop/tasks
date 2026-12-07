# OriginBench Tasks

30 coding tasks evaluated across 7 frontier models.

## Structure

```
tasks/
  Easy/           # 5 tasks
  Medium/         # 7 tasks
  Hard/           # 12 tasks
  Expert/         # 6 tasks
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

| # | Task | Tier | Category |
|---|------|------|----------|
| 1 | argparse-v31-release | Easy | Release |
| 2 | cmarkit-v040-release | Easy | Release |
| 3 | fluid-v241-release | Easy | Release |
| 4 | megaparsec-v983-release | Easy | Release |
| 5 | ron-v0123-release | Easy | Release |
| 6 | cmj-v026-release | Medium | Release |
| 7 | cmdliner-v200-release | Medium | Release |
| 8 | fmt-v1220-release | Medium | Release |
| 9 | gosqlx-parity | Medium | Parity |
| 10 | tomlyn-v2111-release | Medium | Release |
| 11 | ygo-textformat-parity | Medium | Parity |
| 12 | zod-v46-release | Medium | Release |
| 13 | comrak-v059-release | Hard | Release |
| 14 | cookcli-server-leaks | Hard | Fix |
| 15 | gjf-v137-release | Hard | Release |
| 16 | hct-v081-release | Hard | Release |
| 17 | jaq-v312-release | Hard | Release |
| 18 | jsoup-v123-release | Hard | Release |
| 19 | langchain-structured-agent | Hard | Feature |
| 20 | nginx-formatter-parity | Hard | Parity |
| 21 | re-v1140-release | Hard | Release |
| 22 | skillscript-lint-port | Hard | Port |
| 23 | sqlp-v062-release | Hard | Release |
| 24 | toml11-v440-release | Hard | Release |
| 25 | cli11-v272-release | Expert | Release |
| 26 | headscale-magicdns | Expert | Feature |
| 27 | minijinja-v302-release | Expert | Release |
| 28 | oasdiff-parity | Expert | Parity |
| 29 | ormolu-v090-release | Expert | Release |
| 30 | rich-parity | Expert | Parity |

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

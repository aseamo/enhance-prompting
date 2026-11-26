# Model Routing Decision Matrix

Choosing the right model tier and delegation mode compounds the savings from `AGENTS.md` by ensuring frontier reasoning rates are spent on architecture—not mechanical file searches or test reruns.

| Workload Type | Recommended Mode | Planner / Executor Pairing | Why |
| :--- | :--- | :--- | :--- |
| **Feature work, multi-file bug fixes, refactors** | **Orchestrator** / `opusplan` | Frontier Planner (`Gemini 4 Carbon`/`Neon` or `Claude Opus 5.5`) + Fast Executor (`Gemini 4 Hydrogen` or `Claude Sonnet 5.5`) | Planner designs once and reviews; fast executor runs edits and tests at a fraction of planner quota. |
| **Boilerplate, unit tests, lint fixes, scripts** | **Fast Standalone** (`Low` / `Medium`) | `Gemini 4 Hydrogen` or `Claude Sonnet 5.5` / `Haiku` | No separate planning handoff needed; lowest cost and latency. |
| **Concurrency bugs, distributed architecture, migrations** | **Frontier Standalone** (`High` / `Extra`) | `Gemini 4 Neon`, `Gemini 4 Carbon`, or `Claude Opus 5.5` | Maximum reasoning depth at every intermediate step prevents subtle regressions. |
| **Broad exploration (5+ files) or log/doc triage** | **Disposable Subagent** | `research` / `Explore` subagent returning `<150` words + `file:line` pointers | Keeps 10K–40K tokens of raw file reads out of the main conversation history. |
| **1–3 targeted file lookups** | **Direct Batched Reads** | Main agent (`L1-L35` + range reads in 1 parallel turn) | Avoids ~10K+ subagent cold-start overhead. |

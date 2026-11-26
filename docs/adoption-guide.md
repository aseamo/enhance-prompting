# Adoption Guide

How you roll out `enhance-prompting` depends on whether you are starting a fresh repository or tightening token usage and code safety in an established codebase. Both paths are **100% stateless** and create zero extra tracking files in your projects.

---

## Path 1: Personal Global Default (Zero Repo Footprint)

If you work across many projects, scripts, and daily chats and do not want to modify any repository:

1. Install [`AGENTS.md`](../AGENTS.md) globally (`./scripts/install.ps1` or `./scripts/install.sh`).
2. Enable **Orchestrator** / **`opusplan`** model routing in your client settings.

**Result**: Every prompt benefits from header+range reads, parallel batching, `-q` test flags, pushback gates, and BLUF summaries—with **zero files added** to any codebase.

---

## Path 2: Team Rollout in a Repository (Greenfield or Brownfield)

### Phase 1 — Quiet CLI & Targeted Reads (Day 1)
- Commit [`AGENTS.md`](../AGENTS.md) at the repository root so every teammate's AI agent follows the same rules automatically.
- Document your repo's quiet test command (see [`references/cli-quiet-flags.md`](../references/cli-quiet-flags.md)) so passing runs never flood chat history.

### Phase 2 — Model Split & Subagent Hygiene
- Configure team defaults for **Orchestrator** / **`opusplan`** (see [`references/model-routing-matrix.md`](../references/model-routing-matrix.md)) so frontier models plan and review while fast models run mechanical edits and checks.
- Use `research` / `Explore` subagents only for `5+` file sweeps or noisy log triage.

### Phase 3 — Compliance & Verification Gates
- Keep the **Intent & Pushback Gate** active so agents flag security, financial, or data-integrity conflicts upfront instead of silently weakening tests or burning reasoning tokens.
- Use the explicit `"Quick PoC / prototype"` phrase whenever you intentionally want to skip pushback for throwaway experiments.

---

## Adoption Anti-Patterns to Avoid

- **Bloating `AGENTS.md` past 400 tokens**: Every line in an always-on rule is multiplied across every turn of every session. Keep rules compact and move reference tables into `skills/` or `references/`.
- **Spawning subagents for 1–2 files**: Subagents pay ~10K+ startup tokens; use direct batched `L1-L35` + range reads for small lookups.
- **Re-running full verbose test suites on every edit**: Pass `-q` / `--bail` first and re-run only the failing test with `-vv`.

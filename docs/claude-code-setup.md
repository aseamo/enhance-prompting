# Using `enhance-prompting` with Claude Code

Claude Code reads `CLAUDE.md` files automatically and supports progressive `SKILL.md` skills and `Explore` subagents.

---

## Setup

### Option 1: Project-Level (`CLAUDE.md` + `@AGENTS.md`)

1. Copy [`AGENTS.md`](../AGENTS.md) and [`CLAUDE.md`](../CLAUDE.md) (which contains `@AGENTS.md`) into your repository root.
2. Install the progressive skills into `.claude/skills/` or globally:
   ```bash
   npx skills add aseamo/enhance-prompting
   ```

### Option 2: Global Personal Install (`~/.claude/CLAUDE.md`)

Copy the contents of [`AGENTS.md`](../AGENTS.md) (or [`templates/AGENTS.with-second-brain.md`](../templates/AGENTS.with-second-brain.md)) into `~/.claude/CLAUDE.md` so all Claude Code sessions obey the Lean-Loop & High-Signal protocol automatically.

---

## Recommended Claude Code Configuration

- **Model Routing (`opusplan`)**: Run `/model opusplan` so Opus handles architecture/planning while Sonnet executes edits and test runs—delivering the same multi-model savings as Antigravity's `Orchestrator`.
- **Subagent Mapping**: Claude Code maps Stage 4 (`5+` file sweeps) to its built-in `Explore` / `Task` subagents (which run on lighter models and keep raw file reads out of your main context window).
- **Prompt Caching**: Keeping `AGENTS.md` / `CLAUDE.md` static at the top of context preserves Anthropic's prefix cache across turns (up to 90% discount on cached reads).
- **Compaction**: Run `/compact Keep current plan, target file:line pointers, and test status` after exploration phases.

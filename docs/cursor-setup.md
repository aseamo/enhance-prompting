# Using `enhance-prompting` with Cursor

Cursor natively supports `AGENTS.md` at the repository root as well as `.cursor/rules/*.mdc` and `.cursor/skills/`.

---

## Setup

### Option 1: Repository `AGENTS.md` (Zero Lock-In)

Drop [`AGENTS.md`](../AGENTS.md) into the root of your project. Cursor automatically injects it into Composer/Agent sessions, and it remains 100% compatible with Antigravity, Codex, and Claude Code.

### Option 2: `.cursor/rules/lean-loop.mdc` + `.cursor/skills/`

If you prefer Cursor-native `.mdc` rules:

1. Create `.cursor/rules/lean-loop.mdc` with `alwaysApply: true` and paste the compact `AGENTS.md` (~350 tokens) inside.
2. Copy [`skills/`](../skills/lean-loop-execution/SKILL.md) into `.cursor/skills/` so longer checklists load on demand rather than bloating every rule turn.

---

## Cursor Workflow Tips

- **Start fresh Composer threads often**: When `.agents/memory/STATE.md` is enabled for a project, start a new Composer tab after each feature slice instead of dragging a 30-turn thread.
- **Pass `@Files` selectively**: Use `@` on the target file or symbol rather than `@Codebase` / `@Folder` on every follow-up prompt so the agent uses targeted grep + line-range reads.
- **Ask for diffs, not full re-writes**: The protocol's BLUF + link delivery keeps Composer responses crisp; say *"show full code"* anytime you want inline copy-pasteable blocks.

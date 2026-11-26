# Getting Started with `enhance-prompting`

`enhance-prompting` works with any AI coding agent that supports `AGENTS.md`, `CLAUDE.md`, or `SKILL.md` Markdown instructions.

---

## Quick Start (Any Agent)

### 1. Clone or Install via Skills CLI

Install the 2 progressive skills in one command with the open [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add aseamo/enhance-prompting
```

Or clone the repository directly to install the global `AGENTS.md` rule:

```bash
git clone https://github.com/aseamo/enhance-prompting.git
```

### 2. Install the Stateless Protocol (`AGENTS.md`)

Run the included installer from the cloned directory to write `~/.gemini/config/AGENTS.md` (backing up any existing file to `AGENTS.md.bak`):

- **Windows (PowerShell)**:
  ```powershell
  .\scripts\install.ps1
  ```
- **macOS / Linux (Bash)**:
  ```bash
  ./scripts/install.sh
  ```

Pass `-Target "<path>"` (PowerShell) or `--target "<path>"` (Bash) to install to a custom rule path (for example `~/.claude/CLAUDE.md` or a specific project root).

---

## Minimal vs. Full Setup

### Minimal (Highest ROI in 30 Seconds)
1. Install [`AGENTS.md`](../AGENTS.md) (~350 tokens, completely stateless—writes zero extra files).
2. Switch your model selector to **Orchestrator** (Antigravity) or **`opusplan`** (Claude Code) so a fast executor handles file searches and test loops.

### Full Setup (Protocol + Progressive Skills + References)
1. Install [`AGENTS.md`](../AGENTS.md) globally or per repository.
2. Add the two progressive skills (`lean-loop-execution`, `high-signal-delivery`) and [`references/`](../references/cli-quiet-flags.md) so detailed checklists load on demand without inflating always-on rules.

---

## Keeping Long Sessions Lean

- **Compact after discovery**: Run `/compact Keep target file paths, architecture decisions, and failing test names` right after finishing exploration.
- **Offload side lookups**: Use `/btw <question>` (in Antigravity) for read-only questions so they stay out of your main conversation history.
- **Start fresh on new tasks**: When switching to an unrelated feature or bug, open a fresh chat so Turn 1 does not pay to re-send stale diffs and logs.

---

## Rule & Skill Anatomy

Every skill in [`skills/`](../skills/lean-loop-execution/SKILL.md) uses progressive disclosure: only `name` and `description` load at startup, while the full workflow loads on demand:

```text
YAML frontmatter (name, description)
├── Overview               -> Why this workflow saves tokens/improves quality
├── When to Use            -> Exact activation triggers
├── Core Process           -> Concrete rules (batching, L1-L35+range, -q/-vv, BLUF)
├── Common Rationalizations-> Excuses agents make + direct rebuttals
├── Red Flags              -> Anti-patterns to catch mid-turn
└── Verification           -> Exit checks before reporting completion
```

For host-specific instructions, see [Antigravity](antigravity-setup.md), [Claude Code](claude-code-setup.md), [Cursor](cursor-setup.md), or [Codex, Copilot & Other Hosts](codex-copilot-other-hosts.md).

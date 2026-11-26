# Getting Started with `enhance-prompting`

`enhance-prompting` works with any AI coding agent that supports `AGENTS.md`, `CLAUDE.md`, or `SKILL.md` Markdown instructions.

---

## Quick Start (Any Agent)

### 1. Clone or Install via Skills CLI

Install all 3 progressive skills in one command with the open [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add aseamo/enhance-prompting
```

Or clone the repository directly to install the global `AGENTS.md` rule and templates:

```bash
git clone https://github.com/aseamo/enhance-prompting.git
```

### 2. Choose Your Mode

| Setup Mode | What Gets Installed | Best For |
| :--- | :--- | :--- |
| **Stateless Protocol Only (Default)** | Global `AGENTS.md` (~350 tokens) + optional `skills/` | Everyday Q&A, single-session bug fixes, and zero repo footprint |
| **Protocol + Opt-In Second Brain** | Global `AGENTS.with-second-brain.md` + `<project>/.agents/memory/` | Multi-session projects where fresh chats must retain state & ADRs |

Run the included installer from the cloned directory:

- **Windows (PowerShell)**:
  ```powershell
  .\scripts\install.ps1
  ```
- **macOS / Linux (Bash)**:
  ```bash
  ./scripts/install.sh
  ```

Pass `-WithSecondBrainLock -InitProjectBrain "<project-path>"` (PowerShell) or `--with-second-brain-lock --init-project-brain "<project-path>"` (Bash) to initialize an isolated `.agents/memory/` vault inside a specific project.

---

## Minimal vs. Full Lifecycle Setup

### Minimal (Highest ROI in 30 Seconds)
1. Install [`AGENTS.md`](../AGENTS.md) globally (`~/.gemini/config/AGENTS.md` for Antigravity, or project root for Cursor/Codex/Windsurf).
2. Switch your model selector to **Orchestrator** (Antigravity) or **`opusplan`** (Claude Code) so a fast executor handles file searches and test loops.

### Full Setup (Multi-Session Projects)
1. Use [`templates/AGENTS.with-second-brain.md`](../templates/AGENTS.with-second-brain.md) globally (includes the **No-Junk Lock** so daily chats never write stray files).
2. Initialize `.agents/memory/` only inside active long-lived repositories.
3. Pair with the three progressive skills (`lean-loop-execution`, `project-second-brain`, `high-signal-delivery`) and [`references/`](../references/cli-quiet-flags.md).

---

## Working Across Sessions

When using the opt-in Second Brain (`STATE.md`, `DECISIONS.md`, `LESSONS.md`):

- **Before ending a session**: Ensure `STATE.md` (`<120` lines) reflects what was completed, what commands passed, and the exact next task, with detailed diffs/commands logged in `sessions/YYYY-MM-DD.md`.
- **When starting a fresh chat**: Treat `STATE.md` as a **pointer index**, not blind truth. Verify `git status` and actual source lines before editing, and re-run checks if code changed outside the chat.
- **Why fresh chats save credits**: Starting Turn 1 in a fresh chat with `STATE.md` cuts context by **40%–80%** compared to continuing Turn 25 of a bloated session.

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

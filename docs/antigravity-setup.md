# Using `enhance-prompting` with Google Antigravity

Google Antigravity (Antigravity App, Antigravity IDE, and Antigravity CLI `agy`) natively discovers `AGENTS.md` rules, `skills/`, `plugin.json`, and lifecycle hooks.

---

## Setup Options

### Option 1: Global Stateless Rule (Recommended)

Install [`AGENTS.md`](../AGENTS.md) to `~/.gemini/config/AGENTS.md` so every project and daily chat gets the Lean-Loop & High-Signal Protocol with zero junk files:

- **Windows (PowerShell)**:
  ```powershell
  .\scripts\install.ps1
  ```
- **macOS / Linux (Bash)**:
  ```bash
  ./scripts/install.sh
  ```

To also install the 3 progressive skills globally, link or copy [`skills/`](../skills/lean-loop-execution/SKILL.md) into `~/.gemini/config/skills/` (or run `npx skills add aseamo/enhance-prompting`).

### Option 2: Native Plugin Installation (`agy`)

Because this repository ships [`plugin.json`](../plugin.json), [`rules/AGENTS.md`](../rules/AGENTS.md), and [`skills/`](../skills/lean-loop-execution/SKILL.md), you can install the entire bundle via the Antigravity CLI:

```bash
agy plugin install https://github.com/aseamo/enhance-prompting.git
```

Or from a local clone:

```bash
git clone https://github.com/aseamo/enhance-prompting.git
agy plugin install ./enhance-prompting
```

Verify active plugins with `agy plugin list`. Plugins land under `~/.gemini/config/plugins/enhance-prompting/`.

---

## Configure Orchestrator Mode (Biggest Quota Multiplier)

Pairing the protocol with **Orchestrator** mode prevents burning frontier reasoning quota on mechanical tool steps:

1. In the **Antigravity App**, open **Settings > Models > Orchestrator Settings**.
2. Set **Orchestrator Model (Planner)** to `Gemini 4 Carbon` / `Gemini 4 Neon` (or `Claude Opus 5.5` on Google AI Pro/Ultra).
3. Set **Executor Model** to `Gemini 4 Hydrogen` (or `Claude Sonnet 5.5`).
4. Select **Orchestrator** in the conversation model picker (`agy --model "Orchestrator (Carbon)"` in CLI).

---

## Built-In Antigravity Context Tools

| Antigravity Feature | How It Pairs with `enhance-prompting` |
| :--- | :--- |
| **`/compact <focus>`** | Compresses long exploration threads into a checkpoint without losing target files or decisions. |
| **`/btw <question>`** | Runs read-only side lookups in a separate tab that never enters main `ChatHistory`. |
| **`@` Mentions & `Ctrl+L` Quote** | Sends file paths or exact line selections instead of pasting full files into your prompt. |
| **CLI `/context` & `/usage`** | Shows exact token breakdown (messages, rules, skills, MCPs) and remaining model quotas. |
| **Local Mode vs. New Worktree Mode** | If using `.agents/memory/` in a Git repo and `.gitignore`-ing `STATE.md`, use **Local Mode** (gitignored files are not copied into new Git worktrees). |

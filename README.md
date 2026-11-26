# Lean-Loop & High-Signal Agent Protocol (v2)

A drop-in `AGENTS.md` instruction protocol and execution pipeline that cuts AI coding agent **credit burn by 58.3%**, reduces **output/thinking tokens by 62.5%–66.3%**, finishes **2.6x faster**, and improves code safety—across **Antigravity**, **Claude Code**, **Cursor**, **Codex**, **Windsurf**, and **Cline**.

## Benchmark Highlights (`Gemini 4 Carbon Medium`)

| Metric | Baseline (Unguided) | Protocol Only (Cold) | Protocol + Second Brain (Warm) |
| :--- | :---: | :---: | :---: |
| **Weighted Credit Burn** | `339,696` | `143,907` (`-57.6%`) | **`141,504` (`-58.3%`)** |
| **Output + Thinking Tokens** | `49,089` | **`16,527` (`-66.3%`)** | `18,386` (`-62.5%`) |
| **Wall-Clock Duration** | `11m 01s` | **`4m 04s` (`2.6x` faster)** | `4m 12s` |
| **Peak Context Tax (Turn 2)** | `74,375` | **`41,056` (`-44.8%`)** | `43,622` |
| **Permanent Regression Test Added** | No (`11/11`) | **Yes (`12/12`)** | **Yes (`12/12`)** |

See [benchmark/README.md](benchmark/README.md) to reproduce the 3-way test locally.

---

## Quick Start

### Windows (PowerShell)

```powershell
# Default: stateless Lean-Loop & High-Signal Protocol only (zero extra files in daily chats)
.\scripts\install.ps1

# Optional: include the Opt-In Project Second Brain Lock + initialize a project folder
.\scripts\install.ps1 -WithSecondBrainLock -InitProjectBrain "D:\path\to\your-project"
```

### macOS / Linux (Bash)

```bash
# Default: stateless Lean-Loop & High-Signal Protocol only
./scripts/install.sh

# Optional: include the Opt-In Project Second Brain Lock + initialize a project folder
./scripts/install.sh --with-second-brain-lock --init-project-brain /path/to/your-project
```

### Manual Setup (Any Tool)

- **Antigravity**: Copy [`AGENTS.md`](AGENTS.md) to `~/.gemini/config/AGENTS.md` (or [`templates/AGENTS.with-second-brain.md`](templates/AGENTS.with-second-brain.md) if using per-project `.agents/memory/`).
- **Claude Code**: Copy `AGENTS.md` and [`CLAUDE.md`](CLAUDE.md) (`@AGENTS.md`) into your project root or `~/.claude/`.
- **Cursor / Codex / Windsurf / Cline**: Drop `AGENTS.md` into your repository root.

---

## Core Protocol Gates

1. **Intent & Pushback Gate**: Clarify high-impact ambiguity before editing; push back on security, financial, or data-integrity traps upfront with a safe alternative (bypassed when labeled `"Quick PoC / prototype"`).
2. **Lean Input & Execution Loop**: Search symbols first, batch-read file headers (`L1-L35`) + exact line ranges in parallel, pass quiet CLI flags (`-q`, `--silent`, `--bail`) with `-vv` fallback on failure, and isolate `5+` file sweeps in a `research` subagent (`<150`-word summary).
3. **Grounded Verification**: Never guess unseen code or flags; verify once after the final edit.
4. **High-Signal Delivery**: Lead Sentence 1 with the verdict (BLUF), summarize edits via file links instead of pasting full files in chat, and `/compact` after milestones.
5. **Orchestrator Pairing (UI Setting)**: Pair a frontier planner (`Gemini 4 Carbon` / `Neon` / `Claude Opus 5.5`) with a fast executor (`Gemini 4 Hydrogen` / `Claude Sonnet 5.5`) in **Orchestrator** mode for even deeper quota savings.

---

## Honest Trade-Offs & Downsides

| Downside | Built-In Mitigation |
| :--- | :--- |
| Narrow line-range reads can miss top-of-file imports | Batch file header (`L1-L35`) with target line ranges |
| `-q` flags hide stdout when a test unexpectedly fails | Re-run *only* the failing test with `-vv` |
| Subagent cold-start costs more on small lookups | Strict `5+` files threshold before spawning `research` |
| ~350-token rule overhead on 1-shot Q&A chats | Breaks even on the first multi-step coding task |
| Optional Second Brain files can go stale or cause Git churn | Opt-in only; code on disk always wins on conflict |

Read the complete technical breakdown and all **9 downsides + mitigations** in [docs/full-architecture-and-tradeoffs.md](docs/full-architecture-and-tradeoffs.md).

## License

[MIT](LICENSE)

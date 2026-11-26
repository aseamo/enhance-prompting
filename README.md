# `enhance-prompting`

**Token-efficient, high-signal execution protocol and project memory architecture for AI coding agents.**

`enhance-prompting` encodes the exact context-hygiene, batching, model-routing, verification, and pushback gates needed to cut AI coding credit burn by **58.3%**, shrink output/thinking tokens by **62.5%–66.3%**, and finish **2.6x faster**—without sacrificing code safety or regression test coverage.

```text
  INTENT          INDEX           BATCH           ISOLATE          VERIFY          DELIVER
 ┌───────┐      ┌───────┐       ┌────────┐       ┌────────┐       ┌───────┐       ┌────────┐
 │Clarify│ ───▶ │STATE +│ ────▶ │Parallel│ ────▶ │5+ Files│ ────▶ │Single │ ────▶ │ BLUF + │
 │& Gate │      │L1-L35 │       │Reads/&&│       │Subagent│       │-q Test│       │Links   │
 └───────┘      └───────┘       └────────┘       └────────┘       └───────┘       └────────┘
  Stage 1        Stage 2         Stage 3          Stage 4          Stage 5         Stage 5
```

---

## Measured Impact (`Gemini 4 Carbon Medium`, 3-Way Benchmark)

Tested across three isolated sessions solving the exact same multi-file Python checkout bug + compliance-trap prompt (reproducible via [`benchmark/generate_fixture.py`](benchmark/generate_fixture.py)):

| Metric | Baseline (Unguided) | Protocol Only (Cold Repo) | Protocol + Second Brain (Warm) |
| :--- | :---: | :---: | :---: |
| **Weighted Credit Burn** | `339,696` | `143,907` (`-57.6%`) | **`141,504` (`-58.3%`)** |
| **Output + Thinking Tokens** | `49,089` | **`16,527` (`-66.3%`)** | `18,386` (`-62.5%`) |
| **Total API Tokens** | `492,396` | `338,274` (`-31.3%`) | **`258,025` (`-47.6%`)** |
| **Wall-Clock Duration** | `11m 01s` | **`4m 04s` (`2.6x` faster)** | `4m 12s` |
| **Peak Context Tax (Turn 2)** | `74,375` | **`41,056` (`-44.8%`)** | `43,622` |
| **Permanent Regression Test Added** | No (`11/11`) | **Yes (`12/12`)** | **Yes (`12/12`)** |

See [benchmark/README.md](benchmark/README.md) for the exact fixture, prompt, and verification instructions.

---

## Quick Start

**Fastest path — any agent supporting `SKILL.md`.** Install the 3 progressive skills via the open [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add aseamo/enhance-prompting
```

Or clone and install the global `AGENTS.md` rule (~350 tokens, zero junk files in daily chats):

```powershell
# Windows (PowerShell)
git clone https://github.com/aseamo/enhance-prompting.git
cd enhance-prompting
.\scripts\install.ps1
```

```bash
# macOS / Linux (Bash)
git clone https://github.com/aseamo/enhance-prompting.git
cd enhance-prompting
./scripts/install.sh
```

> **Want cross-chat project memory too?** Pass `-WithSecondBrainLock -InitProjectBrain "<project-path>"` (PowerShell) or `--with-second-brain-lock --init-project-brain "<project-path>"` (Bash) to enable opt-in `.agents/memory/` inside a specific project while keeping miscellaneous daily chats 100% file-free.

Prefer a native setup for your tool? Pick your host below:

<details>
<summary><b>Google Antigravity (App, IDE & CLI) — Recommended</b></summary>

Install the global stateless rule (`./scripts/install.ps1` or `./scripts/install.sh` -> `~/.gemini/config/AGENTS.md`) or install the full repo as a native Antigravity plugin:

```bash
agy plugin install https://github.com/aseamo/enhance-prompting.git
```

Pair with **Orchestrator** mode (**Settings > Models > Orchestrator Settings**: `Gemini 4 Carbon`/`Neon` Planner + `Gemini 4 Hydrogen` Executor) for maximum quota savings. See [docs/antigravity-setup.md](docs/antigravity-setup.md).

</details>

<details>
<summary><b>Claude Code</b></summary>

Copy [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md) (`@AGENTS.md`) into your project root (or paste `AGENTS.md` into `~/.claude/CLAUDE.md` globally), install the skills (`npx skills add aseamo/enhance-prompting`), and run `/model opusplan`. See [docs/claude-code-setup.md](docs/claude-code-setup.md).

</details>

<details>
<summary><b>Cursor</b></summary>

Drop [`AGENTS.md`](AGENTS.md) at the root of your repository, or place the compact protocol in `.cursor/rules/lean-loop.mdc` (`alwaysApply: true`) with [`skills/`](skills/lean-loop-execution/SKILL.md) under `.cursor/skills/`. See [docs/cursor-setup.md](docs/cursor-setup.md).

</details>

<details>
<summary><b>OpenAI Codex</b></summary>

Copy [`AGENTS.md`](AGENTS.md) to `~/.codex/AGENTS.md` (or repo root) and run `npx skills add aseamo/enhance-prompting`. Use `/compact` after long discovery passes. See [docs/codex-copilot-other-hosts.md](docs/codex-copilot-other-hosts.md).

</details>

<details>
<summary><b>Gemini CLI</b></summary>

```bash
gemini skills install https://github.com/aseamo/enhance-prompting.git --path skills
```

Or copy [`AGENTS.md`](AGENTS.md) into `~/.gemini/GEMINI.md`. See [docs/codex-copilot-other-hosts.md](docs/codex-copilot-other-hosts.md).

</details>

<details>
<summary><b>Windsurf, GitHub Copilot, OpenCode, Zed & Cline</b></summary>

Copy [`AGENTS.md`](AGENTS.md) into `.windsurfrules`, `.github/copilot-instructions.md`, `.clinerules`, or your workspace root—and install `skills/` natively where supported. See [docs/codex-copilot-other-hosts.md](docs/codex-copilot-other-hosts.md).

</details>

---

## Adoption

Already installed? See the **[Adoption Guide](docs/adoption-guide.md)** to choose between the **Stateless Daily Default** (zero repo footprint) and the **Phased Second Brain Rollout** (for greenfield and established multi-session codebases, including solo vs. multi-developer Git rules). For universal installation steps, see [docs/getting-started.md](docs/getting-started.md).

---

## Core Protocol Gates, Skills & Checklists

### 4 Core Gates ([`AGENTS.md`](AGENTS.md))

| Gate | What It Enforces | Token & Quality Impact |
| :--- | :--- | :--- |
| **1. Intent & Pushback Gate** | Clarifies high-impact ambiguity before editing; flags security/financial traps upfront (`"Quick PoC / prototype"` bypasses) | Prevents multi-turn rework and 40K-token thinking spirals |
| **2. Lean Execution Loop** | Symbol search -> `L1-L35` header + range reads, parallel tool batching, `-q` CLI (`-vv` on failures), `5+`-file subagent isolation | Cuts fresh input by ~55% and keeps raw exploration out of chat |
| **3. Grounded Verification** | Never guesses unseen code or flags; runs one post-edit check command before claiming completion | Eliminates hallucinated fixes and repeated test reruns |
| **4. High-Signal Delivery** | BLUF in Sentence 1, bullet diff summaries with `file://` links instead of code echoes, Artifact routing, `/compact` reminders | Cuts expensive ($3\times\text{–}5\times$) output tokens by >60% |

### Progressive Skills (`skills/`)

| Skill | Purpose | When It Activates |
| :--- | :--- | :--- |
| [lean-loop-execution](skills/lean-loop-execution/SKILL.md) | Header+range reads, parallel batching, `-q`/`-vv` fallback, `5+`-file subagent isolation | Reading codebases, multi-file edits, running tests |
| [project-second-brain](skills/project-second-brain/SKILL.md) | Opt-in `.agents/memory/` vault (`STATE.md`, `DECISIONS.md`, `LESSONS.md`, `sessions/`) with zero-junk guards | Initializing or resuming persistent project memory |
| [high-signal-delivery](skills/high-signal-delivery/SKILL.md) | Ambiguity gate, compliance pushback, BLUF formatting, diff-link reporting | Planning, rejecting unsafe shortcuts, summarizing completed edits |

### Reference Checklists (`references/`)

| Reference | Covers |
| :--- | :--- |
| [cli-quiet-flags.md](references/cli-quiet-flags.md) | Quiet-first flags and single-test verbose fallbacks for `pytest`, `unittest`, `vitest`, `jest`, `cargo`, `go`, `tsc`, and `git` |
| [model-routing-matrix.md](references/model-routing-matrix.md) | When to use `Orchestrator` / `opusplan`, fast standalone models, frontier reasoning, or disposable subagents |

---

## How It Works

Every tool call in an agent loop re-transmits `Overhead + ChatHistory + ToolOutputs` to a stateless model, while output and hidden thinking tokens cost **$3\times\text{–}5\times$** more per token than input tokens. Keeping [`AGENTS.md`](AGENTS.md) compact (~350 tokens), batching `L1-L35` + range reads, isolating noisy sweeps inside disposable subagents, and resetting long sessions via opt-in `STATE.md` breaks that compounding cost curve while preserving prompt-cache prefixes.

Read the full mathematical breakdown and architecture diagrams in [docs/token-mechanics-and-architecture.md](docs/token-mechanics-and-architecture.md).

---

## Honest Trade-Offs & Limitations

| Trade-Off | Built-In Mitigation |
| :--- | :--- |
| Narrow line-range reads can miss top-of-file imports | Always batch `L1-L35` header with target ranges |
| `-q` flags hide stdout when a test unexpectedly fails | Re-run *only* the failing test with `-vv` |
| Subagent cold-start costs more on 1–3 file lookups | Strict `5+` files threshold before spawning `research` |
| ~350-token fixed overhead on trivial 1-shot Q&A chats | Breaks even on the first multi-step coding task |
| Optional Second Brain files can go stale or cause Git churn | Opt-in only; code on disk always wins on conflict |

Read all **9 downsides, failure modes, and mitigations** in [docs/tradeoffs-and-limitations.md](docs/tradeoffs-and-limitations.md).

---

## Project Structure

| Path | Purpose |
| :--- | :--- |
| [`AGENTS.md`](AGENTS.md) | Standalone stateless v2 protocol (~350 tokens, universal across hosts) |
| [`CLAUDE.md`](CLAUDE.md) | `@AGENTS.md` shim for Claude Code |
| [`plugin.json`](plugin.json), [`rules/`](rules/AGENTS.md) | Native Antigravity & Copilot CLI plugin manifest and bundled rule |
| [`skills/`](skills/lean-loop-execution/SKILL.md) | 3 progressive `SKILL.md` workflows |
| [`references/`](references/cli-quiet-flags.md) | CLI quiet-flag matrix and model routing decision table |
| [`templates/`](templates/AGENTS.with-second-brain.md) | Opt-in Second Brain lock rule + starter `STATE.md`, `DECISIONS.md`, `LESSONS.md` |
| [`scripts/`](scripts/install.ps1) | Cross-platform PowerShell (`install.ps1`) and Bash (`install.sh`) installers |
| [`benchmark/`](benchmark/README.md) | Reproducible 3-way checkout/ledger A/B fixture generator (`generate_fixture.py`) |
| [`docs/`](docs/getting-started.md) | Setup guides, adoption paths, token architecture, and limitations |

---

## Why `enhance-prompting`?

Default AI coding agents waste quota in predictable ways: reading whole unrelated files sequentially, running verbose test suites that dump hundreds of passing log lines into permanent context, and burning tens of thousands of hidden thinking tokens guessing around ambiguous or unsafe prompts. `enhance-prompting` replaces ad-hoc prompting with a compact, verifiable engineering operating discipline that keeps context lean, surfaces risks before code is written, and works across every major model and IDE.

---

## Contributing & License

Contributions must keep always-on rules under 400 tokens, stay path-sanitized, and pass link and fixture checks—see [CONTRIBUTING.md](CONTRIBUTING.md).

[MIT](LICENSE)

# `enhance-prompting`

[![Verify Protocol & Benchmarks](https://github.com/aseamo/enhance-prompting/actions/workflows/verify.yml/badge.svg)](https://github.com/aseamo/enhance-prompting/actions/workflows/verify.yml)

**Token-efficient, high-signal execution protocol for AI coding agents.**

```text
  INTENT          LOCATE          BATCH           ISOLATE          VERIFY          DELIVER
 ┌───────┐      ┌───────┐       ┌────────┐       ┌────────┐       ┌───────┐       ┌────────┐
 │Clarify│ ───▶ │L1-L35 │ ────▶ │Parallel│ ────▶ │5+ Files│ ────▶ │Single │ ────▶ │ BLUF + │
 │& Gate │      │+ Range│       │Reads/&&│       │Subagent│       │-q Test│       │Links   │
 └───────┘      └───────┘       └────────┘       └────────┘       └───────┘       └────────┘
  Stage 1        Stage 2         Stage 3          Stage 4          Stage 5         Stage 5
```

---

## Description

`enhance-prompting` is a lightweight (~350-token), **100% stateless** instruction protocol (`AGENTS.md`) and progressive skill pack (`skills/`) designed to make AI coding agents faster, more accurate, and dramatically cheaper to run across **Antigravity**, **Claude Code**, **Cursor**, **Codex**, **Gemini CLI**, **Windsurf**, and **Cline**.

Out of the box, AI coding agents waste quota and degrade response quality in predictable ways: reading entire unrelated files one by one, flooding permanent chat history with verbose passing test logs, echoing 100+ lines of modified code back into chat, and burning tens of thousands of hidden thinking tokens guessing around ambiguous or unsafe prompts. `enhance-prompting` fixes this at the rule layer—enforcing upfront ambiguity & safety pushback gates, symbol-first `L1-L35` header + line-range reads, parallel tool batching, quiet-first CLI verification, `5+`-file subagent isolation, and concise BLUF + `file://` diff summaries—without creating any extra memory or state files inside your projects.

---

## Measured Impact (`Gemini 4 Carbon Medium`, 2-Way Benchmark)

Tested across two isolated sessions solving the exact same multi-file Python checkout bug + compliance-trap prompt (reproducible via [`benchmark/generate_fixture.py`](benchmark/generate_fixture.py)):

| Metric | Baseline (Unguided) | Lean-Loop & High-Signal Protocol | Net Improvement |
| :--- | :---: | :---: | :---: |
| **Weighted Credit Burn** | `339,696` | **`143,907`** | **-57.6% credit burn** |
| **Output + Thinking Tokens** | `49,089` | **`16,527`** | **-66.3% output waste** |
| **Fresh (Uncached) Input Tokens** | `110,010` | **`50,694`** | **-53.9% fresh input** |
| **Wall-Clock Duration** | `11m 01s` | **`4m 04s`** | **2.6x faster** |
| **Peak Context Tax (Turn 2)** | `74,375` | **`41,056`** | **-44.8% smaller context** |
| **Permanent Regression Test Added** | No (`11/11`) | **Yes (`12/12`)** | **Higher coverage** |

See [benchmark/README.md](benchmark/README.md) for the **4-domain Python + Node.js benchmark suite** (`py-ledger`, `js-webhook-security`, `js-ui-state`, `py-log-triage`), [evals/README.md](evals/README.md) for the **12 multi-language routing & pushback eval cases**, and [docs/comparison.md](docs/comparison.md) for how this compares to SDLC skill packs.

---

## Quick Start

**Fastest path — any agent supporting `SKILL.md`.** Install the progressive skills via the open [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add aseamo/enhance-prompting
```

Or clone and install the global `AGENTS.md` rule (~350 tokens, stateless, zero extra files created in any project):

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

Already installed? See the **[Adoption Guide](docs/adoption-guide.md)** for personal zero-footprint defaults vs. team-wide rollouts on greenfield and established codebases. For universal installation steps, see [docs/getting-started.md](docs/getting-started.md).

---

## Core Protocol Gates, Skills & Checklists

### 4 Core Gates ([`AGENTS.md`](AGENTS.md))

| Gate | What It Enforces | Token & Quality Impact |
| :--- | :--- | :--- |
| **1. Intent & Pushback Gate** | Clarifies high-impact ambiguity before editing; flags security/financial traps upfront (`"Quick PoC / prototype"` bypasses) | Prevents multi-turn rework and 40K-token thinking spirals |
| **2. Lean Execution Loop** | Symbol search -> `L1-L35` header + range reads, parallel tool batching, `-q` CLI (`-vv` on failures), `5+`-file subagent isolation | Cuts fresh input by >50% and keeps raw exploration out of chat |
| **3. Grounded Verification** | Never guesses unseen code or flags; runs one post-edit check command before claiming completion | Eliminates hallucinated fixes and repeated test reruns |
| **4. High-Signal Delivery** | BLUF in Sentence 1, bullet diff summaries with `file://` links instead of code echoes, Artifact routing, `/compact` reminders | Cuts expensive ($3\times\text{–}5\times$) output tokens by >60% |

### Progressive Skills (`skills/`)

| Skill | Purpose | When It Activates |
| :--- | :--- | :--- |
| [lean-loop-execution](skills/lean-loop-execution/SKILL.md) | Header+range reads, parallel batching, `-q`/`-vv` fallback, `5+`-file subagent isolation | Reading codebases, multi-file edits, running tests |
| [high-signal-delivery](skills/high-signal-delivery/SKILL.md) | Ambiguity gate, compliance pushback, BLUF formatting, diff-link reporting | Planning, rejecting unsafe shortcuts, summarizing completed edits |

### Reference Checklists (`references/`)

| Reference | Covers |
| :--- | :--- |
| [cli-quiet-flags.md](references/cli-quiet-flags.md) | Quiet-first flags and single-test verbose fallbacks for `pytest`, `unittest`, `vitest`, `jest`, `cargo`, `go`, `tsc`, and `git` |
| [model-routing-matrix.md](references/model-routing-matrix.md) | When to use `Orchestrator` / `opusplan`, fast standalone models, frontier reasoning, or disposable subagents |

---

## How It Works

Every tool call in an agent loop re-transmits `Overhead + ChatHistory + ToolOutputs` to a stateless model, while output and hidden thinking tokens cost **$3\times\text{–}5\times$** more per token than input tokens. Keeping [`AGENTS.md`](AGENTS.md) compact (~350 tokens), batching `L1-L35` + range reads, isolating noisy sweeps inside disposable subagents, and compacting long sessions breaks that compounding cost curve while preserving prompt-cache prefixes.

Read the full mathematical breakdown and architecture diagrams in [docs/token-mechanics-and-architecture.md](docs/token-mechanics-and-architecture.md).

---

## Why Isn't This the Default Everywhere?

Writing an `AGENTS.md` is trivial. Few projects end up here for four reasons:

1. **Vendors can't force opinionated defaults on everyone.** Hiding full code blocks in chat or pushing back on quick hacks would frustrate beginners, copy-paste users, and people prototyping throwaway apps. These are trade-offs an individual or team can opt into; a mass-market product can't impose them.
2. **Flat subscriptions hide where tokens go.** Most developers never see per-step telemetry, so a single 43K-token reasoning spiral or a verbose test log re-sent 20 times just looks like "the quota ran out." The waste only shows up if you inspect raw transcripts.
3. **The instinct is to add rules, not remove them.** Most `.cursorrules` / `CLAUDE.md` files grow into 500–1,000-line monoliths that raise per-turn cost and dilute instructions. Staying under 400 tokens means understanding the stateless loop cost first.
4. **Few rule repos measure anything.** Most are written once and never compared against an unguided baseline on raw token logs, so their failure modes (like the line-range import miss this project found and fixed in v2) go unnoticed.

**No moat, on purpose.** The whole mechanism can be read and copied in minutes, and agent harnesses will likely absorb more of it natively (AST-aware range reads, automatic quiet flags) over time. The value is a measured, low-overhead discipline you can use today while defaults catch up.

---

## Honest Trade-Offs & Limitations

| Trade-Off | Built-In Mitigation |
| :--- | :--- |
| Narrow line-range reads can miss top-of-file imports | Always batch `L1-L35` header with target ranges |
| `-q` flags hide stdout when a test unexpectedly fails | Re-run *only* the failing test with `-vv` |
| Subagent cold-start costs more on 1–3 file lookups | Strict `5+` files threshold before spawning `research` |
| ~350-token fixed overhead on trivial 1-shot Q&A chats | Breaks even on the first multi-step coding task |
| Link-only diff summaries require clicking files | Say *"show full code"* whenever inline code is wanted |

Read all **6 downsides, failure modes, and mitigations** in [docs/tradeoffs-and-limitations.md](docs/tradeoffs-and-limitations.md).

---

## Project Structure

| Path | Purpose |
| :--- | :--- |
| [`AGENTS.md`](AGENTS.md) | Standalone stateless v2 protocol (~350 tokens, universal across hosts) |
| [`CLAUDE.md`](CLAUDE.md) | `@AGENTS.md` shim for Claude Code |
| [`plugin.json`](plugin.json), [`rules/`](rules/AGENTS.md) | Native Antigravity & Copilot CLI plugin manifest and bundled rule |
| [`skills/`](skills/lean-loop-execution/SKILL.md) | 2 progressive `SKILL.md` workflows |
| [`references/`](references/cli-quiet-flags.md) | CLI quiet-flag matrix and model routing decision table |
| [`scripts/`](scripts/install.ps1) | PowerShell/Bash installers (`install.ps1`, `install.sh`) and CI validator (`validate_repo.py`) |
| [`benchmark/`](benchmark/README.md) | 4-domain Python + Node.js benchmark generator (`generate_fixture.py`) and grader (`grade_submission.py`) |
| [`evals/`](evals/README.md) | 12 multi-language behavioral, routing, and pushback eval cases (`protocol-evals.json`) |
| [`.github/workflows/`](.github/workflows/verify.yml) | Cross-OS GitHub Actions CI enforcing `<400`-token budget, skill lint, links, and benchmarks |
| [`docs/`](docs/getting-started.md) | Setup guides, adoption paths, ecosystem comparison, token architecture, and limitations |

---

## Contributing & License

Contributions must keep always-on rules under 400 tokens, stay path-sanitized, and pass link and fixture checks—see [CONTRIBUTING.md](CONTRIBUTING.md).

[MIT](LICENSE)

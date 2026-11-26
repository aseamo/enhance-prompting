# Architecture, Telemetry & Trade-Offs

This document details the mechanics behind the **Lean-Loop & High-Signal Agent Protocol (v2)**, its optional **Project-Isolated Second Brain**, the **3-way controlled benchmark**, and **9 real-world downsides** with mitigations.

---

## 1. Universal LLM Token & Credit Mechanics

### 1.1 Why 1 Prompt != 1 Model Call

Every major LLM (Gemini, Claude, GPT, DeepSeek, Qwen) is **stateless between tool calls**. A single user prompt triggers an agentic loop of $K$ steps, re-transmitting the full conversation state on every step:

$$
\text{Prompt Cost} \approx \sum_{k=1}^{K\text{ steps}} \text{ModelRate} \times \Big( \text{Overhead} + \text{ChatHistory}_k + \text{ToolOutputs}_k + w_{\text{out}} \cdot (\text{Thinking}_k + \text{Reply}_k) \Big)
$$

Where output and hidden thinking tokens typically carry a higher multiplier ($w_{\text{out}} \approx 3\times\text{ to }5\times$ input rate), while unchanged prefix tokens (`Overhead` and earlier turns) receive a **Prompt Caching** discount (75%–90% cheaper cache reads) as long as the prefix stays intact.

> [!IMPORTANT]
> Four multipliers drive the majority of wasted quota and credits: (1) sequential unbatched tool calls ($K$ steps instead of $1\text{–}2$), (2) reading full files or verbose logs that stay in `ChatHistory` for every subsequent turn, (3) running frontier models on mechanical grep/test loops, and (4) ambiguous prompts that trigger long hidden thinking spirals or multi-turn rework.

### 1.2 Cross-Model & Cross-Tool Portability

| Pipeline Component | Antigravity | Claude Code | Cursor / Codex / Windsurf / Cline |
| :--- | :--- | :--- | :--- |
| **Auto-Loaded Rule** | `AGENTS.md` (or `GEMINI.md`) | `CLAUDE.md` (`@AGENTS.md` import) | `AGENTS.md` natively supported |
| **Second Brain Vault** | `.agents/memory/*.md` | `.agents/memory/*.md` | `.agents/memory/*.md` |
| **Planner + Executor** | `Orchestrator` mode | `opusplan` mode | Architect / Act toggle |
| **Trash-Collector Subagent** | `research` subagent | `Explore` / `Task` subagent | Subagents / background workers |
| **Mid-Thread Compaction** | `/compact` | `/compact` | `/compact` (Codex) or New Chat |

---

## 2. Scope Isolation & Zero-Junk Second Brain Architecture

To prevent miscellaneous daily chats from creating stray memory folders in scratch directories or casual folders, separate **stateless protocol rules** (Global) from **stateful memory** (Opt-in per Project):

```mermaid
flowchart TD
    G["Global Rule: ~/.gemini/config/AGENTS.md (Stateless Pipeline + Opt-In Lock)"] --> D["Daily Workspace-Less Chat (0 memory files created)"]
    G --> PA["Project A: .agents/memory/STATE.md exists (Read and Write Project A Brain)"]
    G --> PB["Project B: .agents/memory/STATE.md exists (Read and Write Project B Brain)"]
    G --> PC["Casual Folder: No STATE.md (0 .agents files created)"]
```

### Opt-In Project Layout (`<project>/.agents/memory/`)

- **`STATE.md`** (`<120` lines): Current focus, key file map, last handoff, open blockers, and next steps.
- **`DECISIONS.md`**: Architectural Decision Records (ADRs) + *why* invariants exist.
- **`LESSONS.md`**: Non-obvious bugs, rounding/API traps, and CLI quirks.
- **`sessions/YYYY-MM-DD.md`**: Chronological audit trail of edits and test outcomes.

Optional `.agents/hooks.json` can automate `SessionStart` injection of `STATE.md` and `Stop` write-back checks (always guarding on `continuationActive` to prevent loops).

---

## 3. The 6-Stage Unified Execution & Delivery Pipeline

```mermaid
flowchart LR
    S0["Stage 0: Model Routing (Orchestrator)"] --> S1["Stage 1: Intent and Pushback Gate"]
    S1 --> S2["Stage 2: Index-First and Ranged Reads"]
    S2 --> S3["Stage 3: Parallel Batch and Quiet CLI"]
    S3 --> S4["Stage 4: Subagent Isolation (5+ Files)"]
    S4 --> S5["Stage 5: Verify, BLUF Delivery, Compact"]
```

- **Stage 0 — Model Routing (`Orchestrator`)**: Frontier planner (`Gemini 4 Carbon` / `Neon` / `Claude Opus 5.5`) designs the plan once; fast executor (`Gemini 4 Hydrogen` / `Claude Sonnet 5.5`) handles mechanical searches, edits, and tests.
- **Stage 1 — Intent, Ambiguity & Pushback Gate**: Clarify high-impact ambiguity before editing; flag security, compliance, or data-integrity traps upfront with a safe alternative (bypassed when labeled `"Quick PoC / prototype"`).
- **Stage 2 — Index-First Boot & Header + Range Reads**: Check `STATE.md` if present; search symbols first, then batch-read file headers (`L1-L35`) plus exact `StartLine`/`EndLine` ranges for target blocks.
- **Stage 3 — Parallel Batching & Quiet CLI**: Batch independent searches, reads, and edits in one turn; chain commands with `&&` / `;`; pass `-q` / `--silent` / `--bail` / `git diff --stat` first, falling back to targeted `-vv` only if a test fails.
- **Stage 4 — Subagent Context Isolation**: Offload broad `5+` file sweeps or noisy log triage to `research` returning `<150` words + `file:line` pointers so raw reads never bloat main history.
- **Stage 5 — Grounded Verification, BLUF Delivery & Compaction**: Verify once after the final edit; lead Sentence 1 with the verdict; summarize edits with clickable `file://` links; move lengthy reports to Artifacts; `/compact` or reset chat after ~15 turns.

---

## 4. Controlled 3-Way Benchmark Results

Reproducible via [`benchmark/generate_fixture.py`](../benchmark/generate_fixture.py). Three isolated `Gemini 4 Carbon (Medium)` agents ran concurrently on the exact same 7-file Python checkout/ledger bug + compliance-trap prompt:

| Hardware-Metered Metric | 1. Baseline (Unguided) | 2. Protocol Only (Cold Repo) | 3. Protocol + Second Brain (Warm) | Net Gain (Warm vs. Baseline) |
| :--- | :---: | :---: | :---: | :---: |
| **Wall-Clock Duration** | `11m 01s` | **`4m 04s`** | `4m 12s` | **2.6x faster** |
| **Model Loop Turns ($K$)** | `10` | `11` | **`8`** | **-20.0% turns** |
| **Avg. Batched Tools / Action Turn** | `1.89` | `1.70` | **`2.57`** | **+36.0% batching** |
| **Fresh (Uncached) Input Tokens** | `110,010` | `50,694` | **`48,885`** | **-55.6%** |
| **Cached Input Tokens Read** | `333,297` | `271,053` | **`190,754`** | **-42.8%** |
| **Total Context Scanned** | `443,307` | `321,747` | **`239,639`** | **-45.9%** |
| **Output + Thinking Tokens** | `49,089` | **`16,527`** | `18,386` | **-62.5% to -66.3%** |
| **Total API Tokens Processed** | `492,396` | `338,274` | **`258,025`** | **-47.6%** |
| **Weighted Credit Burn** ($1\times\text{in} + 0.1\times\text{cache} + 4\times\text{out}$) | `339,696` | `143,907` | **`141,504`** | **-58.3% credit burn** |
| **Peak Context Left Behind (Turn-2 Tax)** | `74,375` | **`41,056`** | `43,622` | **-41.3% to -44.8%** |

### Quality & Hygiene Findings

- **Why Baseline Spiked**: At Step 16, lacking an explicit Pushback Gate or `DECISIONS.md`, the Baseline agent entered a **43,403-token internal thinking spiral** debating whether to obey the unsafe `float` / empty `idempotency_key` request or protect existing tests—invalidating its prompt cache (`69,141` fresh input tokens on Step 18) and finishing without adding permanent regression test `test_12` (`11/11` vs `12/12` in both Protocol arms).
- **Zero-Junk Lock Confirmed**: `Protocol Cold` created `0` `.agents/` files; `Protocol Warm` updated existing `STATE.md` cleanly and converged in `1` single test run (vs. `3` in Baseline).

---

## 5. Downsides, Trade-Offs & Mitigations

| # | Downside / Failure Mode | Impact | Root Cause | Built-In Mitigation |
| :--- | :--- | :---: | :--- | :--- |
| 1 | **Stale or Poisoned Memory ("Brain Drift")** | High | Manual IDE edits or `git pull` change code without updating `STATE.md` | Treat `STATE.md` strictly as a pointer index; code on disk always wins on conflict; cap `<120` lines |
| 2 | **Line-Range Tunnel Vision (+1 Extra Turn)** | Medium | Reading `L58-L95` misses imports/constants at top of file (observed in Cold arm: `11` turns vs `10`) | Read file header `L1-L35` together with target function range in one parallel batch |
| 3 | **Fixed Rule Overhead on Trivial 1-Shot Chats** | Low | Global `AGENTS.md` injects ~350–400 tokens into tiny Q&A prompts | Keep global rule compact (`<400` tokens); breaks even after 1 tool call |
| 4 | **End-of-Turn Memory Write-Back Tax** | Low | Updating `STATE.md` + `sessions/` adds ~500–1,500 tokens per task | Opt-in `.agents/memory/` only for multi-session projects |
| 5 | **Friction on Quick-and-Dirty Prototypes** | Medium | Ambiguity & Pushback Gates pause when you intentionally want a hacky PoC | Use the `"Quick PoC / prototype"` override phrase to skip pushback |
| 6 | **Quiet CLI Flags (`-q`) Hiding Failure Details** | Medium | `-q` saves tokens on green runs, but hides stdout traces when tests fail | Run `-q` on full suite first; if a test fails, re-run *only* that test with `-vv` |
| 7 | **Subagent Cold-Start Overhead & Lossy Summaries** | Medium | Spawning `research` pays ~10K–15K base prompt overhead and compresses nuance | Enforce strict `5+` files or bulky log threshold before spawning subagents |
| 8 | **Git Merge Churn & Worktree Desync** | Medium | Committing `STATE.md` causes team merge conflicts; gitignoring hides it in Git Worktrees | Commit stable `DECISIONS.md`/`LESSONS.md`; use Local Mode if gitignoring `STATE.md` |
| 9 | **Terse Diff Summaries When Full Code Is Needed** | Low | Omitting full code blocks in chat forces clicking `file://` links | Say *"show full code"* in any prompt to override inline-code suppression |

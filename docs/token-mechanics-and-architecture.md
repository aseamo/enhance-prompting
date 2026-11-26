# Token Mechanics & System Architecture

This guide explains the underlying economics of agentic LLM loops and how `enhance-prompting` reduces both input re-transmission and hidden reasoning waste.

---

## 1. Universal LLM Token & Credit Mechanics

### 1.1 Why 1 Prompt != 1 Model Call

Every major LLM (Gemini, Claude, GPT, DeepSeek, Qwen) is **stateless between tool calls**. A single user prompt triggers an agentic loop of $K$ steps, re-transmitting the entire conversation state on every step:

$$
\text{Prompt Cost} \approx \sum_{k=1}^{K\text{ steps}} \text{ModelRate} \times \Big( \text{Overhead} + \text{ChatHistory}_k + \text{ToolOutputs}_k + w_{\text{out}} \cdot (\text{Thinking}_k + \text{Reply}_k) \Big)
$$

Where output and hidden thinking tokens typically carry a higher billing multiplier ($w_{\text{out}} \approx 3\times\text{ to }5\times$ input rate), while unchanged prefix tokens (`Overhead` and earlier turns) receive a **Prompt Caching** discount (75%–90% cheaper cache reads) as long as the prefix stays intact.

> [!IMPORTANT]
> Four multipliers drive the majority of wasted quota and credits: (1) sequential unbatched tool calls ($K$ steps instead of $1\text{–}2$), (2) reading full files or verbose logs that stay in `ChatHistory` for every subsequent turn, (3) running frontier models on mechanical grep/test loops, and (4) ambiguous prompts that trigger long hidden thinking spirals or multi-turn rework.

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

### Opt-In Project Vault (`<project>/.agents/memory/`)

- **`STATE.md`** (`<120` lines): Current focus, key file map, last handoff, open blockers, and next steps.
- **`DECISIONS.md`**: Architectural Decision Records (ADRs) + *why* invariants exist.
- **`LESSONS.md`**: Non-obvious bugs, rounding/API traps, and CLI quirks.
- **`sessions/YYYY-MM-DD.md`**: Chronological audit trail of edits and test outcomes.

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

1. **Stage 0 — Model Routing (`Orchestrator` / `opusplan`)**: Frontier planner designs once; fast executor runs mechanical searches, edits, and tests.
2. **Stage 1 — Intent, Ambiguity & Pushback Gate**: Clarify high-impact ambiguity before editing; flag security, compliance, or data-integrity traps upfront with a safe alternative (bypassed when labeled `"Quick PoC / prototype"`).
3. **Stage 2 — Index-First Boot & Header + Range Reads**: Check `STATE.md` if present; search symbols first, then batch-read file headers (`L1-L35`) plus exact `StartLine`/`EndLine` ranges.
4. **Stage 3 — Parallel Batching & Quiet CLI**: Batch independent searches, reads, and edits in one turn; chain commands with `&&` / `;`; pass `-q` / `--silent` / `--bail` / `git diff --stat` first, falling back to targeted `-vv` only on failing tests.
5. **Stage 4 — Subagent Context Isolation**: Offload broad `5+` file sweeps or noisy log triage to a `research` / `Explore` subagent returning `<150` words + `file:line` pointers.
6. **Stage 5 — Grounded Verification, BLUF Delivery & Compaction**: Verify once after the final edit; lead Sentence 1 with the verdict; summarize edits with `file://` links; route long reports to Artifacts; `/compact` or start a fresh chat after ~15 turns.

---

## 4. Controlled 3-Way Benchmark Findings

Reproducible via [`benchmark/generate_fixture.py`](../benchmark/generate_fixture.py). On an identical 7-file Python checkout/ledger bug + compliance-trap prompt (`Gemini 4 Carbon Medium` across all three arms):

| Hardware-Metered Metric | 1. Baseline (Unguided) | 2. Protocol Only (Cold Repo) | 3. Protocol + Second Brain (Warm) | Net Gain (Warm vs. Baseline) |
| :--- | :---: | :---: | :---: | :---: |
| **Wall-Clock Duration** | `11m 01s` | **`4m 04s`** | `4m 12s` | **2.6x faster** |
| **Model Loop Turns ($K$)** | `10` | `11` | **`8`** | **-20.0% turns** |
| **Fresh (Uncached) Input Tokens** | `110,010` | `50,694` | **`48,885`** | **-55.6%** |
| **Cached Input Tokens Read** | `333,297` | `271,053` | **`190,754`** | **-42.8%** |
| **Output + Thinking Tokens** | `49,089` | **`16,527`** | `18,386` | **-62.5% to -66.3%** |
| **Total API Tokens Processed** | `492,396` | `338,274` | **`258,025`** | **-47.6%** |
| **Weighted Credit Burn** ($1\times\text{in} + 0.1\times\text{cache} + 4\times\text{out}$) | `339,696` | `143,907` | **`141,504`** | **-58.3% credit burn** |
| **Peak Context Left Behind (Turn-2 Tax)** | `74,375` | **`41,056`** | `43,622` | **-41.3% to -44.8%** |

> [!TIP]
> **Key Finding:** Lacking an explicit Pushback Gate or `DECISIONS.md`, the Baseline model stalled in a **43,403-token internal thinking spiral** on Step 16 debating the conflicting prompt, invalidating its prompt cache (`69,141` uncached input tokens on Step 18) and skipping regression test `test_12`. Clear upfront gates save *hidden reasoning tokens* just as dramatically as file-read tokens.

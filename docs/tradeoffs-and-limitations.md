# Trade-Offs, Downsides & Mitigations

Every optimization introduces trade-offs. This document records all **9 known downsides and failure modes** of the protocol—including pitfalls observed during controlled testing—along with the concrete mitigations built into v2.

---

## Summary Risk Matrix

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

---

## Detailed Failure Mode Breakdown

### 1. Stale or Poisoned Memory ("Brain Drift")
If you refactor a file manually in your editor or pull teammate commits, `.agents/memory/STATE.md` can point to outdated line numbers or solved bugs.
- **Mitigation**: Never treat memory files as authoritative over code on disk. Always check `git status` and read current source lines before editing.

### 2. Line-Range Tunnel Vision (Observed in Benchmark)
In our 3-way test, the **Protocol Only (Cold)** agent used `11` model turns vs. Baseline's `10` (still at 57.6% lower cost) because reading only `L15-L70` of `ledger.py` missed top-of-file imports (`Optional` / `Decimal`), forcing one extra read step before editing.
- **Mitigation (Built into v2)**: Always batch-read file headers (`L1-L35`) alongside target function line ranges in the same turn.

### 3. Fixed ~350-Token Overhead on Trivial 1-Shot Prompts
Global `AGENTS.md` loads on every chat—including simple factual questions that use zero tools—creating a tiny fixed input overhead (~350 tokens).
- **Mitigation**: Keep `AGENTS.md` strictly under 400 tokens and push reference tables into on-demand `skills/` and `references/`. A single multi-file coding task recovers that overhead more than 50x over.

### 4. End-of-Task Write-Back Tax (~500–1,500 Tokens)
Updating `STATE.md` and `sessions/` adds 1 tool call at the end of coding tasks—unnecessary for throwaway scripts.
- **Mitigation**: Keep `AGENTS.md` stateless by default (zero write-backs), and opt in to `.agents/memory/` only on multi-session projects.

### 5. Over-Cautious Pushback on Throwaway PoCs
An assertive Ambiguity & Pushback Gate can feel pedantic when you explicitly want a quick prototype and don't care about edge-case hardening yet.
- **Mitigation (Built into v2)**: Mention `"Quick PoC / prototype"` in your prompt and the protocol automatically bypasses pushback.

### 6. Quiet Flags Masking Stdout on Unexpected Failures
`-q` prevents 200+ lines of passing fixture traces from bloating chat history, but when a test fails unexpectedly, `-q` can hide helpful print traces.
- **Mitigation (Built into v2)**: Run `-q` on the full suite first; on failure, re-run *only* the failing test verbosely (`-vv` / `-k`).

### 7. Subagent Cold-Start Floor & Compression Loss
Every subagent call pays ~10K+ system prompt tokens and summarizes its findings (`<150` words), which can cost *more* on 1–2 file lookups or drop subtle edge cases.
- **Mitigation (Built into v2)**: Strictly enforce the `5+` files or bulky-log threshold before delegating to `research` / `Explore`.

### 8. Team Git Merge Conflicts & Git Worktree Desync
Committing rapidly changing `STATE.md` and `sessions/` files causes daily merge conflicts across teams; `.gitignore`-ing them avoids conflicts, but gitignored files are not copied into new Git worktrees (such as Antigravity's **New Worktree Mode**).
- **Mitigation**: On team repos, commit `AGENTS.md`, `DECISIONS.md`, and `LESSONS.md`, `.gitignore` `STATE.md` and `sessions/`, and run in **Local Mode**.

### 9. Link-Only Diff Summaries on Copy-Paste / Mobile Workflows
Suppressing full code echoes in chat saves expensive output tokens ($3\times\text{–}5\times$ input rate), but requires clicking `file://` links to inspect the full implementation.
- **Mitigation (Built into v2)**: Include *"show full code"* in any prompt whenever you want complete inline snippets.

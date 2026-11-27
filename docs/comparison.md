# How `enhance-prompting` Compares

Developer rule packs and skill repositories optimize for very different parts of the AI coding workflow. This page maps where `enhance-prompting` fits alongside popular alternatives.

---

## At a Glance

| Repository / Category | Primary Focus | Always-On Token Footprint | Controls I/O & CLI Bloat? | Stops Thinking Spirals? | Verification / Evals Shipped |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`enhance-prompting`** | **Stateless token economy + high-signal execution hygiene** | **<=400 tokens** | **Yes** (`L1-L35`+range, batching, `-q`/`-vv`, `5+`-file subagents) | **Yes** (Ambiguity & Pushback gates) | **4-domain Python + Node.js benchmark + 12 eval cases + CI** |
| **[`addyosmani/agent-skills`](https://github.com/addyosmani/agent-skills)** | Full SDLC engineering workflows (`/spec` to `/ship`, 26 skills, 5 personas) | Low–Medium (progressive skills) | Partial (`context-engineering` guidance) | Partial (`interview-me`, `doubt-driven`) | 26-skill routing & behavioral CI evals |
| **[`obra/superpowers`](https://github.com/obra/superpowers)** | Autonomous, reasoning-heavy development pipeline & subagent reviews | Medium–High (process-heavy) | Subagent/worktree isolation; trades tokens for autonomy | Upfront spec + heavy reasoning | Pressure-tested (evals in separate repo) |
| **`caveman` / `ponytail` / Minimalist Gists** | Terse prose / YAGNI diffs without pleasantries | ~100–200 tokens | **No** (still reads full files & verbose logs) | **No** | Anecdotal prose counts |
| **`awesome-cursorrules` / Stack Rules** | Framework idioms (Next.js, FastAPI, Rust, Tailwind) | **High** (often 300–1,000+ lines) | **No** (often *causes* context bloat & rule drift) | **No** | None |

---

## Key Positioning Differences

### 1. Execution Substrate vs. SDLC Router (Works *Under* Skill Packs)
Workflow packs like `addyosmani/agent-skills` and `obra/superpowers` govern **what software engineering phase** comes next (spec, plan, TDD, review, ship). `enhance-prompting` governs **how the agent uses its context window and tools on every step** (header+range reads, parallel batching, `-q` CLI flags, subagent thresholds, and diff-link delivery).

Because `enhance-prompting` defines no competing slash commands or SDLC phase routers, it layers cleanly underneath `addyosmani/agent-skills` without command collisions.

### 2. Loop Economics vs. Terse Prose
Terse-prose prompts (`caveman`, etc.) shave a few hundred output words while leaving the two largest cost drivers untouched: full-file sequential reads and verbose test logs re-sent across $K$ turns, plus 40K-token reasoning spirals on conflicting prompts. `enhance-prompting` targets all three multipliers while preserving readable engineering prose.

### 3. Honest Boundaries (What `enhance-prompting` Deliberately Excludes)
- **No domain-specific playbooks**: It does not teach WCAG checklists, OWASP audits, or framework APIs—pair it with domain skill packs when specialized checklists are needed.
- **No cross-session state files**: By design, it remains 100% stateless so daily chats and repositories stay free of extra tracking files.

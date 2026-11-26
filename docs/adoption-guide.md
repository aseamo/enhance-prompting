# Adoption Guide

How you roll out `enhance-prompting` depends on whether you want **zero repo footprint** across daily chats or **persistent multi-session memory** inside established repositories.

---

## Path 1: Stateless Daily Default (Recommended Starting Point)

If you work across many scratch scripts, Q&A chats, or repositories where you cannot commit `.agents/` folders:

1. Install root [`AGENTS.md`](../AGENTS.md) globally (`./scripts/install.ps1` or `./scripts/install.sh`).
2. Enable **Orchestrator** / **`opusplan`** model routing in your client settings.
3. Keep `.agents/memory/` **disabled**.

**Result**: Every prompt benefits from header+range reads, parallel batching, `-q` test flags, pushback gates, and BLUF summaries—with **zero files written** outside the code you ask the agent to edit.

---

## Path 2: Phased Project Rollout (Greenfield & Brownfield Repos)

For multi-week applications or legacy ("brownfield") codebases where losing architectural context across chats causes repeated mistakes:

### Phase 1 — Quiet Execution & Model Routing (Day 1)
- Add `AGENTS.md` to your project (or rely on your global install).
- Verify your test runner has a quiet flag documented in [`references/cli-quiet-flags.md`](../references/cli-quiet-flags.md).

### Phase 2 — Pin Settled Constraints (`DECISIONS.md` & `LESSONS.md`)
- Initialize `.agents/memory/` using [`templates/AGENTS.with-second-brain.md`](../templates/AGENTS.with-second-brain.md).
- Record non-negotiable invariants in `DECISIONS.md` (e.g., *"Strict integer cents only"*, *"Auth middleware order"*) and environment traps in `LESSONS.md` (*"Run `pytest -q`, never full integration suite on unit edits"*).
- **Why this works**: In our benchmark, having `DECISIONS.md` eliminated a 43,403-token indecision spiral on Turn 1.

### Phase 3 — Cross-Chat Handoffs (`STATE.md` + `/compact`)
- Keep `STATE.md` strictly under `120` lines as a live pointer map (`Current Focus`, `Key File Map`, `Next Steps`).
- After finishing a feature slice or hitting ~15 turns, checkpoint `STATE.md` and either run `/compact` or open a fresh chat.

### Phase 4 — Solo vs. Multi-Developer Git Hygiene

| Team Setup | What to Commit to Git | What to `.gitignore` | Notes |
| :--- | :--- | :--- | :--- |
| **Solo Developer** | `AGENTS.md`, `DECISIONS.md`, `LESSONS.md`, `STATE.md`, `sessions/` | Nothing | Works cleanly in both Local Mode and Git Worktree Mode. |
| **Multi-Dev Team** | `AGENTS.md`, `DECISIONS.md`, `LESSONS.md` | `.agents/memory/STATE.md`, `.agents/memory/sessions/` | Prevents daily merge conflicts on personal session handoffs. Use Local Mode if `.gitignore`-ing `STATE.md`. |

---

## Adoption Anti-Patterns to Avoid

- **Installing Second Brain rules globally without the Opt-In Lock**: Workspace-less chats will write junk `.agents/memory/` folders into scratch directories. Always use [`templates/AGENTS.with-second-brain.md`](../templates/AGENTS.with-second-brain.md) if keeping Second Brain active globally.
- **Letting `STATE.md` turn into a changelog**: Once `STATE.md` exceeds 120 lines, you re-pay a boot tax on every Turn 1. Move historical details to `sessions/YYYY-MM-DD.md`.
- **Blindly trusting stale memory**: Manual IDE edits or `git pull` can invalidate `STATE.md`. Always verify file lines and `git status` against code on disk.
- **Spawning subagents for 1–2 files**: Subagents pay ~10K+ startup tokens; reserve `research`/`Explore` strictly for `5+` file sweeps or noisy logs.

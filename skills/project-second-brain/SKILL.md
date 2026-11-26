---
name: project-second-brain
description: Manages opt-in, project-isolated cross-chat memory in .agents/memory/ (STATE.md, DECISIONS.md, LESSONS.md, sessions/) with strict zero-junk workspace guards. Use when setting up persistent project memory or handing off context across sessions.
---

# Project Second Brain

## Overview

Fresh conversations cut Turn-1 context bloat by 40%–80%, but normally erase project continuity. This skill stores durable project state inside `<project>/.agents/memory/` so new sessions resume immediately—while enforcing an opt-in lock so daily workspace-less chats never create stray files.

## When to Use

- Initializing persistent cross-chat memory inside a dedicated multi-session project.
- Booting a new chat session inside an opted-in repository that already has `.agents/memory/STATE.md`.
- Recording architectural invariants (`DECISIONS.md`), non-obvious bugs (`LESSONS.md`), or session handoffs (`STATE.md` + `sessions/`).

## Zero-Junk Isolation Rule

- **Opt-In Lock**: Check whether an active project workspace is open AND `.agents/memory/STATE.md` already exists at the workspace root.
- **Never Auto-Create**: Do NOT create `.agents/memory/` unprompted in casual folders or workspace-less/scratch chats unless the user explicitly asks to initialize a Second Brain for that project.
- **Code Wins on Conflict**: `STATE.md` is a pointer index, never ground truth over files on disk. Always verify file paths, line numbers, and `git status` against current code before editing.

## Vault Layout & Process

```text
<project-root>/.agents/memory/
├── STATE.md          # <120 lines: current focus, file map, blockers, next steps
├── DECISIONS.md      # Permanent ADRs & why invariants exist
├── LESSONS.md        # Non-obvious bugs, rounding/API traps, CLI quirks
└── sessions/         # Append-only daily logs (YYYY-MM-DD.md)
```

1. **Boot Sequence (Start of New Chat)**:
   - Read `.agents/memory/STATE.md` first to get current goals, key file pointers, and open blockers.
   - Read `DECISIONS.md` / `LESSONS.md` when modifying governed modules so settled invariants are respected.
2. **Write-Back Sequence (End of Task)**:
   - Update `STATE.md` concisely (strictly `<120` lines): what changed, current verification status, and exact next steps.
   - Append a brief timestamped summary to `sessions/YYYY-MM-DD.md` (files modified and commands verified).
   - Record permanent architectural trade-offs in `DECISIONS.md` and non-obvious gotchas in `LESSONS.md`.

## Common Rationalizations

| Excuse | Reality |
| :--- | :--- |
| "I'll create `.agents/memory/` here just to be helpful." | Auto-creating memory folders in scratch or Q&A sessions generates junk data. Only initialize when explicitly requested. |
| "I'll dump the full diff and logs into `STATE.md`." | Overgrown `STATE.md` files bloat every Turn-1 boot. Keep `STATE.md` under 120 lines and put details in `sessions/`. |
| "`STATE.md` says tests passed yesterday, so I'm good." | Manual edits or rebases can invalidate memory ("Brain Drift"). Always verify current source and re-run relevant checks. |

## Red Flags

- Writing `.agents/memory/` files during a workspace-less chat.
- `STATE.md` growing past 120 lines with stale completed tasks.
- Trusting line numbers from `STATE.md` without checking current file contents.

## Verification

- Confirm `.agents/memory/` exists only inside the opted-in project root.
- Confirm `STATE.md` stays concise (`<120` lines) and matches actual verified `git status` / test outcomes.

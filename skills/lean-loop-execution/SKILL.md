---
name: lean-loop-execution
description: Enforces low-token, high-accuracy agent execution using header+range reads, parallel batching, quiet CLI flags, and subagent isolation. Use when reading codebases, editing files, running tests, or optimizing token consumption.
---

# Lean-Loop Execution

## Overview

Every tool call in an agent loop re-transmits the entire conversation history. Reading entire files one-by-one or dumping verbose test logs into chat multiplies token burn across every subsequent turn. This skill enforces targeted context intake, parallel tool batching, quiet-first verification, and disposable subagent isolation.

## When to Use

- Exploring unfamiliar modules or multi-file repositories.
- Implementing bug fixes, refactors, or feature slices across multiple files.
- Running test suites, linters, typecheckers, or git diagnostics.
- Any session where token quota, latency, or context-window bloat matters.

## Core Process

1. **Locate before reading**: Search symbols, definitions, or call sites with grep/ripgrep first—never read files sequentially hoping to find the right symbol.
2. **Header + Range Reads (`L1-L35` + target slice)**: Batch-read the top of the file (`L1-L35` for imports, constants, and types) together with exact `StartLine`/`EndLine` ranges for the target function or class in the same turn. Read whole files only when they are small (<200 lines).
3. **Parallel Batching**: Issue all independent searches, file reads, and disjoint edits in a single parallel turn. Chain dependent shell steps with `&&` (or `;` with exit-code checks on Windows PowerShell 5.1) and independent read-only checks with `;`.
4. **Quiet-First CLI (with Targeted `-vv` Fallback)**: Pass quiet/summary flags on initial runs (`pytest -q`, `unittest -q`, `vitest run --reporter=dot`, `git diff --stat`)—see `references/cli-quiet-flags.md`. If a test fails, re-run *only* the failing test verbosely (`-vv` / `-k`).
5. **Subagent Isolation (5+ Files Only)**: Offload broad `5+` file sweeps or noisy log/doc triage to a read-only `research` / `Explore` subagent and require a `<150`-word summary with `file:line` pointers. Never spawn a subagent for 1–3 file lookups (cold-start overhead exceeds direct reads).

## Common Rationalizations

| Excuse | Reality |
| :--- | :--- |
| "I'll read the whole file just to be safe." | Reading 800 unrelated lines permanently inflates every remaining turn in the session. Read `L1-L35` + the target range instead. |
| "Let me inspect one file first, then decide." | Independent reads belong in one parallel batch; sequential turns re-bill the entire conversation history $K$ times. |
| "I'll spawn a subagent for these 2 files." | Subagent startup carries ~10K+ system overhead. Direct header+range reads are far cheaper for 1–3 files. |
| "Verbose test output gives me more context." | Passing verbose fixture traces pollutes `ChatHistory` forever. Run `-q` first and inspect `-vv` only on the failing case. |

## Red Flags

- Issuing `read_file` without `StartLine`/`EndLine` on files >200 lines.
- Making 1 tool call per turn across consecutive turns when targets are already known.
- Dumping 100+ lines of passing test output or `npm` install logs into context.
- Re-reading lines already in context that have not been modified.

## Verification

- Confirm all independent lookups were batched before editing.
- Confirm final lint/type/test verification ran once in quiet mode after the last edit and exited `0` (or re-ran only failing cases verbosely).

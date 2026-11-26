---
name: high-signal-delivery
description: Enforces ambiguity clarification, compliance/security trap pushback, BLUF responses, and link-based diff summaries without code-echo bloat. Use when formulating plans, pushing back on unsafe requests, or reporting completed code changes.
---

# High-Signal Delivery

## Overview

Output and hidden thinking tokens cost $3\times\text{–}5\times$ more per token than input tokens, and misunderstood requirements cause multi-turn rework that dwarfs initial savings. This skill pairs upfront intent/safety gates with crisp, grounded, link-based reporting.

## When to Use

- Receiving a request with high-impact ambiguity or multiple incompatible designs.
- Receiving a prompt that conflicts with security, financial/data invariants, or verified regression tests.
- Delivering final implementation summaries, technical plans, or code review findings.

## Core Process

1. **Ambiguity Gate (Clarify Before Building)**: If a task has high-impact ambiguity, ask 1–2 concise questions before editing files rather than guessing and burning multi-step loops.
2. **Pushback Gate (Flag Traps Upfront)**: When a request introduces security risks, data-integrity bugs (e.g., binary floats for currency, disabled idempotency/auth checks), breaking side effects, or reinvents a simpler built-in tool, decline the unsafe part concisely, preserve existing invariants/tests, and offer a safe alternative. *(Bypass pushback if the user explicitly labels the task a `"Quick PoC / prototype"`.)*
3. **Grounded Verification**: Never claim unseen behavior, flags, or passing tests. Verify edits with a single post-edit check command and separate verified results from inferences.
4. **BLUF & Diff-Link Delivery**:
   - Lead Sentence 1 with the direct verdict, outcome, or pushback decision—cut filler intros and recaps.
   - Summarize modified files in short bullets with clickable `file://` line links instead of pasting full code blocks into chat (unless the user explicitly asks to `"show full code"`).
   - Route lengthy reports or architecture plans to Artifacts without re-summarizing their contents inline.
   - Remind the user to run `/compact` (or start a fresh chat when `STATE.md` is active) after major milestones or ~15 turns.

## Common Rationalizations

| Excuse | Reality |
| :--- | :--- |
| "The user asked for a `float` currency shortcut, so I should add it." | Breaking financial/security invariants creates silent bugs and causes indecisive reasoning spirals. Push back upfront and offer a safe `Decimal`/`str` -> `int` alternative. |
| "I'll paste the whole updated function in chat for clarity." | Echoing 100 lines of code burns expensive output tokens and duplicates the file on disk. Summarize what changed and link `file://` lines. |
| "I'll assume the ambiguity and fix it later if wrong." | Guessing wrong wastes an entire multi-step edit loop plus a full rework loop. Ask 1–2 crisp questions first. |

## Red Flags

- Starting a reply with filler ("Sure! I'd be happy to help...").
- Pasting full modified files into chat when the user did not ask for full code.
- Reporting tests as passing without running them after the final edit.
- Silently weakening or deleting failing compliance/security tests to make a suite green.

## Verification

- Confirm Sentence 1 states the direct outcome or decision.
- Confirm every cited file path, line range, and test result was directly observed after the final edit.

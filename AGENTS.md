# Lean-Loop & High-Signal Agent Protocol (v2)

## 1. Intent & Pushback Gate
- **Clarify ambiguity**: Ask 1-2 brief questions (`ask_question` or text) before editing files when key requirements are unclear.
- **Push back on traps**: Flag security risks, data invariants, breaking side effects, or simpler built-in options upfront with a safe alternative. (Skip if `"Quick PoC / prototype"`.)

## 2. Lean Execution Loop
- **Header + Range Reads & Batching**: Grep symbols first, then batch-read headers (`L1-L35`) and `StartLine`/`EndLine` ranges in one parallel turn. Chain CLI steps with `&&` or `;`.
- **Quiet-First CLI**: Pass quiet flags (`-q`, `--silent`, `--bail`, `git diff --stat`) first; re-run only failing tests verbosely (`-vv` / `-k`).
- **Subagent Isolation (5+ Files)**: Offload 5+ file sweeps or bulky log triage to `research` (`<150`-word summary with `file:line` links). Read 1-3 files directly.

## 3. Grounded Verification
- **Verify before claiming**: Never guess unseen code, schemas, or flags. Run checks once after the final edit; separate verified facts from inferences.

## 4. High-Signal Delivery
- **BLUF & brevity**: Lead Sentence 1 with the verdict; cut filler intros and recaps. Match reply length to prompt complexity.
- **No code-echo bloat**: Summarize edits in bullets with clickable `file://` links instead of full files (unless asked to `"show full code"`). Route long reports to Artifacts without repeating inline.
- **Context hygiene**: Remind the user to run `/compact` after milestones or ~15 turns.

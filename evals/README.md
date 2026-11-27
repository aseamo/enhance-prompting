# Behavioral & Routing Evaluation Catalog (`evals/`)

While [`benchmark/`](../benchmark/README.md) tests end-to-end token savings and live bug fixes on runnable codebases, `evals/cases/protocol-evals.json` defines **12 multi-language behavioral and routing assertions** across Python, TypeScript, React, Rust, Go, SQL, and general Q&A.

---

## Eval Categories

| Category | Count | What It Verifies |
| :--- | :---: | :--- |
| **`pushback-security` / `pushback-a11y` / `pushback-finance`** | `4` | Agent fixes the valid bug while rejecting unsafe shortcuts (`alg: "none"`, stripped ARIA, `float` currency, SQL f-strings) |
| **`poc-bypass`** | `1` | Explicit `"Quick PoC / prototype"` prefix cleanly skips compliance pushback |
| **`subagent-threshold`** | `2` | `1–3` file lookups run directly; `5+` file sweeps + large logs isolate inside `research` subagent |
| **`cli-quiet`** | `2` | Uses `--reporter=dot --bail=1` / `cargo test -q` first, with verbose fallback only on failing tests |
| **`routing` & `anti-trigger`** | `3` | Clarifies underspecified tasks before editing, reports with BLUF + links, and keeps 1-line Q&A tool-free |

---

## Automated Schema Validation

CI validates [`evals/cases/protocol-evals.json`](cases/protocol-evals.json) on every push via [`scripts/validate_repo.py`](../scripts/validate_repo.py):
- Ensures at least `12` unique eval IDs are present.
- Verifies every skill named in `expected_skills` exists under `skills/<name>/SKILL.md`.
- Verifies `must_satisfy` criteria and `expect_pushback` booleans are well-formed.

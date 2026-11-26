# Contributing to `enhance-prompting`

Thank you for helping improve low-token, high-signal AI engineering workflows! Every contribution—whether a protocol refinement, host setup guide, skill, or benchmark case—should preserve measurable token efficiency and cross-tool portability.

---

## Core Contribution Principles

1. **Compact Always-On Footprint**: Keep root `AGENTS.md` and `rules/AGENTS.md` strictly under **400 tokens**. Every extra line in an always-on rule is multiplied across every turn of every user session. Put detailed guidance in `skills/*/SKILL.md`, `references/`, or `docs/`.
2. **Measurable & Verifiable**: Changes claiming token or accuracy improvements should be tested against `benchmark/generate_fixture.py` (or include reproducible before/after telemetry).
3. **Cross-Tool Portable**: Avoid host-specific lock-in inside shared `AGENTS.md`, `skills/`, or `references/`. Host-specific instructions belong in `docs/<host>-setup.md`.
4. **Sanitized & Path-Neutral**: Never commit personal usernames, home-directory absolute paths (`C:\Users\<name>` or `/Users/<name>`), email addresses, API tokens, or local conversation IDs. Use `~/` or `<project-root>/` placeholders.

---

## Skill Format Specification (`skills/<name>/SKILL.md`)

Every skill directory under `skills/` must contain a `SKILL.md` starting with YAML frontmatter:

```markdown
---
name: lowercase-hyphen-name
description: What this skill does and when the agent should activate it (third-person).
---
```

Recommended sections inside `SKILL.md`:
- `## Overview`
- `## When to Use`
- `## Core Process`
- `## Common Rationalizations` (table of Excuse vs. Reality)
- `## Red Flags`
- `## Verification`

Keep `SKILL.md` concise; extract bulky tables or command matrices into `references/` and link them cleanly.

---

## Pre-PR Verification Checklist

Before opening a pull request:

1. **Check all relative links** in `README.md`, `docs/*.md`, and `skills/*/SKILL.md` resolve to real files.
2. **Run the benchmark fixture smoke test**:
   ```bash
   python benchmark/generate_fixture.py --output-dir benchmark/_tmp_verify
   cd benchmark/_tmp_verify/repo_baseline && python run_tests.py -q
   ```
   Confirm `test_11` reproduces the baseline failure (`10825 != 5413`) and clean up `benchmark/_tmp_verify/`.
3. **Scan for leaked local paths or secrets** before committing.
4. Keep commits atomic and explain *why* the change improves token usage, accuracy, or safety.

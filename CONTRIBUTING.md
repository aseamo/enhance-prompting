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

Before opening a pull request, run the full automated CI validation gate (identical to [`.github/workflows/verify.yml`](.github/workflows/verify.yml)):

```bash
python scripts/validate_repo.py
```

This single command verifies:
1. `AGENTS.md` and `rules/AGENTS.md` are synced and strictly `<= 400` tokens (`<= 1,600` chars).
2. All `skills/*/SKILL.md` frontmatter and required sections pass linting.
3. `plugin.json` and `evals/cases/protocol-evals.json` schemas are valid.
4. All relative Markdown links resolve on disk and no personal paths, `.env` files, or secrets exist.
5. All 4 Python and Node.js benchmark scenarios generate and pass baseline smoke grading.

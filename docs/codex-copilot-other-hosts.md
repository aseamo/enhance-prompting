# Using `enhance-prompting` with Codex, Copilot, Windsurf & Other Hosts

Because `AGENTS.md` and `SKILL.md` are open cross-industry Markdown conventions, `enhance-prompting` works across nearly every modern AI coding client.

---

## OpenAI Codex

Codex reads `AGENTS.md` natively from the repository root and `~/.codex/AGENTS.md` globally:

1. Copy [`AGENTS.md`](../AGENTS.md) to `~/.codex/AGENTS.md` (global) or your repo root (project).
2. Install skills via:
   ```bash
   npx skills add aseamo/enhance-prompting
   ```
3. Use `/compact` in Codex CLI after long exploration passes.

---

## Gemini CLI

Gemini CLI loads `GEMINI.md` / `AGENTS.md` and supports native skill discovery:

```bash
gemini skills install https://github.com/aseamo/enhance-prompting.git --path skills
```

Or copy [`AGENTS.md`](../AGENTS.md) into `~/.gemini/GEMINI.md` for global coverage.

---

## Windsurf

1. Copy [`AGENTS.md`](../AGENTS.md) to your repository root (or paste into `.windsurfrules` / global Windsurf rules).
2. Keep `.agents/memory/` opt-in per project using [`templates/AGENTS.with-second-brain.md`](../templates/AGENTS.with-second-brain.md).

---

## GitHub Copilot & Copilot CLI

- **IDE (VS Code / JetBrains)**: Copy [`AGENTS.md`](../AGENTS.md) into `.github/copilot-instructions.md` (or enable `AGENTS.md` support in Copilot Chat settings).
- **Copilot CLI**: Discovers `skills/` and [`plugin.json`](../plugin.json) directly from a cloned repo.

---

## OpenCode, Zed & Cline

- **OpenCode**: Copy `skills/*` into `.opencode/skills/` (or `~/.config/opencode/skills/`) and place [`AGENTS.md`](../AGENTS.md) at the repo root.
- **Zed**: Place [`AGENTS.md`](../AGENTS.md) in the project root or add it to your Zed Assistant rules library.
- **Cline**: Place [`AGENTS.md`](../AGENTS.md) inside `.clinerules` or `.clinerules/AGENTS.md`, and pair Architect/Act modes to mirror Stage 0 model routing.

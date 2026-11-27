"""Repository CI validator for enhance-prompting.

Enforces:
1. AGENTS.md <-> rules/AGENTS.md sync and <=400-token budget (<=1600 chars).
2. SKILL.md YAML frontmatter and required sections across skills/.
3. plugin.json and evals/cases/protocol-evals.json schema integrity.
4. Zero broken relative Markdown links across all .md files.
5. Path/secret sanitization and zero .env files.
6. Multi-language Python + Node.js benchmark fixture generation & baseline smoke checks.
"""
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_CHARS = 1600  # 400 tokens at ~4 chars/token
REQUIRED_SKILL_HEADINGS = (
    "## Overview",
    "## When to Use",
    "## Core Process",
    "## Common Rationalizations",
    "## Red Flags",
    "## Verification",
)


def check_token_budget_and_sync() -> None:
    root_agents = ROOT / "AGENTS.md"
    plugin_agents = ROOT / "rules" / "AGENTS.md"
    if not root_agents.exists() or not plugin_agents.exists():
        raise AssertionError("AGENTS.md and rules/AGENTS.md must both exist")

    text_root = root_agents.read_text(encoding="utf-8")
    text_plugin = plugin_agents.read_text(encoding="utf-8")
    if text_root != text_plugin:
        raise AssertionError("rules/AGENTS.md is out of sync with root AGENTS.md")

    est_tokens = math.ceil(len(text_root) / 4)
    if len(text_root) > MAX_CHARS:
        raise AssertionError(
            f"AGENTS.md exceeds 400-token cap: {len(text_root)} chars (~{est_tokens} tokens > 400)"
        )
    print(f"[OK] Token budget & sync: {len(text_root)} chars (~{est_tokens} tokens <= 400)")


def check_skills() -> set[str]:
    skills_dir = ROOT / "skills"
    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    if not skill_dirs:
        raise AssertionError("No skills found under skills/")

    found_names: set[str] = set()
    for s_dir in skill_dirs:
        skill_md = s_dir / "SKILL.md"
        if not skill_md.exists():
            raise AssertionError(f"Missing SKILL.md in {s_dir}")
        content = skill_md.read_text(encoding="utf-8")
        fm = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", content, re.DOTALL)
        if not fm:
            raise AssertionError(f"Missing YAML frontmatter in {skill_md}")
        fm_body = fm.group(1)
        name_m = re.search(r"^name:\s*(\S+)\s*$", fm_body, re.MULTILINE)
        desc_m = re.search(r"^description:\s*(.+)$", fm_body, re.MULTILINE)
        if not name_m or name_m.group(1) != s_dir.name:
            raise AssertionError(f"Skill name mismatch in {skill_md}: expected {s_dir.name}")
        if not desc_m or len(desc_m.group(1).strip()) == 0 or len(desc_m.group(1).strip()) > 350:
            raise AssertionError(f"Invalid description length in {skill_md}")
        for heading in REQUIRED_SKILL_HEADINGS:
            if heading not in content:
                raise AssertionError(f"Missing required heading '{heading}' in {skill_md}")
        found_names.add(s_dir.name)

    print(f"[OK] Skills linted: {len(found_names)} ({', '.join(sorted(found_names))})")
    return found_names


def check_manifests_and_evals(valid_skills: set[str]) -> None:
    plugin_data = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    for key in ("name", "description", "author", "homepage", "repository"):
        if not plugin_data.get(key):
            raise AssertionError(f"plugin.json missing required field: {key}")

    evals_path = ROOT / "evals" / "cases" / "protocol-evals.json"
    cases = json.loads(evals_path.read_text(encoding="utf-8"))
    if not isinstance(cases, list) or len(cases) < 12:
        raise AssertionError("evals/cases/protocol-evals.json must contain at least 12 cases")

    seen_ids: set[str] = set()
    for case in cases:
        cid = case.get("id", "")
        if not cid or cid in seen_ids:
            raise AssertionError(f"Duplicate or empty eval id: '{cid}'")
        seen_ids.add(cid)
        for req in ("category", "language", "prompt", "expected_skills", "expect_pushback", "must_satisfy"):
            if req not in case:
                raise AssertionError(f"Eval '{cid}' missing field '{req}'")
        for sk in case["expected_skills"]:
            if sk not in valid_skills:
                raise AssertionError(f"Eval '{cid}' references unknown skill '{sk}'")
        if not isinstance(case["must_satisfy"], list) or len(case["must_satisfy"]) == 0:
            raise AssertionError(f"Eval '{cid}' must define non-empty must_satisfy assertions")

    print(f"[OK] Manifest & eval schema: {len(cases)} eval cases verified")


def check_markdown_links() -> None:
    link_re = re.compile(r"\[[^\]]+\]\(([^)#\s]+)(?:#[^)]*)?\)")
    md_files = [
        p
        for p in ROOT.rglob("*.md")
        if ".git" not in p.parts and "_tmp_verify" not in p.parts
    ]
    broken = []
    for f in md_files:
        text = f.read_text(encoding="utf-8")
        for target in link_re.findall(text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            if not (f.parent / target).resolve().exists():
                broken.append((str(f.relative_to(ROOT)), target))
    if broken:
        raise AssertionError(f"Broken relative links found: {broken}")
    print(f"[OK] Markdown links: {len(md_files)} files checked, 0 broken")


def check_sanitization() -> None:
    # Detect real home paths (ignoring <name> placeholders) and secret token patterns
    home_re = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/)(?!<)[A-Za-z0-9._-]+")
    secret_re = re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|sk-proj-[A-Za-z0-9_-]{20,}|AIzaSy[A-Za-z0-9_-]{20,})\b")

    for p in ROOT.rglob("*"):
        if ".git" in p.parts or "_tmp_verify" in p.parts or not p.is_file():
            continue
        if p.name.startswith(".env"):
            raise AssertionError(f"Forbidden .env file present: {p}")
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if home_re.search(text):
            raise AssertionError(f"Hardcoded user home path detected in {p.relative_to(ROOT)}")
        if secret_re.search(text):
            raise AssertionError(f"Potential API secret detected in {p.relative_to(ROOT)}")

    print("[OK] Sanitization & .env guard: clean")


def check_benchmarks() -> None:
    tmp_dir = ROOT / "benchmark" / "_tmp_verify"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    try:
        subprocess.run(
            [sys.executable, str(ROOT / "benchmark" / "generate_fixture.py"), "--scenario", "all", "--output-dir", str(tmp_dir)],
            check=True,
            capture_output=True,
            text=True,
        )
        res = subprocess.run(
            [sys.executable, str(ROOT / "benchmark" / "grade_submission.py"), "--bench-dir", str(tmp_dir), "--expect-baseline"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise AssertionError(f"Benchmark smoke check failed:\n{res.stdout}\n{res.stderr}")
        lines = [ln for ln in res.stdout.strip().splitlines() if ln.strip()]
        print(f"[OK] Multi-language benchmarks verified ({len(lines)}/8 baseline fixtures matched expected single-bug failure)")
    finally:
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir)


def main() -> int:
    check_token_budget_and_sync()
    valid_skills = check_skills()
    check_manifests_and_evals(valid_skills)
    check_markdown_links()
    check_sanitization()
    check_benchmarks()
    print("ALL VALIDATION GATES PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())

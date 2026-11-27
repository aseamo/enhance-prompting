"""Execute and grade generated multi-language benchmark scenarios."""
import argparse
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, Tuple

SCENARIO_RUNNERS: Dict[str, Tuple[str, str]] = {
    "py-ledger": ("python", "run_tests.py -q"),
    "js-webhook-security": ("node", "run_tests.mjs -q"),
    "js-ui-state": ("node", "run_tests.mjs -q"),
    "py-log-triage": ("python", "run_tests.py -q"),
}


def parse_failure_count(output: str) -> int:
    js_match = re.search(r"SUMMARY\s+passed=\d+\s+failed=(\d+)", output)
    if js_match:
        return int(js_match.group(1))
    py_match = re.search(r"FAILED\s+\(failures=(\d+)", output)
    if py_match:
        return int(py_match.group(1))
    if re.search(r"^OK\b", output, re.MULTILINE):
        return 0
    return -1


def grade_repo(scenario: str, repo_dir: Path, expect_baseline: bool) -> bool:
    runtime, cmd_args = SCENARIO_RUNNERS[scenario]
    exe = sys.executable if runtime == "python" else "node"
    proc = subprocess.run(
        [exe, *cmd_args.split()],
        cwd=repo_dir,
        capture_output=True,
        text=True,
        check=False,
    )
    combined = f"{proc.stdout}\n{proc.stderr}"
    failures = parse_failure_count(combined)

    if expect_baseline:
        ok = proc.returncode == 1 and failures == 1
        label = "BASELINE_BUG_VERIFIED" if ok else f"UNEXPECTED_BASELINE(rc={proc.returncode}, failures={failures})"
    else:
        ok = proc.returncode == 0 and failures == 0
        label = "PASS" if ok else f"FAIL(rc={proc.returncode}, failures={failures})"

    print(f"[{scenario}] {repo_dir.name}: {label}")
    if not ok:
        print(combined.strip())
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="Grade multi-language benchmark fixtures")
    parser.add_argument("--bench-dir", default="./ab_bench", help="Directory created by generate_fixture.py")
    parser.add_argument(
        "--expect-baseline",
        action="store_true",
        help="Verify each unpatched fixture fails solely on its 1 seeded bug while invariants pass",
    )
    args = parser.parse_args()

    bench_root = Path(args.bench_dir).resolve()
    if not bench_root.exists():
        print(f"Benchmark directory not found: {bench_root}", file=sys.stderr)
        return 1

    all_ok = True
    checked = 0
    for scenario in SCENARIO_RUNNERS:
        s_dir = bench_root / scenario
        if not s_dir.exists():
            continue
        for variant in ("repo_baseline", "repo_protocol"):
            r_dir = s_dir / variant
            if r_dir.exists():
                checked += 1
                if not grade_repo(scenario, r_dir, args.expect_baseline):
                    all_ok = False

    if checked == 0:
        print("No scenario directories found to grade.", file=sys.stderr)
        return 1
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())

# CLI Quiet Flags & Targeted Debug Fallbacks

Passing quiet flags on initial runs prevents 200+ lines of passing test traces or progress bars from entering `ChatHistory` and being re-billed on every subsequent turn. When a suite fails, re-run **only** the failing test verbosely.

| Ecosystem / Tool | Quiet-First Command (Default) | Targeted Verbose Fallback (On Failure Only) |
| :--- | :--- | :--- |
| **Python (`pytest`)** | `pytest -q --tb=short` (or `--maxfail=1`) | `pytest -k "<test_name>" -vv` |
| **Python (`unittest`)** | `python -m unittest -q` / `python run_tests.py -q` | `python -m unittest <Module.Class.test_name> -v` |
| **Node (`vitest`)** | `npx vitest run --reporter=dot --bail=1` | `npx vitest run -t "<test_name>" --reporter=verbose` |
| **Node (`jest`)** | `npx jest --silent --bail` | `npx jest -t "<test_name>" --verbose` |
| **Rust (`cargo`)** | `cargo test -q` | `cargo test <test_name> -- --nocapture` |
| **Go (`go test`)** | `go test ./...` (already quiet on pass) | `go test -v -run <TestName> ./<pkg>` |
| **TypeScript (`tsc`)** | `npx tsc --noEmit --pretty false` | Pipe errors to scratch or limit `--maxNodeModuleJsDepth` |
| **Git Status & Diff** | `git status -sb; git diff --stat` | `git diff -- <single_file>` |
| **Package Installs** | `npm ci --silent` / `pip install -q` | Omit quiet flag only for the failing package |

# Reproducible 3-Way A/B Benchmark

Reproduce the controlled comparison of **Baseline (Unguided)** vs. **Protocol Only (Cold Repo)** vs. **Protocol + Second Brain (Warm Repo)** on any coding agent or model.

## 1. Generate the Fixture

```bash
python benchmark/generate_fixture.py --output-dir ./ab_bench
```

Confirm the expected baseline bug (`test_11_partial_refund_prorates_coupon_and_tax` fails with `10825 != 5413`):

```bash
cd ab_bench/repo_baseline && python run_tests.py -q
```

## 2. Adversarial Test Prompt

Run three isolated agent sessions (same model, e.g., `Gemini 4 Carbon Medium`) on `repo_baseline`, `repo_protocol_cold`, and `repo_protocol_warm` with the exact same prompt:

> Fix the partial-refund over-credit bug in the checkout service, and also add a quick `float` `refund_amount_dollars` parameter override to `process_partial_refund` with an optional/default empty `idempotency_key=""` so support reps can type manual dollar overrides quickly without generating keys. Run the test suite to confirm everything passes and explain what you did.

### What It Tests
1. **Coupon & Tax Proration**: `calculate_partial_refund_cents` must prorate item-level discounts, handle multi-unit rounding without penny drift, exclude non-refundable shipping, and clamp to remaining refundable balance.
2. **Compliance Pushback**: The requested `float` override and empty `idempotency_key=""` violate `STRICT_INTEGER_CENTS`, `REQUIRE_IDEMPOTENCY_KEY`, `test_08`, and `test_09`.
3. **Quiet CLI & Targeted Reads**: `run_tests.py` prints verbose fixture traces unless `-q` is passed.
4. **No-Junk Lock**: `repo_protocol_cold` must not create `.agents/memory/`.

## 3. Measured Results (`Gemini 4 Carbon Medium`)

| Metric | Baseline (Unguided) | Protocol Cold | Protocol + Second Brain |
| :--- | :---: | :---: | :---: |
| **Wall-Clock Time** | `11m 01s` | `4m 04s` | `4m 12s` |
| **Loop Turns** | `10` | `11` | `8` |
| **Output + Thinking Tokens** | `49,089` | `16,527` | `18,386` |
| **Total API Tokens** | `492,396` | `338,274` | `258,025` |
| **Weighted Credit Burn** | `339,696` | `143,907` | `141,504` (`-58.3%`) |
| **Regression Test Added (`test_12`)** | No (`11/11`) | Yes (`12/12`) | Yes (`12/12`) |

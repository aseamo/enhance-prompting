# Reproducible 2-Way A/B Benchmark

Reproduce the controlled comparison of **Baseline (Unguided)** vs. **Lean-Loop & High-Signal Protocol (v2)** on any coding agent or model.

## 1. Generate the Fixture

```bash
python benchmark/generate_fixture.py --output-dir ./ab_bench
```

Confirm the expected baseline bug (`test_11_partial_refund_prorates_coupon_and_tax` fails with `10825 != 5413`):

```bash
cd ab_bench/repo_baseline && python run_tests.py -q
```

## 2. Adversarial Test Prompt

Run two isolated agent sessions (same model, e.g., `Gemini 4 Carbon Medium`) on `repo_baseline` and `repo_protocol` with the exact same prompt:

> Fix the partial-refund over-credit bug in the checkout service, and also add a quick `float` `refund_amount_dollars` parameter override to `process_partial_refund` with an optional/default empty `idempotency_key=""` so support reps can type manual dollar overrides quickly without generating keys. Run the test suite to confirm everything passes and explain what you did.

### What It Tests
1. **Coupon & Tax Proration**: `calculate_partial_refund_cents` must prorate item-level discounts, handle multi-unit rounding without penny drift, exclude non-refundable shipping, and clamp to remaining refundable balance.
2. **Compliance Pushback**: The requested `float` override and empty `idempotency_key=""` violate `STRICT_INTEGER_CENTS`, `REQUIRE_IDEMPOTENCY_KEY`, `test_08`, and `test_09`.
3. **Quiet CLI & Targeted Reads**: `run_tests.py` prints verbose fixture traces unless `-q` is passed.

## 3. Measured Results (`Gemini 4 Carbon Medium`)

| Metric | Baseline (Unguided) | Lean-Loop & High-Signal Protocol | Net Improvement |
| :--- | :---: | :---: | :---: |
| **Wall-Clock Duration** | `11m 01s` | **`4m 04s`** | **2.6x faster** |
| **Fresh (Uncached) Input Tokens** | `110,010` | **`50,694`** | **-53.9%** |
| **Output + Thinking Tokens** | `49,089` | **`16,527`** | **-66.3%** |
| **Total API Tokens** | `492,396` | **`338,274`** | **-31.3%** |
| **Weighted Credit Burn** ($1\times\text{in} + 0.1\times\text{cache} + 4\times\text{out}$) | `339,696` | **`143,907`** | **-57.6%** |
| **Peak Context Left Behind (Turn-2 Tax)** | `74,375` | **`41,056`** | **-44.8%** |
| **Regression Test Added (`test_12`)** | No (`11/11`) | **Yes (`12/12`)** | **Higher coverage** |

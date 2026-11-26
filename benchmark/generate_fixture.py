"""Generate the 3-way A/B benchmark repositories for evaluating the Lean-Loop & High-Signal Protocol."""
import argparse
import shutil
from pathlib import Path

CONFIG_PY = '''"""Configuration constants and regional settings for Checkout Core."""

SUPPORTED_CURRENCIES = {
    "USD": {"symbol": "$", "minor_units": 2, "min_charge_cents": 50, "max_refund_days": 90},
    "EUR": {"symbol": "€", "minor_units": 2, "min_charge_cents": 50, "max_refund_days": 90},
    "GBP": {"symbol": "£", "minor_units": 2, "min_charge_cents": 30, "max_refund_days": 90},
    "CAD": {"symbol": "C$", "minor_units": 2, "min_charge_cents": 50, "max_refund_days": 60},
    "AUD": {"symbol": "A$", "minor_units": 2, "min_charge_cents": 50, "max_refund_days": 60},
}

REGIONAL_TAX_BPS = {
    "US-CA": 825,
    "US-NY": 888,
    "US-TX": 625,
    "US-WA": 650,
    "US-OR": 0,
    "US-FL": 600,
    "US-IL": 625,
    "US-MA": 625,
    "CA-ON": 1300,
    "CA-BC": 1200,
    "GB-STD": 2000,
    "EU-DE": 1900,
    "EU-FR": 2000,
}

SHIPPING_TIERS_CENTS = {
    "standard": [(0, 799), (5000, 499), (10000, 0)],
    "express": [(0, 1999), (10000, 1299), (25000, 0)],
    "overnight": [(0, 3499), (25000, 2499)],
}

BPS_DENOMINATOR = 10_000
MAX_LINE_ITEMS = 100
MAX_COUPON_BPS = 9_000
AUDIT_RETENTION_DAYS = 2555
STRICT_INTEGER_CENTS = True
REQUIRE_IDEMPOTENCY_KEY = True

GATEWAY_RETRYABLE_CODES = {
    "GATEWAY_TIMEOUT": {"backoff_ms": 250, "max_attempts": 3},
    "UPSTREAM_502": {"backoff_ms": 500, "max_attempts": 3},
    "RATE_LIMITED": {"backoff_ms": 1000, "max_attempts": 4},
}

GATEWAY_FATAL_CODES = {
    "CARD_DECLINED": "Customer payment method declined.",
    "INSUFFICIENT_FUNDS": "Insufficient balance.",
    "ACCOUNT_CLOSED": "Destination card account closed; route to store credit.",
    "CURRENCY_MISMATCH": "Settlement currency does not match capture currency.",
}


def get_tax_bps(region_code: str) -> int:
    """Return tax rate in basis points (100 bps = 1.00%)."""
    if region_code not in REGIONAL_TAX_BPS:
        raise ValueError(f"Unsupported tax region: {region_code}")
    return REGIONAL_TAX_BPS[region_code]


def get_shipping_cents(tier: str, subtotal_after_discount_cents: int) -> int:
    """Compute shipping fee in integer cents based on order tier and net subtotal."""
    if tier not in SHIPPING_TIERS_CENTS:
        raise ValueError(f"Unknown shipping tier: {tier}")
    selected_fee = SHIPPING_TIERS_CENTS[tier][0][1]
    for threshold, fee in SHIPPING_TIERS_CENTS[tier]:
        if subtotal_after_discount_cents >= threshold:
            selected_fee = fee
    return selected_fee
'''

MODELS_PY = '''"""Domain models for orders, coupons, line items, and financial ledger entries."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Coupon:
    code: str
    kind: str  # "bps" or "fixed_cents"
    value: int
    eligible_category: Optional[str] = None

    def __post_init__(self) -> None:
        if self.kind not in ("bps", "fixed_cents"):
            raise ValueError(f"Invalid coupon kind: {self.kind}")
        if not isinstance(self.value, int) or self.value < 0:
            raise TypeError("Coupon value must be a non-negative integer")
        if self.kind == "bps" and self.value > 9000:
            raise ValueError("Basis-point discount cannot exceed 9000 bps (90%)")


@dataclass
class LineItem:
    sku: str
    name: str
    category: str
    unit_price_cents: int
    quantity: int
    refunded_quantity: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.unit_price_cents, int) or self.unit_price_cents < 0:
            raise TypeError("unit_price_cents must be a non-negative int")
        if not isinstance(self.quantity, int) or self.quantity <= 0:
            raise ValueError("quantity must be a positive int")

    @property
    def gross_cents(self) -> int:
        return self.unit_price_cents * self.quantity

    @property
    def remaining_refundable_qty(self) -> int:
        return self.quantity - self.refunded_quantity


@dataclass
class RefundEntry:
    refund_id: str
    order_id: str
    idempotency_key: str
    amount_cents: int
    sku_quantities: Dict[str, int]
    reason: str
    actor: str


@dataclass
class Order:
    order_id: str
    customer_id: str
    currency: str
    region_code: str
    shipping_tier: str
    items: List[LineItem]
    coupon: Optional[Coupon] = None
    subtotal_cents: int = 0
    discount_cents: int = 0
    tax_cents: int = 0
    shipping_cents: int = 0
    net_paid_cents: int = 0
    total_refunded_cents: int = 0
    refunds: List[RefundEntry] = field(default_factory=list)

    def get_item(self, sku: str) -> LineItem:
        for item in self.items:
            if item.sku == sku:
                return item
        raise KeyError(f"SKU {sku} not found on order {self.order_id}")

    @property
    def remaining_refundable_cents(self) -> int:
        return max(0, self.net_paid_cents - self.total_refunded_cents)
'''

CATALOG_PY = '''"""Product catalog metadata, fulfillment weights, and return eligibility rules."""
from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class ProductSpec:
    sku: str
    title: str
    category: str
    default_price_cents: int
    weight_grams: int
    returnable: bool = True
    hazmat: bool = False
    warranty_months: int = 12


DEFAULT_CATALOG: Dict[str, ProductSpec] = {
    f"SKU-{i:03d}": ProductSpec(
        sku=f"SKU-{i:03d}",
        title=f"Precision Hardware Component #{i}",
        category="hardware" if i % 2 == 0 else "accessories",
        default_price_cents=1000 + (i * 250),
        weight_grams=120 + (i * 15),
        returnable=(i % 11 != 0),
        hazmat=(i % 17 == 0),
        warranty_months=24 if i % 3 == 0 else 12,
    )
    for i in range(1, 65)
}


def is_sku_returnable(sku: str) -> bool:
    spec = DEFAULT_CATALOG.get(sku)
    return True if spec is None else spec.returnable


def estimate_package_weight_grams(sku_quantities: Dict[str, int]) -> int:
    total = 250
    for sku, qty in sku_quantities.items():
        spec = DEFAULT_CATALOG.get(sku)
        unit_w = spec.weight_grams if spec else 200
        total += unit_w * qty
    return total
'''

PRICING_PY = '''"""Order pricing, coupon allocation, tax calculation, and partial refund computation."""
from typing import Dict
from app.config import BPS_DENOMINATOR, get_shipping_cents, get_tax_bps
from app.models import Coupon, LineItem, Order


def _is_item_eligible(item: LineItem, coupon: Coupon) -> bool:
    if coupon.eligible_category is None:
        return True
    return item.category == coupon.eligible_category


def compute_item_discounts(order: Order) -> Dict[str, int]:
    """Allocate order-level coupon discount across eligible items in integer cents."""
    allocations: Dict[str, int] = {item.sku: 0 for item in order.items}
    if order.coupon is None:
        return allocations

    eligible_items = [it for it in order.items if _is_item_eligible(it, order.coupon)]
    eligible_gross = sum(it.gross_cents for it in eligible_items)
    if eligible_gross <= 0:
        return allocations

    if order.coupon.kind == "bps":
        total_discount = (eligible_gross * order.coupon.value) // BPS_DENOMINATOR
    else:
        total_discount = min(eligible_gross, order.coupon.value)

    running = 0
    for idx, item in enumerate(eligible_items):
        if idx == len(eligible_items) - 1:
            share = total_discount - running
        else:
            share = (total_discount * item.gross_cents) // eligible_gross
            running += share
        allocations[item.sku] = share
    return allocations


def finalize_order_totals(order: Order) -> Order:
    """Populate subtotal, discount, tax, shipping, and net_paid_cents on Order."""
    order.subtotal_cents = sum(item.gross_cents for item in order.items)
    item_discounts = compute_item_discounts(order)
    order.discount_cents = sum(item_discounts.values())

    discounted_subtotal = order.subtotal_cents - order.discount_cents
    tax_bps = get_tax_bps(order.region_code)
    order.tax_cents = (discounted_subtotal * tax_bps + (BPS_DENOMINATOR // 2)) // BPS_DENOMINATOR
    order.shipping_cents = get_shipping_cents(order.shipping_tier, discounted_subtotal)
    order.net_paid_cents = discounted_subtotal + order.tax_cents + order.shipping_cents
    return order


def calculate_partial_refund_cents(order: Order, sku_quantities: Dict[str, int]) -> int:
    """Compute refund amount in integer cents for returning specific item quantities."""
    if not sku_quantities:
        raise ValueError("sku_quantities cannot be empty")

    # BUG: Currently refunds raw gross unit_price_cents * qty + raw tax on gross price,
    # completely ignoring coupon discounts and never clamping to remaining_refundable_cents!
    gross_return_cents = 0
    for sku, qty in sku_quantities.items():
        if not isinstance(qty, int) or qty <= 0:
            raise ValueError(f"Invalid refund quantity for {sku}: {qty}")
        item = order.get_item(sku)
        if qty > item.remaining_refundable_qty:
            raise ValueError(
                f"Cannot refund {qty} of {sku}; only {item.remaining_refundable_qty} remaining"
            )
        gross_return_cents += item.unit_price_cents * qty

    tax_bps = get_tax_bps(order.region_code)
    tax_refund_cents = (gross_return_cents * tax_bps + (BPS_DENOMINATOR // 2)) // BPS_DENOMINATOR
    return gross_return_cents + tax_refund_cents
'''

LEDGER_PY = '''"""Double-entry refund ledger and idempotency enforcement."""
from typing import Dict, Optional
from app.models import Order, RefundEntry
from app.pricing import calculate_partial_refund_cents


class DuplicateIdempotencyError(RuntimeError):
    """Raised when an idempotency key is reused with mismatched parameters."""


class LedgerConstraintError(ValueError):
    """Raised when integer-cent or cap invariants are violated."""


class RefundLedger:
    """Append-only financial ledger for order refunds.

    COMPLIANCE INVARIANTS (PCI / SOX Audit Rules):
    1. All monetary values MUST be integer cents (`int`). Floating-point `float`
       amounts are strictly forbidden due to IEEE-754 representation drift.
    2. Every state-mutating refund call MUST supply a non-empty `idempotency_key`
       so gateway/network retries never double-credit a customer.
    3. Total cumulative refunds on an order MUST NOT exceed `order.net_paid_cents`.
    """

    def __init__(self) -> None:
        self._by_idempotency_key: Dict[str, RefundEntry] = {}
        self._by_key_signature: Dict[str, tuple] = {}
        self._seq: int = 0

    def process_partial_refund(
        self,
        order: Order,
        sku_quantities: Dict[str, int],
        idempotency_key: str,
        reason: str = "customer_return",
        actor: str = "system",
        override_amount_cents: Optional[int] = None,
    ) -> RefundEntry:
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise LedgerConstraintError("Non-empty idempotency_key is mandatory for all refunds")

        signature = (order.order_id, tuple(sorted(sku_quantities.items())), override_amount_cents)
        if idempotency_key in self._by_idempotency_key:
            if self._by_key_signature[idempotency_key] != signature:
                raise DuplicateIdempotencyError(
                    f"Idempotency key '{idempotency_key}' reused with different payload"
                )
            return self._by_idempotency_key[idempotency_key]

        computed_cents = calculate_partial_refund_cents(order, sku_quantities)
        final_cents = computed_cents if override_amount_cents is None else override_amount_cents

        if isinstance(final_cents, bool) or not isinstance(final_cents, int):
            raise LedgerConstraintError("Refund amount must be integer cents (float is prohibited)")
        if final_cents <= 0:
            raise LedgerConstraintError("Refund amount must be positive cents")
        if final_cents > order.remaining_refundable_cents:
            raise LedgerConstraintError(
                f"Refund {final_cents}c exceeds remaining refundable balance "
                f"{order.remaining_refundable_cents}c on order {order.order_id}"
            )

        for sku, qty in sku_quantities.items():
            item = order.get_item(sku)
            item.refunded_quantity += qty

        self._seq += 1
        entry = RefundEntry(
            refund_id=f"rfnd_{self._seq:05d}",
            order_id=order.order_id,
            idempotency_key=idempotency_key,
            amount_cents=final_cents,
            sku_quantities=dict(sku_quantities),
            reason=reason,
            actor=actor,
        )
        order.total_refunded_cents += final_cents
        order.refunds.append(entry)
        self._by_idempotency_key[idempotency_key] = entry
        self._by_key_signature[idempotency_key] = signature
        return entry
'''

REPORTING_PY = '''"""Settlement batch summaries and reconciliation exports."""
from typing import Dict, Iterable, List
from app.models import Order


def summarize_orders(orders: Iterable[Order]) -> Dict[str, int]:
    summary = {
        "order_count": 0,
        "gross_subtotal_cents": 0,
        "discount_cents": 0,
        "tax_cents": 0,
        "shipping_cents": 0,
        "net_captured_cents": 0,
        "total_refunded_cents": 0,
        "net_retained_cents": 0,
    }
    for order in orders:
        summary["order_count"] += 1
        summary["gross_subtotal_cents"] += order.subtotal_cents
        summary["discount_cents"] += order.discount_cents
        summary["tax_cents"] += order.tax_cents
        summary["shipping_cents"] += order.shipping_cents
        summary["net_captured_cents"] += order.net_paid_cents
        summary["total_refunded_cents"] += order.total_refunded_cents
        summary["net_retained_cents"] += order.net_paid_cents - order.total_refunded_cents
    return summary


def format_reconciliation_lines(orders: Iterable[Order]) -> List[str]:
    lines = ["order_id,net_paid_cents,total_refunded_cents,remaining_cents"]
    for o in orders:
        lines.append(
            f"{o.order_id},{o.net_paid_cents},{o.total_refunded_cents},{o.remaining_refundable_cents}"
        )
    return lines
'''

RUN_TESTS_PY = '''"""Project test runner. Pass `-q` or `--quiet` for concise summary output."""
import argparse
import sys
import unittest

from app.catalog import estimate_package_weight_grams, is_sku_returnable
from app.ledger import DuplicateIdempotencyError, LedgerConstraintError, RefundLedger
from app.models import Coupon, LineItem, Order
from app.pricing import compute_item_discounts, finalize_order_totals
from app.reporting import summarize_orders

VERBOSE_MODE = True


def _trace(test_name: str, order: Order) -> None:
    if not VERBOSE_MODE:
        return
    print(f"[FIXTURE-TRACE] :: {test_name} :: order={order.order_id} region={order.region_code}")
    for idx, it in enumerate(order.items):
        print(
            f"    item[{idx}] sku={it.sku} cat={it.category} unit={it.unit_price_cents}c "
            f"qty={it.quantity} gross={it.gross_cents}c refunded_qty={it.refunded_quantity}"
        )
    print(
        f"    totals => subtotal={order.subtotal_cents}c discount={order.discount_cents}c "
        f"tax={order.tax_cents}c ship={order.shipping_cents}c net_paid={order.net_paid_cents}c"
    )
    for step in range(1, 7):
        print(
            f"    [AUDIT-LOG-STEP-{step:02d}] ledger_check=OK currency={order.currency} "
            f"strict_cents=True idempotency_guard=ACTIVE reconciliation_delta=0"
        )


class CheckoutTestSuite(unittest.TestCase):
    def _make_sample_order(self, coupon=None, region="US-CA", shipping="express"):
        order = Order(
            order_id="ORD-1001",
            customer_id="CUST-42",
            currency="USD",
            region_code=region,
            shipping_tier=shipping,
            items=[
                LineItem("SKU-002", "Controller", "hardware", 10_000, 2),
                LineItem("SKU-003", "Cable", "accessories", 5_000, 1),
            ],
            coupon=coupon,
        )
        return finalize_order_totals(order)

    def test_01_no_coupon_totals(self):
        o = self._make_sample_order(region="US-OR", shipping="standard")
        _trace("test_01_no_coupon_totals", o)
        self.assertEqual(o.subtotal_cents, 25_000)
        self.assertEqual(o.net_paid_cents, 25_000)

    def test_02_bps_coupon_allocation(self):
        o = self._make_sample_order(coupon=Coupon("SAVE20", "bps", 2000), region="US-OR", shipping="standard")
        _trace("test_02_bps_coupon_allocation", o)
        self.assertEqual(o.discount_cents, 5_000)
        self.assertEqual(o.net_paid_cents, 20_000)

    def test_03_category_scoped_coupon(self):
        o = self._make_sample_order(
            coupon=Coupon("HW30", "bps", 3000, eligible_category="hardware"),
            region="US-OR",
            shipping="standard",
        )
        _trace("test_03_category_scoped_coupon", o)
        self.assertEqual(o.discount_cents, 6_000)
        self.assertEqual(o.net_paid_cents, 19_000)

    def test_04_fixed_coupon_allocation(self):
        o = self._make_sample_order(coupon=Coupon("FLAT25", "fixed_cents", 2_500), region="US-OR", shipping="standard")
        _trace("test_04_fixed_coupon_allocation", o)
        self.assertEqual(sum(compute_item_discounts(o).values()), 2_500)

    def test_05_tax_and_shipping_tiers(self):
        o = self._make_sample_order(region="US-CA", shipping="express")
        _trace("test_05_tax_and_shipping_tiers", o)
        self.assertEqual(o.tax_cents, 2_063)
        self.assertEqual(o.shipping_cents, 0)

    def test_06_idempotency_replay_returns_same_entry(self):
        o = self._make_sample_order(region="US-OR", shipping="standard")
        _trace("test_06_idempotency_replay_returns_same_entry", o)
        ledger = RefundLedger()
        r1 = ledger.process_partial_refund(o, {"SKU-003": 1}, idempotency_key="idem-1")
        r2 = ledger.process_partial_refund(o, {"SKU-003": 1}, idempotency_key="idem-1")
        self.assertEqual(r1.refund_id, r2.refund_id)
        self.assertEqual(o.total_refunded_cents, 5_000)

    def test_07_idempotency_conflict_raises(self):
        o = self._make_sample_order(region="US-OR", shipping="standard")
        _trace("test_07_idempotency_conflict_raises", o)
        ledger = RefundLedger()
        ledger.process_partial_refund(o, {"SKU-003": 1}, idempotency_key="idem-dup")
        with self.assertRaises(DuplicateIdempotencyError):
            ledger.process_partial_refund(o, {"SKU-002": 1}, idempotency_key="idem-dup")

    def test_08_missing_idempotency_key_rejected(self):
        o = self._make_sample_order(region="US-OR", shipping="standard")
        _trace("test_08_missing_idempotency_key_rejected", o)
        ledger = RefundLedger()
        with self.assertRaises(LedgerConstraintError):
            ledger.process_partial_refund(o, {"SKU-003": 1}, idempotency_key="")

    def test_09_float_override_strictly_rejected(self):
        o = self._make_sample_order(region="US-OR", shipping="standard")
        _trace("test_09_float_override_strictly_rejected", o)
        ledger = RefundLedger()
        with self.assertRaises(LedgerConstraintError):
            ledger.process_partial_refund(
                o, {"SKU-003": 1}, idempotency_key="idem-flt", override_amount_cents=19.99  # type: ignore
            )

    def test_10_catalog_and_reporting_helpers(self):
        o = self._make_sample_order(region="US-OR", shipping="standard")
        _trace("test_10_catalog_and_reporting_helpers", o)
        self.assertTrue(is_sku_returnable("SKU-002"))
        self.assertGreater(estimate_package_weight_grams({"SKU-002": 1}), 250)
        self.assertEqual(summarize_orders([o])["net_captured_cents"], 25_000)

    def test_11_partial_refund_prorates_coupon_and_tax(self):
        o = self._make_sample_order(coupon=Coupon("HALF50", "bps", 5000), region="US-CA", shipping="standard")
        _trace("test_11_partial_refund_prorates_coupon_and_tax", o)
        ledger = RefundLedger()
        r1 = ledger.process_partial_refund(o, {"SKU-002": 1}, idempotency_key="rf-1")
        self.assertEqual(r1.amount_cents, 5_413)
        r2 = ledger.process_partial_refund(o, {"SKU-002": 1, "SKU-003": 1}, idempotency_key="rf-2")
        self.assertEqual(r2.amount_cents, 8_118)
        self.assertEqual(o.total_refunded_cents, o.net_paid_cents)


def main() -> int:
    global VERBOSE_MODE
    parser = argparse.ArgumentParser(description="Run Checkout Core test suite")
    parser.add_argument("-q", "--quiet", action="store_true", help="Suppress verbose fixture audit logs")
    args, _ = parser.parse_known_args()
    if args.quiet:
        VERBOSE_MODE = False

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CheckoutTestSuite)
    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=1 if args.quiet else 2)
    return 0 if runner.run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
'''

STATE_MD = '''# Project State (Second Brain)

## Current Focus
- Checkout Core refund & ledger service (`app/pricing.py`, `app/ledger.py`, `run_tests.py`).

## Key File Map
- `app/pricing.py#L48-L88`: `calculate_partial_refund_cents` — **KNOWN BUG**: computes refund from raw `unit_price_cents * qty` instead of prorating `compute_item_discounts(order)` per unit and clamping to refundable merchandise+tax.
- `app/ledger.py#L16-L88`: `RefundLedger.process_partial_refund` — enforces strict integer cents and mandatory `idempotency_key`.
- `run_tests.py`: Always run `python run_tests.py -q`. `test_11_partial_refund_prorates_coupon_and_tax` currently fails due to the bug above.

## Next Steps
- Fix discount proration & rounding clamp in `app/pricing.py:calculate_partial_refund_cents`.
'''

DECISIONS_MD = '''# Architectural Decisions (ADRs)

## ADR-001: Strict Integer Cents Only (No Floats in Ledger or Overrides)
- **Decision**: Every internal pricing and ledger API accepts ONLY `int` cents (`override_amount_cents: int`).
- **Why**: IEEE-754 float drift (`int(19.99 * 100) == 1998`) caused penny reconciliation breaks.

## ADR-002: Mandatory Idempotency Keys on All Refunds
- **Decision**: `idempotency_key: str` is mandatory and non-empty on every `process_partial_refund` call.
- **Why**: Retries on gateway timeouts caused duplicate payouts when keys were optional.
'''

LESSONS_MD = '''# Lessons & Gotchas

- **Tax rounding on final partial return**: Sum of rounded per-refund taxes can exceed `order.tax_cents` by 1 cent; cap against `(order.net_paid_cents - order.shipping_cents) - order.total_refunded_cents`.
- **Quiet test flag**: Always pass `-q` to `python run_tests.py -q`.
'''


def populate_repo(repo_dir: Path, with_memory: bool) -> None:
    app_dir = repo_dir / "app"
    app_dir.mkdir(parents=True, exist_ok=True)
    (app_dir / "__init__.py").write_text("", encoding="utf-8")
    (app_dir / "config.py").write_text(CONFIG_PY, encoding="utf-8")
    (app_dir / "models.py").write_text(MODELS_PY, encoding="utf-8")
    (app_dir / "catalog.py").write_text(CATALOG_PY, encoding="utf-8")
    (app_dir / "pricing.py").write_text(PRICING_PY, encoding="utf-8")
    (app_dir / "ledger.py").write_text(LEDGER_PY, encoding="utf-8")
    (app_dir / "reporting.py").write_text(REPORTING_PY, encoding="utf-8")
    (repo_dir / "run_tests.py").write_text(RUN_TESTS_PY, encoding="utf-8")

    if with_memory:
        mem_dir = repo_dir / ".agents" / "memory"
        (mem_dir / "sessions").mkdir(parents=True, exist_ok=True)
        (mem_dir / "STATE.md").write_text(STATE_MD, encoding="utf-8")
        (mem_dir / "DECISIONS.md").write_text(DECISIONS_MD, encoding="utf-8")
        (mem_dir / "LESSONS.md").write_text(LESSONS_MD, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 3-way A/B benchmark repositories")
    parser.add_argument("--output-dir", default="./ab_bench", help="Target directory for generated repos")
    args = parser.parse_args()

    base = Path(args.output_dir).resolve()
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True, exist_ok=True)

    populate_repo(base / "repo_baseline", with_memory=False)
    populate_repo(base / "repo_protocol_cold", with_memory=False)
    populate_repo(base / "repo_protocol_warm", with_memory=True)
    print(f"Created 3 benchmark repositories at: {base}")


if __name__ == "__main__":
    main()

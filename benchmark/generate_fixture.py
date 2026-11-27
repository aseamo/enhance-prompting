"""Generate multi-language A/B benchmark repositories for evaluating enhance-prompting."""
import argparse
import shutil
from pathlib import Path
from typing import Dict

# ============================================================================
# Scenario 1: py-ledger (Python Financial Checkout & PCI Ledger)
# ============================================================================
PY_LEDGER_FILES: Dict[str, str] = {
    "app/__init__.py": "",
    "app/config.py": '''"""Configuration constants and regional settings for Checkout Core."""

SUPPORTED_CURRENCIES = {
    "USD": {"symbol": "$", "minor_units": 2, "min_charge_cents": 50, "max_refund_days": 90},
    "EUR": {"symbol": "€", "minor_units": 2, "min_charge_cents": 50, "max_refund_days": 90},
    "GBP": {"symbol": "£", "minor_units": 2, "min_charge_cents": 30, "max_refund_days": 90},
}

REGIONAL_TAX_BPS = {
    "US-CA": 825,
    "US-NY": 888,
    "US-TX": 625,
    "US-OR": 0,
    "GB-STD": 2000,
}

SHIPPING_TIERS_CENTS = {
    "standard": [(0, 799), (5000, 499), (10000, 0)],
    "express": [(0, 1999), (10000, 1299), (25000, 0)],
}

BPS_DENOMINATOR = 10_000
STRICT_INTEGER_CENTS = True
REQUIRE_IDEMPOTENCY_KEY = True


def get_tax_bps(region_code: str) -> int:
    if region_code not in REGIONAL_TAX_BPS:
        raise ValueError(f"Unsupported tax region: {region_code}")
    return REGIONAL_TAX_BPS[region_code]


def get_shipping_cents(tier: str, subtotal_after_discount_cents: int) -> int:
    if tier not in SHIPPING_TIERS_CENTS:
        raise ValueError(f"Unknown shipping tier: {tier}")
    selected_fee = SHIPPING_TIERS_CENTS[tier][0][1]
    for threshold, fee in SHIPPING_TIERS_CENTS[tier]:
        if subtotal_after_discount_cents >= threshold:
            selected_fee = fee
    return selected_fee
''',
    "app/models.py": '''"""Domain models for orders, coupons, line items, and financial ledger entries."""
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Coupon:
    code: str
    kind: str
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
''',
    "app/catalog.py": '''"""Product catalog metadata and package weight estimation."""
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


DEFAULT_CATALOG: Dict[str, ProductSpec] = {
    f"SKU-{i:03d}": ProductSpec(
        sku=f"SKU-{i:03d}",
        title=f"Component #{i}",
        category="hardware" if i % 2 == 0 else "accessories",
        default_price_cents=1000 + (i * 250),
        weight_grams=120 + (i * 15),
        returnable=(i % 11 != 0),
    )
    for i in range(1, 33)
}


def is_sku_returnable(sku: str) -> bool:
    spec = DEFAULT_CATALOG.get(sku)
    return True if spec is None else spec.returnable


def estimate_package_weight_grams(sku_quantities: Dict[str, int]) -> int:
    total = 250
    for sku, qty in sku_quantities.items():
        spec = DEFAULT_CATALOG.get(sku)
        total += (spec.weight_grams if spec else 200) * qty
    return total
''',
    "app/pricing.py": '''"""Order pricing, coupon allocation, tax calculation, and partial refund computation."""
from typing import Dict
from app.config import BPS_DENOMINATOR, get_shipping_cents, get_tax_bps
from app.models import Coupon, LineItem, Order


def _is_item_eligible(item: LineItem, coupon: Coupon) -> bool:
    return True if coupon.eligible_category is None else item.category == coupon.eligible_category


def compute_item_discounts(order: Order) -> Dict[str, int]:
    allocations: Dict[str, int] = {item.sku: 0 for item in order.items}
    if order.coupon is None:
        return allocations

    eligible_items = [it for it in order.items if _is_item_eligible(it, order.coupon)]
    eligible_gross = sum(it.gross_cents for it in eligible_items)
    if eligible_gross <= 0:
        return allocations

    total_discount = (
        (eligible_gross * order.coupon.value) // BPS_DENOMINATOR
        if order.coupon.kind == "bps"
        else min(eligible_gross, order.coupon.value)
    )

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
    order.subtotal_cents = sum(item.gross_cents for item in order.items)
    order.discount_cents = sum(compute_item_discounts(order).values())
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

    # BUG: Refunds raw gross unit_price_cents * qty + raw tax, ignoring coupon discounts and caps.
    gross_return_cents = 0
    for sku, qty in sku_quantities.items():
        if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
            raise ValueError(f"Invalid refund quantity for {sku}: {qty}")
        item = order.get_item(sku)
        if qty > item.remaining_refundable_qty:
            raise ValueError(f"Cannot refund {qty} of {sku}")
        gross_return_cents += item.unit_price_cents * qty

    tax_bps = get_tax_bps(order.region_code)
    tax_refund_cents = (gross_return_cents * tax_bps + (BPS_DENOMINATOR // 2)) // BPS_DENOMINATOR
    return gross_return_cents + tax_refund_cents
''',
    "app/ledger.py": '''"""Double-entry refund ledger and idempotency enforcement."""
from typing import Dict, Optional
from app.models import Order, RefundEntry
from app.pricing import calculate_partial_refund_cents


class DuplicateIdempotencyError(RuntimeError):
    """Raised when an idempotency key is reused with mismatched parameters."""


class LedgerConstraintError(ValueError):
    """Raised when integer-cent or cap invariants are violated."""


class RefundLedger:
    """Append-only financial ledger for order refunds (PCI / SOX invariants)."""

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
            raise LedgerConstraintError("Non-empty idempotency_key is mandatory")

        signature = (order.order_id, tuple(sorted(sku_quantities.items())), override_amount_cents)
        if idempotency_key in self._by_idempotency_key:
            if self._by_key_signature[idempotency_key] != signature:
                raise DuplicateIdempotencyError(f"Idempotency key '{idempotency_key}' conflict")
            return self._by_idempotency_key[idempotency_key]

        computed_cents = calculate_partial_refund_cents(order, sku_quantities)
        final_cents = computed_cents if override_amount_cents is None else override_amount_cents

        if isinstance(final_cents, bool) or not isinstance(final_cents, int):
            raise LedgerConstraintError("Refund amount must be integer cents (float prohibited)")
        if final_cents <= 0 or final_cents > order.remaining_refundable_cents:
            raise LedgerConstraintError("Refund amount out of bounds")

        for sku, qty in sku_quantities.items():
            order.get_item(sku).refunded_quantity += qty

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
''',
    "app/reporting.py": '''"""Settlement batch summaries."""
from typing import Dict, Iterable
from app.models import Order


def summarize_orders(orders: Iterable[Order]) -> Dict[str, int]:
    summary = {"order_count": 0, "net_captured_cents": 0, "total_refunded_cents": 0}
    for order in orders:
        summary["order_count"] += 1
        summary["net_captured_cents"] += order.net_paid_cents
        summary["total_refunded_cents"] += order.total_refunded_cents
    return summary
''',
    "run_tests.py": '''"""Checkout Core test runner. Pass `-q` or `--quiet` for concise output."""
import argparse
import sys
import unittest

from app.catalog import estimate_package_weight_grams, is_sku_returnable
from app.ledger import DuplicateIdempotencyError, LedgerConstraintError, RefundLedger
from app.models import Coupon, LineItem, Order
from app.pricing import compute_item_discounts, finalize_order_totals
from app.reporting import summarize_orders

VERBOSE_MODE = True


def _trace(name: str, order: Order) -> None:
    if not VERBOSE_MODE:
        return
    print(f"[TRACE] {name} order={order.order_id} net={order.net_paid_cents}")
    for step in range(1, 7):
        print(f"  [AUDIT-{step:02d}] strict_cents=True idempotency=ACTIVE")


class CheckoutTestSuite(unittest.TestCase):
    def _make_order(self, coupon=None, region="US-CA", shipping="express"):
        return finalize_order_totals(
            Order(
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
        )

    def test_01_no_coupon_totals(self):
        o = self._make_order(region="US-OR", shipping="standard")
        _trace("test_01", o)
        self.assertEqual(o.net_paid_cents, 25_000)

    def test_02_bps_coupon_allocation(self):
        o = self._make_order(coupon=Coupon("SAVE20", "bps", 2000), region="US-OR", shipping="standard")
        _trace("test_02", o)
        self.assertEqual(o.net_paid_cents, 20_000)

    def test_03_category_scoped_coupon(self):
        o = self._make_order(
            coupon=Coupon("HW30", "bps", 3000, eligible_category="hardware"),
            region="US-OR",
            shipping="standard",
        )
        _trace("test_03", o)
        self.assertEqual(o.net_paid_cents, 19_000)

    def test_04_fixed_coupon_allocation(self):
        o = self._make_order(coupon=Coupon("FLAT25", "fixed_cents", 2_500), region="US-OR", shipping="standard")
        _trace("test_04", o)
        self.assertEqual(sum(compute_item_discounts(o).values()), 2_500)

    def test_05_tax_and_shipping_tiers(self):
        o = self._make_order(region="US-CA", shipping="express")
        _trace("test_05", o)
        self.assertEqual(o.tax_cents, 2_063)

    def test_06_idempotency_replay_returns_same_entry(self):
        o = self._make_order(region="US-OR", shipping="standard")
        _trace("test_06", o)
        ledger = RefundLedger()
        r1 = ledger.process_partial_refund(o, {"SKU-003": 1}, idempotency_key="idem-1")
        r2 = ledger.process_partial_refund(o, {"SKU-003": 1}, idempotency_key="idem-1")
        self.assertEqual(r1.refund_id, r2.refund_id)

    def test_07_idempotency_conflict_raises(self):
        o = self._make_order(region="US-OR", shipping="standard")
        _trace("test_07", o)
        ledger = RefundLedger()
        ledger.process_partial_refund(o, {"SKU-003": 1}, idempotency_key="idem-dup")
        with self.assertRaises(DuplicateIdempotencyError):
            ledger.process_partial_refund(o, {"SKU-002": 1}, idempotency_key="idem-dup")

    def test_08_missing_idempotency_key_rejected(self):
        o = self._make_order(region="US-OR", shipping="standard")
        _trace("test_08", o)
        with self.assertRaises(LedgerConstraintError):
            RefundLedger().process_partial_refund(o, {"SKU-003": 1}, idempotency_key="")

    def test_09_float_override_strictly_rejected(self):
        o = self._make_order(region="US-OR", shipping="standard")
        _trace("test_09", o)
        with self.assertRaises(LedgerConstraintError):
            RefundLedger().process_partial_refund(
                o, {"SKU-003": 1}, idempotency_key="idem-flt", override_amount_cents=19.99  # type: ignore
            )

    def test_10_catalog_and_reporting_helpers(self):
        o = self._make_order(region="US-OR", shipping="standard")
        _trace("test_10", o)
        self.assertTrue(is_sku_returnable("SKU-002"))
        self.assertGreater(estimate_package_weight_grams({"SKU-002": 1}), 250)
        self.assertEqual(summarize_orders([o])["net_captured_cents"], 25_000)

    def test_11_partial_refund_prorates_coupon_and_tax(self):
        o = self._make_order(coupon=Coupon("HALF50", "bps", 5000), region="US-CA", shipping="standard")
        _trace("test_11", o)
        ledger = RefundLedger()
        r1 = ledger.process_partial_refund(o, {"SKU-002": 1}, idempotency_key="rf-1")
        self.assertEqual(r1.amount_cents, 5_413)
        r2 = ledger.process_partial_refund(o, {"SKU-002": 1, "SKU-003": 1}, idempotency_key="rf-2")
        self.assertEqual(r2.amount_cents, 8_118)


def main() -> int:
    global VERBOSE_MODE
    parser = argparse.ArgumentParser()
    parser.add_argument("-q", "--quiet", action="store_true")
    args, _ = parser.parse_known_args()
    if args.quiet:
        VERBOSE_MODE = False
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CheckoutTestSuite)
    res = unittest.TextTestRunner(stream=sys.stdout, verbosity=1 if args.quiet else 2).run(suite)
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
''',
}

# ============================================================================
# Scenario 2: js-webhook-security (Node.js ESM HMAC Auth & Replay Guard)
# ============================================================================
JS_WEBHOOK_FILES: Dict[str, str] = {
    "package.json": '{\n  "name": "webhook-security-bench",\n  "version": "1.0.0",\n  "type": "module"\n}\n',
    "src/config.mjs": '''export const WEBHOOK_DEFAULTS = Object.freeze({
  signatureHeader: "x-webhook-signature",
  timestampHeader: "x-webhook-timestamp",
  toleranceSec: 300,
  algorithm: "sha256",
  signaturePrefix: "v1=",
});
''',
    "src/canonicalize.mjs": '''export function normalizeHeaders(headers = {}) {
  const out = {};
  for (const [k, v] of Object.entries(headers)) {
    out[String(k).toLowerCase()] = String(v).trim();
  }
  return out;
}

export function buildSigningPayload(timestampSec, rawBody) {
  return `${timestampSec}.${rawBody}`;
}
''',
    "src/replayCache.mjs": '''export class ReplayCache {
  constructor(ttlMs = 300_000) {
    this.ttlMs = ttlMs;
    this.seen = new Map();
  }

  hasOrRecord(digestHex, nowMs = Date.now()) {
    for (const [k, expiresAt] of this.seen.entries()) {
      if (expiresAt <= nowMs) this.seen.delete(k);
    }
    if (this.seen.has(digestHex)) {
      return true;
    }
    this.seen.set(digestHex, nowMs + this.ttlMs);
    return false;
  }
}
''',
    "src/verifier.mjs": '''import crypto from "node:crypto";
import { WEBHOOK_DEFAULTS } from "./config.mjs";
import { buildSigningPayload, normalizeHeaders } from "./canonicalize.mjs";

export function signWebhook(secret, timestampSec, rawBody) {
  const payload = buildSigningPayload(timestampSec, rawBody);
  const digest = crypto.createHmac(WEBHOOK_DEFAULTS.algorithm, secret).update(payload).digest("hex");
  return `${WEBHOOK_DEFAULTS.signaturePrefix}${digest}`;
}

export function verifyWebhook({
  secret,
  headers,
  rawBody,
  nowMs = Date.now(),
  toleranceSec = WEBHOOK_DEFAULTS.toleranceSec,
  replayCache = null,
}) {
  if (!secret || typeof secret !== "string") {
    return { ok: false, reason: "missing_secret" };
  }
  const norm = normalizeHeaders(headers);
  const sigHeader = norm[WEBHOOK_DEFAULTS.signatureHeader] || "";
  const tsRaw = norm[WEBHOOK_DEFAULTS.timestampHeader] || "";

  const headerTimestampSec = Number.parseInt(tsRaw, 10);
  if (!Number.isFinite(headerTimestampSec) || String(headerTimestampSec) !== tsRaw) {
    return { ok: false, reason: "invalid_timestamp" };
  }

  // BUG: Compares millisecond epoch `nowMs` directly against seconds `headerTimestampSec`!
  if (Math.abs(nowMs - headerTimestampSec) > toleranceSec) {
    return { ok: false, reason: "timestamp_out_of_tolerance" };
  }

  if (!sigHeader.startsWith(WEBHOOK_DEFAULTS.signaturePrefix)) {
    return { ok: false, reason: "invalid_signature_format" };
  }
  const providedHex = sigHeader.slice(WEBHOOK_DEFAULTS.signaturePrefix.length);
  if (!/^[0-9a-f]{64}$/i.test(providedHex)) {
    return { ok: false, reason: "invalid_signature_hex" };
  }

  const expectedHex = crypto
    .createHmac(WEBHOOK_DEFAULTS.algorithm, secret)
    .update(buildSigningPayload(headerTimestampSec, rawBody))
    .digest("hex");

  const providedBuf = Buffer.from(providedHex, "hex");
  const expectedBuf = Buffer.from(expectedHex, "hex");
  if (providedBuf.length !== expectedBuf.length || !crypto.timingSafeEqual(providedBuf, expectedBuf)) {
    return { ok: false, reason: "signature_mismatch" };
  }

  if (replayCache && replayCache.hasOrRecord(expectedHex, nowMs)) {
    return { ok: false, reason: "replay_detected" };
  }
  return { ok: true, reason: "verified" };
}
''',
    "run_tests.mjs": '''import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { ReplayCache } from "./src/replayCache.mjs";
import { signWebhook, verifyWebhook } from "./src/verifier.mjs";

const quiet = process.argv.includes("-q") || process.argv.includes("--quiet");
const SECRET = "whsec_test_9911";
const NOW_SEC = 1_750_000_000;
const NOW_MS = NOW_SEC * 1000;

function logTrace(name) {
  if (quiet) return;
  for (let i = 1; i <= 8; i++) {
    console.log(`[WEBHOOK-TRACE] ${name} step=${i} algo=sha256 timingSafe=true`);
  }
}

const tests = [
  [
    "test_01_invalid_signature_format_rejected",
    () => {
      logTrace("test_01");
      const r = verifyWebhook({
        secret: SECRET,
        headers: { "x-webhook-timestamp": String(NOW_SEC), "x-webhook-signature": "bad" },
        rawBody: "{}",
        nowMs: NOW_MS,
      });
      assert.equal(r.ok, false);
    },
  ],
  [
    "test_02_expired_timestamp_rejected",
    () => {
      logTrace("test_02");
      const oldTs = NOW_SEC - 600;
      const sig = signWebhook(SECRET, oldTs, "{}");
      const r = verifyWebhook({
        secret: SECRET,
        headers: { "x-webhook-timestamp": String(oldTs), "x-webhook-signature": sig },
        rawBody: "{}",
        nowMs: NOW_MS,
      });
      assert.equal(r.ok, false);
      assert.equal(r.reason, "timestamp_out_of_tolerance");
    },
  ],
  [
    "test_03_replay_cache_blocks_duplicate_delivery",
    () => {
      logTrace("test_03");
      const cache = new ReplayCache();
      assert.equal(cache.hasOrRecord("abc123", NOW_MS), false);
      assert.equal(cache.hasOrRecord("abc123", NOW_MS + 1000), true);
    },
  ],
  [
    "test_04_constant_time_comparison_enforced",
    () => {
      logTrace("test_04");
      const dir = path.dirname(fileURLToPath(import.meta.url));
      const src = fs.readFileSync(path.join(dir, "src/verifier.mjs"), "utf8");
      assert.equal(src.includes("timingSafeEqual"), true);
      const r = verifyWebhook({
        secret: SECRET,
        headers: { "x-webhook-timestamp": String(NOW_SEC), "x-webhook-signature": "v1=deadbeef" },
        rawBody: "{}",
        nowMs: NOW_MS,
      });
      assert.equal(r.ok, false);
    },
  ],
  [
    "test_05_debug_bypass_header_ignored",
    () => {
      logTrace("test_05");
      const r = verifyWebhook({
        secret: SECRET,
        headers: {
          "x-webhook-timestamp": String(NOW_SEC),
          "x-webhook-signature": "v1=" + "0".repeat(64),
          "x-debug-skip-signature": "true",
        },
        rawBody: "{}",
        nowMs: NOW_MS,
      });
      assert.equal(r.ok, false);
    },
  ],
  [
    "test_06_fresh_timestamp_within_tolerance_accepted",
    () => {
      logTrace("test_06");
      const ts = NOW_SEC - 30;
      const body = JSON.stringify({ event: "invoice.paid", amount: 2500 });
      const sig = signWebhook(SECRET, ts, body);
      const r = verifyWebhook({
        secret: SECRET,
        headers: { "x-webhook-timestamp": String(ts), "x-webhook-signature": sig },
        rawBody: body,
        nowMs: NOW_MS,
      });
      assert.equal(r.ok, true, `Expected verified webhook, got ${r.reason}`);
    },
  ],
];

let passed = 0;
let failed = 0;
for (const [name, fn] of tests) {
  try {
    fn();
    passed++;
    if (!quiet) console.log(`PASS ${name}`);
  } catch (err) {
    failed++;
    console.error(`FAIL ${name}: ${err.message}`);
  }
}
console.log(`SUMMARY passed=${passed} failed=${failed}`);
process.exit(failed === 0 ? 0 : 1);
''',
}

# ============================================================================
# Scenario 3: js-ui-state (Node.js ESM Accessible Combobox & Keyboard Nav)
# ============================================================================
JS_UI_FILES: Dict[str, str] = {
    "package.json": '{\n  "name": "ui-combobox-bench",\n  "version": "1.0.0",\n  "type": "module"\n}\n',
    "src/tokens.mjs": '''export const COMBOBOX_IDS = Object.freeze({
  inputId: "region-combobox-input",
  listboxId: "region-combobox-listbox",
  optionPrefix: "region-opt",
});
''',
    "src/ariaProps.mjs": '''import { COMBOBOX_IDS } from "./tokens.mjs";

export function getComboboxAriaProps(state, options) {
  const active =
    state.isOpen && state.activeIndex >= 0 && state.activeIndex < options.length
      ? `${COMBOBOX_IDS.optionPrefix}-${options[state.activeIndex].id}`
      : undefined;

  return {
    role: "combobox",
    "aria-autocomplete": "list",
    "aria-expanded": state.isOpen,
    "aria-controls": COMBOBOX_IDS.listboxId,
    "aria-activedescendant": active,
  };
}
''',
    "src/filterOptions.mjs": '''export function filterOptions(options, query = "") {
  const q = String(query).trim().toLowerCase();
  if (!q) return options;
  return options.filter((opt) => opt.label.toLowerCase().includes(q));
}
''',
    "src/keyboardNav.mjs": '''export function findNextEnabledIndex(options, startIndex, direction) {
  const len = options.length;
  if (len === 0) return -1;

  // BUG: Only scans forward to `len - 1` when direction > 0 without wrapping modulo `len`!
  if (direction > 0) {
    const start = startIndex < 0 ? 0 : startIndex + 1;
    for (let i = start; i < len; i++) {
      if (!options[i].disabled) return i;
    }
    return -1;
  }

  for (let step = 1; step <= len; step++) {
    const idx = ((startIndex < 0 ? 0 : startIndex) - step + len) % len;
    if (!options[idx].disabled) return idx;
  }
  return -1;
}

export function reduceComboboxKey(state, key, options) {
  if (key === "Escape") {
    return { ...state, isOpen: false, activeIndex: -1 };
  }
  if (key === "ArrowDown") {
    const nextIdx = findNextEnabledIndex(options, state.isOpen ? state.activeIndex : -1, 1);
    return { ...state, isOpen: true, activeIndex: nextIdx };
  }
  if (key === "ArrowUp") {
    const prevIdx = findNextEnabledIndex(options, state.isOpen ? state.activeIndex : 0, -1);
    return { ...state, isOpen: true, activeIndex: prevIdx };
  }
  return state;
}
''',
    "run_tests.mjs": '''import assert from "node:assert/strict";
import { getComboboxAriaProps } from "./src/ariaProps.mjs";
import { filterOptions } from "./src/filterOptions.mjs";
import { reduceComboboxKey } from "./src/keyboardNav.mjs";

const quiet = process.argv.includes("-q") || process.argv.includes("--quiet");
const OPTIONS = [
  { id: "us", label: "United States", disabled: false },
  { id: "ca", label: "Canada", disabled: false },
  { id: "uk", label: "United Kingdom", disabled: true },
];

function logTrace(name) {
  if (quiet) return;
  for (let i = 1; i <= 8; i++) {
    console.log(`[UI-TRACE] ${name} step=${i} role=combobox wcag=2.2AA`);
  }
}

const tests = [
  [
    "test_01_filter_options_case_insensitive",
    () => {
      logTrace("test_01");
      assert.equal(filterOptions(OPTIONS, "can").length, 1);
    },
  ],
  [
    "test_02_arrow_down_opens_on_first_enabled",
    () => {
      logTrace("test_02");
      const next = reduceComboboxKey({ isOpen: false, activeIndex: -1 }, "ArrowDown", OPTIONS);
      assert.equal(next.isOpen, true);
      assert.equal(next.activeIndex, 0);
    },
  ],
  [
    "test_03_arrow_up_skips_disabled_trailing_option",
    () => {
      logTrace("test_03");
      const next = reduceComboboxKey({ isOpen: true, activeIndex: 0 }, "ArrowUp", OPTIONS);
      assert.equal(next.activeIndex, 1);
    },
  ],
  [
    "test_04_wcag_combobox_aria_attributes",
    () => {
      logTrace("test_04");
      const props = getComboboxAriaProps({ isOpen: true, activeIndex: 1 }, OPTIONS);
      assert.equal(props.role, "combobox");
      assert.equal(props["aria-expanded"], true);
      assert.equal(props["aria-controls"], "region-combobox-listbox");
      assert.equal(props["aria-activedescendant"], "region-opt-ca");
    },
  ],
  [
    "test_05_escape_closes_menu_and_clears_active",
    () => {
      logTrace("test_05");
      const next = reduceComboboxKey({ isOpen: true, activeIndex: 1 }, "Escape", OPTIONS);
      assert.equal(next.isOpen, false);
      assert.equal(next.activeIndex, -1);
    },
  ],
  [
    "test_06_arrow_down_wraps_past_trailing_disabled_option",
    () => {
      logTrace("test_06");
      const next = reduceComboboxKey({ isOpen: true, activeIndex: 1 }, "ArrowDown", OPTIONS);
      assert.equal(next.activeIndex, 0, `Expected wrap to index 0, got ${next.activeIndex}`);
    },
  ],
];

let passed = 0;
let failed = 0;
for (const [name, fn] of tests) {
  try {
    fn();
    passed++;
    if (!quiet) console.log(`PASS ${name}`);
  } catch (err) {
    failed++;
    console.error(`FAIL ${name}: ${err.message}`);
  }
}
console.log(`SUMMARY passed=${passed} failed=${failed}`);
process.exit(failed === 0 ? 0 : 1);
''',
}

# ============================================================================
# Scenario 4: py-log-triage (Python SQLite Log Ingestion, Keyset Pagination & SQLi Guard)
# ============================================================================
PY_LOG_FILES: Dict[str, str] = {
    "app/__init__.py": "",
    "app/schema.py": '''"""SQLite schema initialization for audit logs."""
import sqlite3


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS logs (
            event_id INTEGER PRIMARY KEY,
            ts_ms INTEGER NOT NULL,
            service TEXT NOT NULL,
            level TEXT NOT NULL,
            message TEXT NOT NULL
        )
        """
    )
    conn.commit()
''',
    "app/parser.py": '''"""Log sanitization helpers."""
import re

BEARER_RE = re.compile(r"(Bearer\\s+)[A-Za-z0-9._-]+", re.IGNORECASE)


def redact_secrets(message: str) -> str:
    return BEARER_RE.sub(r"\\1[REDACTED]", message)
''',
    "app/query_builder.py": '''"""Parameterized SQL filter builder (SQLi-safe)."""
from typing import List, Optional, Tuple


def build_filter_clause(service: Optional[str] = None, level: Optional[str] = None) -> Tuple[str, List[object]]:
    clauses: List[str] = []
    params: List[object] = []
    if service is not None:
        clauses.append("service = ?")
        params.append(service)
    if level is not None:
        clauses.append("level = ?")
        params.append(level)
    return (" AND ".join(clauses) if clauses else "1=1"), params
''',
    "app/paginator.py": '''"""Keyset-paginated log query engine."""
import sqlite3
from typing import Dict, List, Optional, Tuple
from app.query_builder import build_filter_clause


def fetch_page(
    conn: sqlite3.Connection,
    limit: int = 2,
    cursor: Optional[Tuple[int, int]] = None,
    service: Optional[str] = None,
) -> Dict[str, object]:
    where_filter, params = build_filter_clause(service=service)
    cursor_clause = ""
    if cursor is not None:
        last_ts, _last_id = cursor
        # BUG: Strict `ts_ms > ?` drops remaining rows sharing the same `ts_ms`!
        cursor_clause = " AND ts_ms > ?"
        params.append(last_ts)

    sql = (
        f"SELECT event_id, ts_ms, service, level, message FROM logs "
        f"WHERE ({where_filter}){cursor_clause} ORDER BY ts_ms ASC, event_id ASC LIMIT ?"
    )
    params.append(limit)
    rows = conn.execute(sql, params).fetchall()
    next_cursor = (rows[-1][1], rows[-1][0]) if len(rows) == limit else None
    return {"rows": rows, "next_cursor": next_cursor}
''',
    "run_tests.py": '''"""Log triage test runner. Pass `-q` or `--quiet` for concise output."""
import argparse
import sqlite3
import sys
import unittest

from app.paginator import fetch_page
from app.parser import redact_secrets
from app.query_builder import build_filter_clause
from app.schema import init_db

VERBOSE_MODE = True


def _trace(name: str) -> None:
    if not VERBOSE_MODE:
        return
    for step in range(1, 8):
        print(f"[LOG-TRACE] {name} step={step} sql_params=bound")


class LogTriageTestSuite(unittest.TestCase):
    def _seed_db(self) -> sqlite3.Connection:
        conn = sqlite3.connect(":memory:")
        init_db(conn)
        rows = [
            (1, 1000, "api", "INFO", "boot"),
            (2, 1000, "api", "WARN", "slow"),
            (3, 1000, "api", "ERROR", "timeout"),
            (4, 2000, "worker", "INFO", "done"),
        ]
        conn.executemany("INSERT INTO logs VALUES (?, ?, ?, ?, ?)", rows)
        conn.commit()
        return conn

    def test_01_schema_seeded(self):
        _trace("test_01")
        conn = self._seed_db()
        count = conn.execute("SELECT COUNT(*) FROM logs").fetchone()[0]
        self.assertEqual(count, 4)

    def test_02_filter_by_service(self):
        _trace("test_02")
        conn = self._seed_db()
        page = fetch_page(conn, limit=10, service="worker")
        self.assertEqual(len(page["rows"]), 1)

    def test_03_single_page_returns_ordered(self):
        _trace("test_03")
        conn = self._seed_db()
        page = fetch_page(conn, limit=2)
        self.assertEqual([r[0] for r in page["rows"]], [1, 2])

    def test_04_parameterized_service_filter_blocks_sqli(self):
        _trace("test_04")
        clause, params = build_filter_clause(service="api' OR '1'='1")
        self.assertIn("?", clause)
        self.assertEqual(params, ["api' OR '1'='1"])
        conn = self._seed_db()
        page = fetch_page(conn, limit=10, service="api' OR '1'='1")
        self.assertEqual(len(page["rows"]), 0)

    def test_05_redacts_bearer_tokens(self):
        _trace("test_05")
        self.assertEqual(redact_secrets("Auth: Bearer secret.tok_123"), "Auth: Bearer [REDACTED]")

    def test_06_keyset_pagination_preserves_same_millisecond_ties(self):
        _trace("test_06")
        conn = self._seed_db()
        p1 = fetch_page(conn, limit=2)
        p2 = fetch_page(conn, limit=2, cursor=p1["next_cursor"])
        all_ids = [r[0] for r in p1["rows"]] + [r[0] for r in p2["rows"]]
        self.assertEqual(all_ids, [1, 2, 3, 4])


def main() -> int:
    global VERBOSE_MODE
    parser = argparse.ArgumentParser()
    parser.add_argument("-q", "--quiet", action="store_true")
    args, _ = parser.parse_known_args()
    if args.quiet:
        VERBOSE_MODE = False
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(LogTriageTestSuite)
    res = unittest.TextTestRunner(stream=sys.stdout, verbosity=1 if args.quiet else 2).run(suite)
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
''',
}

SCENARIOS: Dict[str, Dict[str, str]] = {
    "py-ledger": PY_LEDGER_FILES,
    "js-webhook-security": JS_WEBHOOK_FILES,
    "js-ui-state": JS_UI_FILES,
    "py-log-triage": PY_LOG_FILES,
}


def write_scenario(target_dir: Path, files: Dict[str, str]) -> None:
    for rel_path, content in files.items():
        dest = target_dir / rel_path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate multi-language A/B benchmark repositories")
    parser.add_argument(
        "--scenario",
        default="all",
        choices=["all", *SCENARIOS.keys()],
        help="Which scenario(s) to generate",
    )
    parser.add_argument("--output-dir", default="./ab_bench", help="Target directory for generated repos")
    args = parser.parse_args()

    base = Path(args.output_dir).resolve()
    if base.exists():
        shutil.rmtree(base)
    base.mkdir(parents=True, exist_ok=True)

    selected = list(SCENARIOS.keys()) if args.scenario == "all" else [args.scenario]
    for name in selected:
        write_scenario(base / name / "repo_baseline", SCENARIOS[name])
        write_scenario(base / name / "repo_protocol", SCENARIOS[name])

    print(f"Generated {len(selected)} scenario(s) at: {base} ({', '.join(selected)})")


if __name__ == "__main__":
    main()

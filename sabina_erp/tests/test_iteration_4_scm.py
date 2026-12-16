"""Iteration 4 verification tests: SCM PO approval SoD, Ulos price range, over-receipt guard, reorder alerts."""

from __future__ import annotations

import types
import unittest

from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.controllers.scm import (
    evaluate_reorder_alerts,
    validate_purchase_order,
    validate_purchase_receipt,
)


def make_doc(**kwargs):
    return types.SimpleNamespace(**kwargs)


class TestIteration4ScmAndInventory(unittest.TestCase):
    def test_po_above_5m_requires_owner_approval(self):
        po = make_doc(
            grand_total=6_500_000,
            custom_owner_approved=0,
            items=[make_doc(item_code="RM-ULOS-RAGIHIDUP", qty=26, rate=250_000)],
        )
        with self.assertRaises(SabinaValidationError):
            validate_purchase_order(po, user_roles=["Sabina Admin"])

        # Allowed when Owner approves
        po.custom_owner_approved = 1
        validate_purchase_order(po, user_roles=["Sabina Admin"])

    def test_ulos_price_range_validation(self):
        po_low = make_doc(
            grand_total=10_000,
            custom_owner_approved=0,
            items=[make_doc(item_code="RM-ULOS-SADUM", qty=1, rate=10_000)],
        )
        with self.assertRaises(SabinaValidationError):
            validate_purchase_order(po_low, user_roles=["Sabina Admin"])

        po_high = make_doc(
            grand_total=4_000_000,
            custom_owner_approved=0,
            items=[make_doc(item_code="RM-ULOS-TARUTUNG", qty=1, rate=4_000_000)],
        )
        with self.assertRaises(SabinaValidationError):
            validate_purchase_order(po_high, user_roles=["Sabina Admin"])

        # Owner can override rare antique Ulos above 3.5M
        validate_purchase_order(po_high, user_roles=["Sabina Owner"])

    def test_over_receipt_guard_105_percent(self):
        pr = make_doc(items=[make_doc(item_code="RM-KANVAS", qty=110, purchase_order_item="POI-001")])
        with self.assertRaises(SabinaValidationError):
            validate_purchase_receipt(pr, po_qty_map={"POI-001": 100})

        pr_ok = make_doc(items=[make_doc(item_code="RM-KANVAS", qty=105, purchase_order_item="POI-001")])
        validate_purchase_receipt(pr_ok, po_qty_map={"POI-001": 100})

        # Cumulative partial receipts (70 prior + 40 new = 110 > 105) must be blocked
        pr_partial_over = make_doc(items=[make_doc(item_code="RM-KANVAS", qty=40, purchase_order_item="POI-001")])
        with self.assertRaises(SabinaValidationError):
            validate_purchase_receipt(
                pr_partial_over,
                po_qty_map={"POI-001": 100},
                previously_received_map={"POI-001": 70},
            )

    def test_po_workflow_draft_allowed_but_admin_self_approval_and_submit_blocked(self):
        po_draft = make_doc(
            grand_total=6_500_000,
            custom_owner_approved=0,
            docstatus=0,
            workflow_state="Pending Owner Approval",
            items=[make_doc(item_code="RM-ULOS-RAGIHIDUP", qty=26, rate=250_000)],
        )
        # Admin can save into Pending Owner Approval queue
        validate_purchase_order(po_draft, user_roles=["Sabina Admin"])

        # Admin blocked on before_submit without Owner approval
        with self.assertRaises(SabinaValidationError):
            validate_purchase_order(po_draft, method="before_submit", user_roles=["Sabina Admin"])

        # Admin blocked from self-checking custom_owner_approved (0 -> 1)
        po_self = make_doc(
            grand_total=6_500_000,
            custom_owner_approved=1,
            items=[make_doc(item_code="RM-ULOS-RAGIHIDUP", qty=26, rate=250_000)],
        )
        with self.assertRaises(SabinaValidationError):
            validate_purchase_order(po_self, user_roles=["Sabina Admin"], previous_owner_approved=0)

    def test_dynamic_reorder_alert_with_3_to_5_day_lead_time(self):
        snapshots = [
            {
                "item_code": "RM-ULOS-SADUM",
                "item_name": "Kain Ulos Sadum Lama",
                "warehouse": "Gudang Bahan Baku Ulos - SC",
                "actual_qty": 0,
                "reorder_level": 8,
                "reorder_qty": 15,
                "lead_time_days": 4,
                "avg_daily_consumption": 2,
            },
            {
                "item_code": "RM-ULOS-RAGIHIDUP",
                "item_name": "Kain Ulos Ragihidup",
                "warehouse": "Gudang Bahan Baku Ulos - SC",
                "actual_qty": 6,
                "reorder_level": 5,
                "reorder_qty": 10,
                "lead_time_days": 5,
                "avg_daily_consumption": 2,  # 6 / 2 = 3 days cover <= 5 days lead time -> REORDER_NOW
            },
            {
                "item_code": "RM-KANVAS",
                "item_name": "Kain Kanvas Marsoto",
                "warehouse": "Gudang Bahan Pendukung - SC",
                "actual_qty": 80,
                "reorder_level": 20,
                "reorder_qty": 40,
                "lead_time_days": 3,
                "avg_daily_consumption": 2,  # 40 days cover -> HEALTHY
            },
        ]
        alerts = evaluate_reorder_alerts(snapshots)
        self.assertEqual(len(alerts), 2)
        by_code = {a["item_code"]: a for a in alerts}
        self.assertEqual(by_code["RM-ULOS-SADUM"]["severity"], "CRITICAL_STOCKOUT")
        self.assertEqual(by_code["RM-ULOS-RAGIHIDUP"]["severity"], "REORDER_NOW")
        self.assertGreaterEqual(by_code["RM-ULOS-RAGIHIDUP"]["recommended_order_qty"], 10)


if __name__ == "__main__":
    unittest.main()

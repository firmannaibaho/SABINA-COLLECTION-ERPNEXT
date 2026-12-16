"""Iteration 5 verification tests: Piecework Payout DocType, QC SoD, and Tailor Capacity Load."""

from __future__ import annotations

import json
import pathlib
import types
import unittest

from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.controllers.hrm import calculate_weekly_tailor_load
from sabina_erp.sabina_erp.doctype.sabina_piecework_payout.sabina_piecework_payout import (
    build_unpaid_payout_rows,
    compute_piecework_totals,
    resolve_payout_voucher_and_account_type,
    validate_no_duplicate_paid_work_orders,
    validate_qc_before_payout,
)

DOCTYPE_DIR = pathlib.Path(__file__).resolve().parents[1] / "sabina_erp" / "doctype"


def make_doc(**kwargs):
    return types.SimpleNamespace(**kwargs)


class TestIteration5HrmAndPiecework(unittest.TestCase):
    def test_piecework_doctype_schemas_valid(self):
        parent = json.loads((DOCTYPE_DIR / "sabina_piecework_payout" / "sabina_piecework_payout.json").read_text(encoding="utf-8"))
        child = json.loads((DOCTYPE_DIR / "sabina_piecework_payout_item" / "sabina_piecework_payout_item.json").read_text(encoding="utf-8"))
        self.assertEqual(parent["is_submittable"], 1)
        self.assertEqual(parent["track_changes"], 1)
        self.assertEqual(child["istable"], 1)

    def test_piecework_wage_calculation_and_qc_sod(self):
        payout = make_doc(
            rincian_pengerjaan=[
                make_doc(work_order_ref="MFG-WO-001", item_tas="CAT-001", qty_selesai=10, tarif_upah_per_unit=25000, total_upah=0),
                make_doc(work_order_ref="MFG-WO-002", item_tas="CAT-005", qty_selesai=4, tarif_upah_per_unit=65000, total_upah=0),
            ],
            qc_verified_by="",
        )
        qty, total = compute_piecework_totals(payout)
        self.assertEqual(qty, 14)
        self.assertEqual(total, 510000.0)

        # Blocked without QC verification
        with self.assertRaises(SabinaValidationError):
            validate_qc_before_payout(payout)

        # Allowed once QC verified
        payout.qc_verified_by = "lead.tailor@sabinacollection.id"
        validate_qc_before_payout(payout)

    def test_weekly_tailor_load_detects_high_season_overload(self):
        result = calculate_weekly_tailor_load(
            [
                {"tailor": "Budi Santoso", "qty": 80, "produced_qty": 20},  # 60 remaining > 45 cap
                {"tailor": "Marni Hutabarat", "qty": 40, "produced_qty": 10},  # 30 remaining <= 45 cap
            ],
            tailor_weekly_capacity=45,
        )
        self.assertEqual(result["overloaded_count"], 1)
        self.assertEqual(result["total_backlog_units"], 90)

    def test_autofill_unpaid_completed_work_orders_and_anti_double_pay(self):
        work_orders = [
            {"name": "MFG-WO-001", "production_item": "CAT-001", "produced_qty": 10, "custom_piecework_rate": 25000},
            {"name": "MFG-WO-002", "production_item": "CAT-002", "produced_qty": 5, "custom_piecework_rate": 32000},
            {"name": "MFG-WO-003", "production_item": "CUSTOM-TAS-B2B", "produced_qty": 4, "custom_piecework_rate": 0},
            {"name": "MFG-WO-004", "production_item": "CAT-003", "produced_qty": 0, "custom_piecework_rate": 36000},
        ]
        # MFG-WO-001 already paid in another submitted payout; MFG-WO-004 has 0 produced
        rows = build_unpaid_payout_rows(work_orders, already_paid_wos={"MFG-WO-001"})
        self.assertEqual([r["work_order_ref"] for r in rows], ["MFG-WO-002", "MFG-WO-003"])
        self.assertEqual(rows[0]["total_upah"], 160000.0)
        # Fallback to default piecework rate Rp 30.000 when custom_piecework_rate is 0
        self.assertEqual(rows[1]["tarif_upah_per_unit"], 30000.0)
        self.assertEqual(rows[1]["total_upah"], 120000.0)

        # Anti-double-pay guard blocks paying an already-paid WO
        dup_payout = make_doc(
            rincian_pengerjaan=[make_doc(work_order_ref="MFG-WO-001")]
        )
        with self.assertRaises(SabinaValidationError):
            validate_no_duplicate_paid_work_orders(dup_payout, already_paid_wos={"MFG-WO-001"})

        # Clean payout with unpaid WOs passes validation
        clean_payout = make_doc(
            rincian_pengerjaan=[make_doc(work_order_ref="MFG-WO-002"), make_doc(work_order_ref="MFG-WO-003")]
        )
        validate_no_duplicate_paid_work_orders(clean_payout, already_paid_wos={"MFG-WO-001"})

    def test_payout_payment_method_maps_to_cash_or_bank_journal(self):
        self.assertEqual(resolve_payout_voucher_and_account_type("Kas Tunai Sabina"), ("Cash Entry", "Cash"))
        self.assertEqual(resolve_payout_voucher_and_account_type("Transfer Bank"), ("Bank Entry", "Bank"))


if __name__ == "__main__":
    unittest.main()

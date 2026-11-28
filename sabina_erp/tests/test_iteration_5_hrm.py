"""Iteration 5 verification tests: Piecework Payout DocType, QC SoD, and Tailor Capacity Load."""

from __future__ import annotations

import json
import pathlib
import types
import unittest

from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.controllers.hrm import calculate_weekly_tailor_load
from sabina_erp.sabina_erp.doctype.sabina_piecework_payout.sabina_piecework_payout import (
    compute_piecework_totals,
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


if __name__ == "__main__":
    unittest.main()

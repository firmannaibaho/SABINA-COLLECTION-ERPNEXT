"""Iteration 6 verification tests: Sample Approval ACC, Work Order Production Gate, Waste, and HPP."""

from __future__ import annotations

import json
import pathlib
import types
import unittest

from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.controllers.manufacturing import (
    calculate_hpp,
    validate_stock_entry,
    validate_work_order,
)
from sabina_erp.sabina_erp.doctype.sabina_production_waste_entry.sabina_production_waste_entry import (
    validate_waste_entry,
)
from sabina_erp.sabina_erp.doctype.sabina_sample_approval.sabina_sample_approval import (
    validate_sample_approval_doc,
)

DOCTYPE_DIR = pathlib.Path(__file__).resolve().parents[1] / "sabina_erp" / "doctype"


def make_doc(**kwargs):
    return types.SimpleNamespace(**kwargs)


class TestIteration6ManufacturingAndHpp(unittest.TestCase):
    def test_sample_approval_and_waste_doctype_schemas(self):
        sample = json.loads((DOCTYPE_DIR / "sabina_sample_approval" / "sabina_sample_approval.json").read_text(encoding="utf-8"))
        waste = json.loads((DOCTYPE_DIR / "sabina_production_waste_entry" / "sabina_production_waste_entry.json").read_text(encoding="utf-8"))
        self.assertEqual(sample["is_submittable"], 1)
        self.assertEqual(sample["track_changes"], 1)
        self.assertEqual(waste["track_changes"], 1)

    def test_sample_approval_acc_requires_owner(self):
        doc = make_doc(sales_order_ref="SAL-ORD-2026-00001", status_persetujuan="Sample Approved", ekspedisi_sampel="Lion Parcel")
        with self.assertRaises(SabinaValidationError):
            validate_sample_approval_doc(doc, user_roles=["Sabina Admin"])
        validate_sample_approval_doc(doc, user_roles=["Sabina Owner"])

    def test_work_order_production_gate_blocks_until_sample_acc_and_dp_verified(self):
        # 1-unit sample WO allowed before ACC
        sample_wo = make_doc(qty=1, custom_is_sample_wo=1, sales_order="SAL-ORD-2026-00001")
        validate_work_order(sample_wo)

        # Sample WO with qty != 1 blocked
        bad_sample_wo = make_doc(qty=5, custom_is_sample_wo=1, sales_order="SAL-ORD-2026-00001")
        with self.assertRaises(SabinaValidationError):
            validate_work_order(bad_sample_wo)

        # Mass production WO blocked when Sample not Approved
        mass_wo = make_doc(qty=100, custom_is_sample_wo=0, sales_order="SAL-ORD-2026-00001", custom_sample_approval_ref=None)
        with self.assertRaises(SabinaValidationError):
            validate_work_order(
                mass_wo,
                sales_order_info={
                    "custom_is_custom_order": 1,
                    "custom_status_sampel": "Sample Sent",
                    "custom_dp_status": "DP Verified",
                },
            )

        # Mass production WO blocked when DP not verified
        with self.assertRaises(SabinaValidationError):
            validate_work_order(
                mass_wo,
                sales_order_info={
                    "custom_is_custom_order": 1,
                    "custom_status_sampel": "Sample Approved",
                    "custom_dp_status": "Unpaid",
                },
            )

        # Mass production WO allowed once Sample Approved + DP Verified
        validate_work_order(
            mass_wo,
            sales_order_info={
                "custom_is_custom_order": 1,
                "custom_status_sampel": "Sample Approved",
                "custom_dp_status": "DP Verified",
                "custom_sample_approval": "SMP-2026-00001",
            },
        )
        self.assertEqual(mass_wo.custom_sample_approval_ref, "SMP-2026-00001")

    def test_production_waste_and_stock_entry_validation(self):
        with self.assertRaises(SabinaValidationError):
            validate_waste_entry(make_doc(kuantitas_limbah=0))
        validate_waste_entry(make_doc(kuantitas_limbah=1.5))

        with self.assertRaises(SabinaValidationError):
            validate_stock_entry(make_doc(custom_sisa_limbah_qty=-1, custom_upah_borongan_total=0))
        validate_stock_entry(make_doc(custom_sisa_limbah_qty=2.5, custom_upah_borongan_total=500000))

    def test_automatic_hpp_and_gross_margin_calculation(self):
        hpp = calculate_hpp(
            direct_material_cost=6_000_000,
            direct_piecework_labor=2_400_000,
            produced_qty=100,
            overhead_cost=600_000,
            selling_revenue=15_000_000,
        )
        self.assertEqual(hpp["total_hpp"], 9_000_000.0)
        self.assertEqual(hpp["hpp_per_unit"], 90_000.0)
        self.assertEqual(hpp["gross_profit"], 6_000_000.0)
        self.assertEqual(hpp["gross_margin_pct"], 40.0)


if __name__ == "__main__":
    unittest.main()

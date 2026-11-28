"""Iteration 2 verification tests: Fixtures, 12 Catalog Products, Raw Materials, and RBAC SoD."""

from __future__ import annotations

import json
import pathlib
import unittest

from sabina_erp.setup.master_data import (
    CATALOG_PRODUCTS,
    CUSTOMER_GROUPS,
    PRICE_LISTS,
    RAW_MATERIALS,
    SUPPLIERS,
    WORKFORCE,
)
from sabina_erp.setup.permissions import PERMISSION_MATRIX

FIXTURES_DIR = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


class TestIteration2MasterDataAndPermissions(unittest.TestCase):
    def test_role_fixture_contains_required_roles(self):
        roles = json.loads((FIXTURES_DIR / "role.json").read_text(encoding="utf-8"))
        role_names = {r["role_name"] for r in roles}
        self.assertTrue({"Sabina Owner", "Sabina Admin", "Sabina Lead Tailor", "Sabina Auditor"}.issubset(role_names))

    def test_custom_field_fixture_valid_and_covers_core_doctypes(self):
        fields = json.loads((FIXTURES_DIR / "custom_field.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(fields), 25)
        dts = {f["dt"] for f in fields}
        for dt in ("Item", "Customer", "Supplier", "Sales Order", "Delivery Note", "Purchase Order", "Work Order", "Stock Entry", "Employee"):
            self.assertIn(dt, dts, f"Missing custom fields for {dt}")
        for f in fields:
            self.assertEqual(f["module"], "Sabina ERP")

    def test_twelve_standard_catalog_products_and_pricing_tiers(self):
        self.assertEqual(len(CATALOG_PRODUCTS), 12)
        for p in CATALOG_PRODUCTS:
            self.assertGreaterEqual(p["retail"], 135000)
            self.assertLessEqual(p["retail"], 375000)
            self.assertLess(p["reseller"], p["retail"])
            self.assertLess(p["dropship"], p["retail"])
            self.assertGreater(p["piecework"], 0)

    def test_ulos_variants_and_lead_time_3_to_5_days(self):
        ulos_items = [rm for rm in RAW_MATERIALS if rm["group"] == "Bahan Baku Kain Ulos"]
        self.assertEqual(len(ulos_items), 6)
        for rm in RAW_MATERIALS:
            self.assertGreaterEqual(rm["lead_time"], 3)
            self.assertLessEqual(rm["lead_time"], 5)
            self.assertGreater(rm["reorder_level"], 0)

    def test_workforce_has_3_permanent_and_freelance_tailors(self):
        permanent = [w for w in WORKFORCE if w["category"] == "Permanent"]
        freelance = [w for w in WORKFORCE if w["category"] == "Freelance Tailor"]
        self.assertEqual(len(permanent), 3)
        self.assertGreaterEqual(len(freelance), 2)

    def test_segregation_of_duties_in_permission_matrix(self):
        # Admin cannot edit Item Price or BOM or cancel Sales Invoice / Payment Entry
        self.assertEqual(PERMISSION_MATRIX["Item Price"]["Sabina Admin"]["write"], 0)
        self.assertEqual(PERMISSION_MATRIX["BOM"]["Sabina Admin"]["write"], 0)
        self.assertEqual(PERMISSION_MATRIX["Sales Invoice"]["Sabina Admin"]["cancel"], 0)
        self.assertEqual(PERMISSION_MATRIX["Payment Entry"]["Sabina Admin"]["cancel"], 0)
        # Lead Tailor has NO access to Sales Invoice, Payment Entry, or Journal Entry
        self.assertNotIn("Sabina Lead Tailor", PERMISSION_MATRIX["Sales Invoice"])
        self.assertNotIn("Sabina Lead Tailor", PERMISSION_MATRIX["Payment Entry"])
        self.assertNotIn("Sabina Lead Tailor", PERMISSION_MATRIX["Journal Entry"])
        # Auditor is strictly read-only everywhere
        for dt, roles in PERMISSION_MATRIX.items():
            if "Sabina Auditor" in roles:
                auditor = roles["Sabina Auditor"]
                self.assertEqual(auditor.get("read"), 1, f"Auditor must read {dt}")
                self.assertEqual(auditor.get("write", 0), 0, f"Auditor must not write {dt}")
                self.assertEqual(auditor.get("create", 0), 0, f"Auditor must not create {dt}")


if __name__ == "__main__":
    unittest.main()

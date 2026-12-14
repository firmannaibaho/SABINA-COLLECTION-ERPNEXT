"""Iteration 2 verification tests: Fixtures, 12 Catalog Products, Raw Materials, and RBAC SoD."""

from __future__ import annotations

import json
import pathlib
import unittest

from sabina_erp.setup.master_data import (
    CATALOG_PRODUCTS,
    COMPANY_PROFILE,
    CUSTOMER_GROUPS,
    PRICE_LISTS,
    RAW_MATERIALS,
    SUPPLIERS,
    WORKFORCE,
    build_letterhead_footer_html,
    build_letterhead_html,
)
from sabina_erp.setup.permissions import PERMISSION_MATRIX

FIXTURES_DIR = pathlib.Path(__file__).resolve().parents[1] / "fixtures"
PUBLIC_DIR = pathlib.Path(__file__).resolve().parents[1] / "public"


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
        rm_codes = {rm["item_code"] for rm in RAW_MATERIALS}
        expected_names = {
            "Totebag Simanis",
            "Amena Bag",
            "Tas Gemoy Ragihidup",
            "Layla Bag",
            "Maha Bag Etnik",
            "Tas Ulos Sadum",
            "Tas Serut Ulos",
            "Clutch Ayu",
            "Sling Bag Ulos Mini",
            "Tas Lily",
            "Tas Ijo",
            "Totebag Bulan",
        }
        self.assertEqual({p["item_name"] for p in CATALOG_PRODUCTS}, expected_names)
        for p in CATALOG_PRODUCTS:
            self.assertGreaterEqual(p["retail"], 135000)
            self.assertLessEqual(p["retail"], 375000)
            self.assertLess(p["reseller"], p["retail"])
            self.assertLess(p["dropship"], p["retail"])
            self.assertGreater(p["piecework"], 0)
            # Verify BOM items reference valid raw materials
            self.assertGreaterEqual(len(p["bom_items"]), 3)
            for rm_code, qty in p["bom_items"]:
                self.assertIn(rm_code, rm_codes, f"Invalid BOM raw material {rm_code} on {p['item_code']}")
                self.assertGreater(qty, 0)
            # Verify real studio product photo exists in public/images/products/
            rel_img = p["image"].replace("/assets/sabina_erp/", "")
            img_path = PUBLIC_DIR / rel_img
            self.assertTrue(img_path.exists(), f"Missing product photo {img_path}")
            self.assertGreater(img_path.stat().st_size, 10_000)

    def test_official_company_profile_and_print_letterhead(self):
        self.assertEqual(COMPANY_PROFILE["established_year"], 2017)
        self.assertIn("Jl. Pelajar No. 52", COMPANY_PROFILE["full_address"])
        self.assertEqual(COMPANY_PROFILE["whatsapp"], "0812-7392-635")
        self.assertEqual(COMPANY_PROFILE["instagram"], "@sabina.collection")
        header_html = build_letterhead_html()
        footer_html = build_letterhead_footer_html()
        for expected in ("SABINA COLLECTION", "2017", "Jl. Pelajar No. 52", "0812-7392-635", "@sabina.collection", "sabinacollection & homemade product", "sabina_mark.svg"):
            self.assertIn(expected, header_html)
        self.assertTrue((PUBLIC_DIR / "images" / "sabina_mark.svg").exists())
        self.assertIn("Jl. Pelajar No. 52", footer_html)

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
        # Admin can read catalog Item & Item Price, but cannot modify master pricing/BOM or cancel financials
        self.assertEqual(PERMISSION_MATRIX["Item"]["Sabina Admin"]["read"], 1)
        self.assertEqual(PERMISSION_MATRIX["Item"]["Sabina Admin"]["write"], 0)
        self.assertEqual(PERMISSION_MATRIX["Item"]["Sabina Owner"]["write"], 1)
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

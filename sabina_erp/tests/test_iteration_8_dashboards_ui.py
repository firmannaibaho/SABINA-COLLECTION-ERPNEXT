"""Iteration 8 verification tests: Live Dashboards API, Workspace, Page JSON, and WCAG 2.1 AA Contrast."""

from __future__ import annotations

import json
import pathlib
import unittest

from sabina_erp.api.dashboards import (
    get_accounting_dashboard,
    get_crm_dashboard,
    get_hrm_dashboard,
    get_sales_dashboard,
    get_scm_dashboard,
)
from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.setup.demo_data import DEMO_CUSTOMERS, DEMO_USERS

MODULE_DIR = pathlib.Path(__file__).resolve().parents[1] / "sabina_erp"


def _relative_luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = _relative_luminance(fg), _relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


class TestIteration8DashboardsAndWcag(unittest.TestCase):
    def test_wcag_2_1_level_aa_contrast_ratios(self):
        # Normal text requires >= 4.5:1
        self.assertGreaterEqual(_contrast_ratio("#0D5550", "#FFFFFF"), 4.5)  # Deep Teal on White
        self.assertGreaterEqual(_contrast_ratio("#FAF7F0", "#0D5550"), 4.5)  # Warm Cream on Deep Teal
        self.assertGreaterEqual(_contrast_ratio("#292B2A", "#FAF7F0"), 4.5)  # Charcoal on Warm Cream
        self.assertGreaterEqual(_contrast_ratio("#292B2A", "#FFFFFF"), 4.5)  # Charcoal on White
        # Large UI accent Terracotta on Warm Cream >= 3.0:1
        self.assertGreaterEqual(_contrast_ratio("#B9684D", "#FAF7F0"), 3.0)

    def test_workspace_and_dashboard_page_json_valid(self):
        ws = json.loads((MODULE_DIR / "workspace" / "sabina_erp" / "sabina_erp.json").read_text(encoding="utf-8"))
        pg = json.loads((MODULE_DIR / "page" / "sabina_dashboard" / "sabina_dashboard.json").read_text(encoding="utf-8"))
        self.assertEqual(ws["title"], "SABINA ERP")
        self.assertTrue(ws.get("content"))
        self.assertIsInstance(json.loads(ws["content"]), list)
        self.assertGreaterEqual(len(ws["shortcuts"]), 8)
        self.assertEqual(pg["page_name"], "sabina-dashboard")

    def test_accounting_dashboard_restricted_to_owner_and_auditor(self):
        with self.assertRaises(SabinaValidationError):
            get_accounting_dashboard(user_roles=["Sabina Admin"])
        with self.assertRaises(SabinaValidationError):
            get_accounting_dashboard(user_roles=["Sabina Lead Tailor"])
        # Owner and Auditor permitted
        owner_res = get_accounting_dashboard(user_roles=["Sabina Owner"])
        auditor_res = get_accounting_dashboard(user_roles=["Sabina Auditor"])
        self.assertIn("net_profit", owner_res)
        self.assertIn("net_cash_flow", auditor_res)

    def test_figma_bab_iv_dashboard_parity_contracts(self):
        crm = get_crm_dashboard()
        scm = get_scm_dashboard()
        hrm = get_hrm_dashboard()
        sales = get_sales_dashboard()
        self.assertIn("b2b_radar", crm)
        self.assertIn("customers_directory", crm)
        self.assertIn("reorder_alerts", scm)
        self.assertIn("recent_pos", scm)
        self.assertIn("latest_payout", hrm)
        self.assertIn("capacity_utilization_pct", hrm)
        self.assertIn("kanban_orders", sales)
        self.assertIn("channel_sales", sales)
        self.assertIn("recent_deliveries", sales)

        js_src = (MODULE_DIR / "page" / "sabina_dashboard" / "sabina_dashboard.js").read_text(encoding="utf-8")
        for marker in ("Ulos Heritage", "Lead Time", "Piecework Payout", "Sample Approval", "ArrowRight", "sabina-kanban"):
            self.assertIn(marker, js_src, f"Missing Bab IV UI element '{marker}' in sabina_dashboard.js")

        self.assertGreaterEqual(len(DEMO_CUSTOMERS), 6)
        self.assertEqual(len(DEMO_USERS), 2)
        self.assertEqual({u["role"] for u in DEMO_USERS}, {"Sabina Owner", "Sabina Admin"})


if __name__ == "__main__":
    unittest.main()

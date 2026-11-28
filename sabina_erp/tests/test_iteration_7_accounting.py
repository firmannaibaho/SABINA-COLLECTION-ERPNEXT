"""Iteration 7 verification tests: Business Cash Segregation, Financial Summary, and Script Reports."""

from __future__ import annotations

import json
import pathlib
import types
import unittest

from sabina_erp.controllers.accounting import summarize_financials, validate_payment_entry
from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.sabina_erp.report.sabina_hpp_per_order.sabina_hpp_per_order import get_columns as hpp_cols
from sabina_erp.sabina_erp.report.sabina_reseller_receivables.sabina_reseller_receivables import (
    get_columns as ar_cols,
)

REPORT_DIR = pathlib.Path(__file__).resolve().parents[1] / "sabina_erp" / "report"


def make_doc(**kwargs):
    return types.SimpleNamespace(**kwargs)


class TestIteration7AccountingAndReports(unittest.TestCase):
    def test_payment_entry_blocks_personal_accounts_and_non_positive_amounts(self):
        with self.assertRaises(SabinaValidationError):
            validate_payment_entry(make_doc(paid_amount=0, paid_from="Kas Usaha - SC", paid_to="Bank Usaha - SC"))

        with self.assertRaises(SabinaValidationError):
            validate_payment_entry(make_doc(paid_amount=500000, paid_from="Rekening Pribadi Owner", paid_to="Kas Usaha - SC"))

        validate_payment_entry(make_doc(paid_amount=500000, paid_from="Kas Operasional Workshop - SC", paid_to="Supplier Payable - SC"))

    def test_financial_summary_pnl_and_cash_flow(self):
        summary = summarize_financials(
            sales_revenue=50_000_000,
            cogs_material=20_000_000,
            piecework_wages=8_000_000,
            operating_expenses=5_000_000,
            cash_inflows=42_000_000,
            cash_outflows=31_000_000,
            outstanding_receivables=8_000_000,
        )
        self.assertEqual(summary["total_hpp"], 28_000_000.0)
        self.assertEqual(summary["gross_profit"], 22_000_000.0)
        self.assertEqual(summary["net_profit"], 17_000_000.0)
        self.assertEqual(summary["net_cash_flow"], 11_000_000.0)
        self.assertEqual(summary["outstanding_receivables"], 8_000_000.0)

    def test_script_reports_valid_json_and_columns(self):
        hpp_meta = json.loads((REPORT_DIR / "sabina_hpp_per_order" / "sabina_hpp_per_order.json").read_text(encoding="utf-8"))
        ar_meta = json.loads((REPORT_DIR / "sabina_reseller_receivables" / "sabina_reseller_receivables.json").read_text(encoding="utf-8"))
        self.assertEqual(hpp_meta["report_type"], "Script Report")
        self.assertEqual(ar_meta["report_type"], "Script Report")
        self.assertGreaterEqual(len(hpp_cols()), 10)
        self.assertGreaterEqual(len(ar_cols()), 5)


if __name__ == "__main__":
    unittest.main()

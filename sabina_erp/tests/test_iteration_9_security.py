"""Iteration 9 verification tests: API Token Auth, Rate Limiting, Error Sanitization, Workflows, and Hooks."""

from __future__ import annotations

import json
import pathlib
import unittest

import sabina_erp.hooks as hooks
from sabina_erp.utils.security import (
    RateLimitExceededError,
    SlidingWindowRateLimiter,
    log_security_event,
    sanitize_error_response,
    verify_api_token_header,
)

FIXTURES_DIR = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


class TestIteration9SecurityAndControls(unittest.TestCase):
    def test_api_token_header_validation(self):
        self.assertTrue(verify_api_token_header("token abcdef123456:secret987654"))
        self.assertFalse(verify_api_token_header(""))
        self.assertFalse(verify_api_token_header("Basic dXNlcjpwYXNz"))
        self.assertFalse(verify_api_token_header("token short:bad"))

    def test_sliding_window_rate_limiter_enforces_limit(self):
        limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=60)
        limiter.check("127.0.0.1", now=100.0)
        limiter.check("127.0.0.1", now=101.0)
        limiter.check("127.0.0.1", now=102.0)
        with self.assertRaises(RateLimitExceededError):
            limiter.check("127.0.0.1", now=103.0)
        # Window slides after 60s
        res = limiter.check("127.0.0.1", now=161.0)
        self.assertTrue(res["allowed"])

    def test_error_sanitization_strips_sql_and_tracebacks(self):
        sql_err = RuntimeError("pymysql.err.OperationalError: SELECT * FROM `tabSales Invoice` failed")
        resp = sanitize_error_response(sql_err)
        self.assertEqual(resp["status"], "error")
        self.assertNotIn("tabSales Invoice", resp["message"])
        self.assertNotIn("SELECT", resp["message"])

        safe_err = ValueError("Nomor Resi wajib diisi.")
        resp2 = sanitize_error_response(safe_err)
        self.assertEqual(resp2["message"], "Nomor Resi wajib diisi.")

    def test_workflow_fixtures_and_hooks_wiring(self):
        workflows = json.loads((FIXTURES_DIR / "workflow.json").read_text(encoding="utf-8"))
        wf_names = {w["workflow_name"] for w in workflows}
        self.assertIn("Sabina Sample Approval Workflow", wf_names)
        self.assertIn("Sabina Purchase Order Approval", wf_names)

        # Verify all critical ERPNext DocTypes are hooked in hooks.py
        for dt in ("Customer", "Sales Order", "Delivery Note", "Sales Invoice", "Purchase Order", "Purchase Receipt", "Work Order", "Stock Entry", "Payment Entry"):
            self.assertIn(dt, hooks.doc_events, f"{dt} missing from hooks.doc_events")
        self.assertIn("sabina_erp.controllers.scm.check_daily_reorder_alerts", hooks.scheduler_events["daily"])

        audit_line = log_security_event("APPROVE_SAMPLE", "Sabina Sample Approval", "SMP-2026-00001", user="owner@sabina.id")
        self.assertIn("SABINA AUDIT", audit_line)


if __name__ == "__main__":
    unittest.main()

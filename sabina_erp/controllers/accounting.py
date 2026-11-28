"""
Accounting & Financial Control Module for SABINA ERP.
Enforces business vs personal cash segregation, payment validation,
automatic Down Payment (DP) sync to Sales Order, and real-time P&L / Cash Flow metrics.
"""

from __future__ import annotations

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None

from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.controllers.sales import sync_dp_status

FORBIDDEN_PERSONAL_KEYWORDS = ("pribadi", "personal")


def _throw(message: str):
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(message)
    raise SabinaValidationError(message)


def validate_payment_entry(doc, method=None):
    """Validate Payment Entry amounts and enforce business-only cash/bank accounts."""
    paid_amount = float(getattr(doc, "paid_amount", 0) or 0)
    if paid_amount <= 0:
        _throw("Nominal pembayaran (paid_amount) harus lebih besar dari 0.")

    for field in ("paid_from", "paid_to"):
        acc_name = (getattr(doc, field, "") or "").lower()
        if any(kw in acc_name for kw in FORBIDDEN_PERSONAL_KEYWORDS):
            _throw(
                f"Akun '{getattr(doc, field)}' terdeteksi sebagai rekening pribadi. "
                "Sabina ERP mewajibkan pemisahan kas usaha dari kas pribadi."
            )


def on_submit_payment_entry(doc, method=None):
    """Sync verified Customer Down Payment (DP) back to referenced Sales Orders."""
    if getattr(doc, "payment_type", None) != "Receive":
        return
    if not frappe or not getattr(frappe, "db", None):
        return

    for ref in getattr(doc, "references", []) or []:
        if getattr(ref, "reference_doctype", None) == "Sales Order" and getattr(ref, "reference_name", None):
            so = frappe.get_doc("Sales Order", ref.reference_name)
            allocated = float(getattr(ref, "allocated_amount", 0) or 0)
            so.custom_dp_paid_amount = float(getattr(so, "custom_dp_paid_amount", 0) or 0) + allocated
            sync_dp_status(so)
            so.db_set("custom_dp_paid_amount", so.custom_dp_paid_amount)
            so.db_set("custom_dp_status", so.custom_dp_status)


def summarize_financials(
    *,
    sales_revenue: float,
    cogs_material: float,
    piecework_wages: float,
    operating_expenses: float,
    cash_inflows: float,
    cash_outflows: float,
    outstanding_receivables: float,
) -> dict:
    """Compute real-time P&L, Cash Flow, and Receivable KPIs."""
    total_hpp = round(cogs_material + piecework_wages, 2)
    gross_profit = round(sales_revenue - total_hpp, 2)
    total_expenses = round(total_hpp + operating_expenses, 2)
    net_profit = round(sales_revenue - total_expenses, 2)
    net_cash_flow = round(cash_inflows - cash_outflows, 2)

    return {
        "total_revenue": round(sales_revenue, 2),
        "total_hpp": total_hpp,
        "gross_profit": gross_profit,
        "gross_margin_pct": round((gross_profit / sales_revenue) * 100, 2) if sales_revenue > 0 else 0.0,
        "operating_expenses": round(operating_expenses, 2),
        "total_expenses": total_expenses,
        "net_profit": net_profit,
        "net_margin_pct": round((net_profit / sales_revenue) * 100, 2) if sales_revenue > 0 else 0.0,
        "cash_inflows": round(cash_inflows, 2),
        "cash_outflows": round(cash_outflows, 2),
        "net_cash_flow": net_cash_flow,
        "outstanding_receivables": round(outstanding_receivables, 2),
    }

"""
Manufacturing, Production Authorization Gate, Waste Recording, and Automatic HPP
Calculator for SABINA ERP.
"""

from __future__ import annotations

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None

from sabina_erp.controllers.crm import SabinaValidationError

DEFAULT_OVERHEAD_RATE_PCT = 0.08  # 8% workshop electricity & auxiliary overhead


def _throw(message: str):
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(message)
    raise SabinaValidationError(message)


def validate_work_order(doc, method=None, *, sales_order_info: dict | None = None):
    """
    Production Authorization Gate:
    - 1-unit sample production WO must have qty == 1.
    - Full production WO for Custom/B2B orders is BLOCKED until:
      (a) Sample Approval status == 'Sample Approved' (ACC), AND
      (b) Down Payment status in ('DP Verified', 'Paid in Full').
    """
    qty = float(getattr(doc, "qty", 0) or 0)
    if qty <= 0:
        _throw("Kuantitas produksi Work Order harus lebih besar dari 0.")

    is_sample_wo = bool(getattr(doc, "custom_is_sample_wo", 0))
    if is_sample_wo:
        if qty != 1:
            _throw("Work Order pembuatan sampel prototipe harus berkuantitas tepat 1 unit.")
        return

    so_name = getattr(doc, "sales_order", None)
    if not so_name:
        return

    info = sales_order_info
    if info is None and frappe and getattr(frappe, "db", None):
        info = frappe.db.get_value(
            "Sales Order",
            so_name,
            ["custom_is_custom_order", "custom_status_sampel", "custom_dp_status", "custom_sample_approval"],
            as_dict=True,
        ) or {}

    if not info or not info.get("custom_is_custom_order"):
        return

    if info.get("custom_status_sampel") != "Sample Approved":
        _throw(
            f"Produksi massal untuk Sales Order '{so_name}' DIBLOKIR: "
            f"Status sampel saat ini '{info.get('custom_status_sampel')}' (harus 'Sample Approved' / ACC)."
        )

    if info.get("custom_dp_status") not in ("DP Verified", "Paid in Full"):
        _throw(
            f"Produksi massal untuk Sales Order '{so_name}' DIBLOKIR: "
            f"Status DP saat ini '{info.get('custom_dp_status')}' (DP minimal 30% harus terverifikasi)."
        )

    if info.get("custom_sample_approval") and not getattr(doc, "custom_sample_approval_ref", None):
        doc.custom_sample_approval_ref = info["custom_sample_approval"]


def validate_stock_entry(doc, method=None):
    """Validate production waste and direct piecework labor fields on Stock Entry."""
    waste_qty = float(getattr(doc, "custom_sisa_limbah_qty", 0) or 0)
    labor_cost = float(getattr(doc, "custom_upah_borongan_total", 0) or 0)
    if waste_qty < 0:
        _throw("Kuantitas sisa limbah produksi tidak boleh bernilai negatif.")
    if labor_cost < 0:
        _throw("Total upah borongan pada Stock Entry tidak boleh bernilai negatif.")


def calculate_hpp(
    *,
    direct_material_cost: float,
    direct_piecework_labor: float,
    produced_qty: int,
    overhead_cost: float | None = None,
    overhead_rate_pct: float = DEFAULT_OVERHEAD_RATE_PCT,
    selling_revenue: float | None = None,
) -> dict:
    """
    Automatic Cost of Goods Manufactured (HPP) Calculation:
      HPP Total = Direct Material Cost + Direct Piecework Labor + Workshop Overhead
    """
    if produced_qty <= 0:
        raise SabinaValidationError("Produced qty must be greater than 0 to compute HPP per unit.")
    if direct_material_cost < 0 or direct_piecework_labor < 0:
        raise SabinaValidationError("Material and labor costs cannot be negative.")

    if overhead_cost is None:
        overhead_cost = round((direct_material_cost + direct_piecework_labor) * overhead_rate_pct, 2)

    total_hpp = round(direct_material_cost + direct_piecework_labor + overhead_cost, 2)
    hpp_per_unit = round(total_hpp / produced_qty, 2)

    result = {
        "direct_material_cost": round(direct_material_cost, 2),
        "direct_piecework_labor": round(direct_piecework_labor, 2),
        "overhead_cost": round(overhead_cost, 2),
        "total_hpp": total_hpp,
        "produced_qty": produced_qty,
        "hpp_per_unit": hpp_per_unit,
    }

    if selling_revenue is not None and selling_revenue > 0:
        gross_profit = round(selling_revenue - total_hpp, 2)
        result["selling_revenue"] = round(selling_revenue, 2)
        result["gross_profit"] = gross_profit
        result["gross_margin_pct"] = round((gross_profit / selling_revenue) * 100, 2)

    return result

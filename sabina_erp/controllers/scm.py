"""
Supply Chain Management (SCM) & Inventory Controller for SABINA ERP.
Handles Purchase Order SoD (> Rp 5.000.000), Ulos price range validation,
3-way matching over-receipt guard (max 105%), and the Dynamic Regional Ulos
Buffer Alert & Lead-Time Estimator (3-5 days).
"""

from __future__ import annotations

import math

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None

from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.controllers.sales import is_owner

PO_OWNER_APPROVAL_THRESHOLD = 5_000_000.0
ULOS_MIN_PRICE_PER_SHEET = 25_000.0
ULOS_MAX_PRICE_PER_SHEET = 3_500_000.0
MAX_OVER_RECEIPT_RATIO = 1.05


def _throw(message: str):
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(message)
    raise SabinaValidationError(message)


def _is_unauthorized_po_owner_approval(doc, owner_actor: bool, previous_owner_approved: int | None = None) -> bool:
    if owner_actor or not bool(getattr(doc, "custom_owner_approved", 0)):
        return False
    if previous_owner_approved is not None:
        return not bool(previous_owner_approved)
    if hasattr(doc, "get_doc_before_save"):
        prev = doc.get_doc_before_save()
        if prev is None:
            return True
        return not bool(getattr(prev, "custom_owner_approved", 0))
    return False


def validate_purchase_order(
    doc,
    method=None,
    *,
    user_roles: list[str] | None = None,
    previous_owner_approved: int | None = None,
):
    """Server-side validation hook for Purchase Order."""
    items = getattr(doc, "items", []) or []
    owner_actor = is_owner(user_roles)
    if _is_unauthorized_po_owner_approval(doc, owner_actor, previous_owner_approved):
        _throw(
            "Hanya Sabina Owner yang berwenang mengaktifkan 'Owner Approved' pada Purchase Order "
            "(Segregation of Duties)."
        )
    owner_approved = bool(getattr(doc, "custom_owner_approved", 0))

    for row in items:
        qty = float(getattr(row, "qty", 0) or 0)
        rate = float(getattr(row, "rate", 0) or 0)
        item_code = getattr(row, "item_code", "") or ""
        if qty <= 0:
            _throw(f"Kuantitas pembelian '{item_code}' harus lebih besar dari 0.")
        if rate < 0:
            _throw(f"Harga beli '{item_code}' tidak boleh negatif.")

        # Validate Ulos per-sheet realistic market range (Rp 25.000 - Rp 3.500.000)
        if item_code.startswith("RM-ULOS-") and not (owner_actor or owner_approved):
            if rate < ULOS_MIN_PRICE_PER_SHEET or rate > ULOS_MAX_PRICE_PER_SHEET:
                _throw(
                    f"Harga kain Ulos '{item_code}' (Rp {rate:,.0f}/lembar) berada di luar rentang wajar "
                    f"Rp {ULOS_MIN_PRICE_PER_SHEET:,.0f} – Rp {ULOS_MAX_PRICE_PER_SHEET:,.0f}. "
                    "Diperlukan verifikasi dan persetujuan Sabina Owner."
                )

    # Allow Admin to save Draft / submit into Pending Owner Approval workflow queue;
    # strictly block approval/submission above threshold without Owner authorization.
    wf_state = getattr(doc, "workflow_state", None)
    docstatus = int(getattr(doc, "docstatus", 0) or 0)
    is_awaiting_owner_workflow = (
        method != "before_submit"
        and docstatus == 0
        and wf_state in ("Draft", "Pending Owner Approval")
    )

    grand_total = float(getattr(doc, "grand_total", 0) or 0)
    if grand_total > PO_OWNER_APPROVAL_THRESHOLD and not (owner_actor or owner_approved or is_awaiting_owner_workflow):
        _throw(
            f"Purchase Order senilai Rp {grand_total:,.0f} melebihi batas otorisasi Admin "
            f"(Rp {PO_OWNER_APPROVAL_THRESHOLD:,.0f}). Diperlukan persetujuan Sabina Owner."
        )


def validate_purchase_receipt(
    doc,
    method=None,
    *,
    po_qty_map: dict[str, float] | None = None,
    previously_received_map: dict[str, float] | None = None,
):
    """3-Way Matching Over-Receipt Guard (cumulative max 105% of PO qty across partial receipts)."""
    items = getattr(doc, "items", []) or []
    seen_in_doc: dict[str, float] = {}

    for row in items:
        received_qty = float(getattr(row, "qty", 0) or 0)
        if received_qty <= 0:
            _throw(f"Kuantitas penerimaan '{getattr(row, 'item_code', '')}' harus lebih besar dari 0.")

        po_detail = getattr(row, "purchase_order_item", None)
        ordered_qty = None
        prior_received = 0.0

        if po_qty_map is not None and po_detail in po_qty_map:
            ordered_qty = po_qty_map[po_detail]
        elif po_detail and frappe and getattr(frappe, "db", None):
            ordered_qty = frappe.db.get_value("Purchase Order Item", po_detail, "qty")

        if previously_received_map is not None and po_detail in previously_received_map:
            prior_received = float(previously_received_map[po_detail] or 0)
        elif po_detail and frappe and getattr(frappe, "db", None):
            prior_received = float(
                frappe.db.sql(
                    """
                    SELECT COALESCE(SUM(pri.qty), 0)
                    FROM `tabPurchase Receipt Item` pri
                    INNER JOIN `tabPurchase Receipt` pr ON pr.name = pri.parent
                    WHERE pr.docstatus = 1
                      AND pri.purchase_order_item = %s
                      AND pr.name != %s
                    """,
                    (po_detail, getattr(doc, "name", "") or ""),
                )[0][0]
                or 0
            )

        if ordered_qty is not None and float(ordered_qty) > 0:
            if po_detail:
                seen_in_doc[po_detail] = seen_in_doc.get(po_detail, 0.0) + received_qty
                cumulative_qty = prior_received + seen_in_doc[po_detail]
            else:
                cumulative_qty = prior_received + received_qty

            max_allowed = float(ordered_qty) * MAX_OVER_RECEIPT_RATIO
            if cumulative_qty > max_allowed:
                _throw(
                    f"Over-Receipt Guard: Total penerimaan '{getattr(row, 'item_code', '')}' ({cumulative_qty:g}) "
                    f"melebihi toleransi 105% dari kuantitas PO ({ordered_qty:g})."
                )


def evaluate_reorder_alerts(stock_snapshots: list[dict]) -> list[dict]:
    """
    SCM Innovation: Dynamic Regional Ulos Buffer Alert & Lead-Time Estimator.
    Evaluates real-time Bin quantities against reorder thresholds and 3-5 day regional lead times.
    """
    alerts = []
    for snap in stock_snapshots:
        actual_qty = float(snap.get("actual_qty", 0) or 0)
        reorder_level = float(snap.get("reorder_level", 0) or 0)
        reorder_qty = float(snap.get("reorder_qty", 0) or 0)
        lead_time_days = int(snap.get("lead_time_days", 4) or 4)
        avg_daily_use = float(snap.get("avg_daily_consumption", 0) or 0)

        days_of_cover = math.inf if avg_daily_use <= 0 else round(actual_qty / avg_daily_use, 1)
        lead_time_demand = avg_daily_use * lead_time_days
        dynamic_threshold = max(reorder_level, lead_time_demand)

        if actual_qty <= 0:
            severity = "CRITICAL_STOCKOUT"
        elif actual_qty <= dynamic_threshold or days_of_cover <= lead_time_days:
            severity = "REORDER_NOW"
        else:
            severity = "HEALTHY"

        if severity != "HEALTHY":
            recommended_qty = max(reorder_qty, math.ceil(dynamic_threshold - actual_qty + lead_time_demand))
            alerts.append(
                {
                    "item_code": snap["item_code"],
                    "item_name": snap.get("item_name", snap["item_code"]),
                    "warehouse": snap.get("warehouse", ""),
                    "actual_qty": actual_qty,
                    "reorder_level": reorder_level,
                    "dynamic_threshold": round(dynamic_threshold, 2),
                    "lead_time_days": lead_time_days,
                    "days_of_cover": None if math.isinf(days_of_cover) else days_of_cover,
                    "severity": severity,
                    "recommended_order_qty": recommended_qty,
                }
            )
    return alerts


def check_daily_reorder_alerts() -> list[dict]:
    """Scheduled daily job inside Frappe to query real Bin levels and alert Admin/Owner."""
    if not frappe or not getattr(frappe, "db", None):
        return []

    rows = frappe.db.sql(
        """
        SELECT
            b.item_code,
            i.item_name,
            b.warehouse,
            b.actual_qty,
            ir.warehouse_reorder_level AS reorder_level,
            ir.warehouse_reorder_qty AS reorder_qty,
            COALESCE(i.custom_buffer_lead_time_days, 4) AS lead_time_days
        FROM `tabBin` b
        INNER JOIN `tabItem` i ON i.name = b.item_code
        INNER JOIN `tabItem Reorder` ir
            ON ir.parent = i.name AND ir.warehouse = b.warehouse
        WHERE i.disabled = 0
        """,
        as_dict=True,
    )
    alerts = evaluate_reorder_alerts(rows)
    if alerts and hasattr(frappe, "publish_realtime"):
        frappe.publish_realtime("sabina_reorder_alerts", {"count": len(alerts), "alerts": alerts})
    return alerts

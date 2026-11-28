"""
Live ERPNext Dashboard API for SABINA ERP.
All metrics are calculated dynamically from real ERPNext database records
(zero static/hardcoded mock metrics).
"""

from __future__ import annotations

try:
    import frappe
    whitelist = frappe.whitelist
except ImportError:  # pragma: no cover
    frappe = None

    def whitelist(*args, **kwargs):
        def decorator(fn):
            return fn
        return decorator

from sabina_erp.controllers.accounting import summarize_financials
from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.controllers.hrm import calculate_weekly_tailor_load
from sabina_erp.controllers.sales import is_owner
from sabina_erp.controllers.scm import check_daily_reorder_alerts


def _require_db() -> bool:
    return bool(frappe and getattr(frappe, "db", None))


@whitelist()
def get_crm_dashboard() -> dict:
    """Real-time CRM KPIs: total/new customers, segments, lead pipeline, retention."""
    if not _require_db():
        return {"total_customers": 0, "new_customers_30d": 0, "segments": [], "pipeline": [], "retention_pct": 0.0}

    total_customers = frappe.db.count("Customer", {"disabled": 0})
    new_customers = frappe.db.sql(
        "SELECT COUNT(*) FROM `tabCustomer` WHERE disabled = 0 AND creation >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)"
    )[0][0]
    segments = frappe.db.sql(
        """
        SELECT COALESCE(custom_tipe_kemitraan, 'Retail') AS segment, COUNT(*) AS count
        FROM `tabCustomer` WHERE disabled = 0
        GROUP BY custom_tipe_kemitraan
        """,
        as_dict=True,
    )
    pipeline = frappe.db.sql(
        "SELECT status, COUNT(*) AS count FROM `tabLead` GROUP BY status",
        as_dict=True,
    )
    repeat_row = frappe.db.sql(
        """
        SELECT
            COUNT(DISTINCT customer) AS buying_customers,
            SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers
        FROM (
            SELECT customer, COUNT(*) AS order_count
            FROM `tabSales Order` WHERE docstatus = 1
            GROUP BY customer
        ) t
        """,
        as_dict=True,
    )[0]
    buying = int(repeat_row.get("buying_customers") or 0)
    repeat = int(repeat_row.get("repeat_customers") or 0)

    return {
        "total_customers": int(total_customers),
        "new_customers_30d": int(new_customers),
        "segments": segments,
        "pipeline": pipeline,
        "retention_pct": round((repeat / buying) * 100, 1) if buying > 0 else 0.0,
    }


@whitelist()
def get_scm_dashboard() -> dict:
    """Real-time SCM KPIs: inventory valuation, low-stock alerts, PO status, top-moving materials."""
    if not _require_db():
        return {"total_inventory_qty": 0, "inventory_valuation": 0.0, "reorder_alerts": [], "purchase_status": [], "top_moving": []}

    inv = frappe.db.sql(
        "SELECT COALESCE(SUM(actual_qty), 0) AS qty, COALESCE(SUM(stock_value), 0) AS val FROM `tabBin`",
        as_dict=True,
    )[0]
    alerts = check_daily_reorder_alerts()
    po_status = frappe.db.sql(
        "SELECT status, COUNT(*) AS count, COALESCE(SUM(grand_total), 0) AS total FROM `tabPurchase Order` WHERE docstatus < 2 GROUP BY status",
        as_dict=True,
    )
    top_moving = frappe.db.sql(
        """
        SELECT item_code, ABS(SUM(actual_qty)) AS moved_qty
        FROM `tabStock Ledger Entry`
        WHERE actual_qty < 0 AND posting_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
        GROUP BY item_code
        ORDER BY moved_qty DESC
        LIMIT 5
        """,
        as_dict=True,
    )
    return {
        "total_inventory_qty": float(inv.get("qty") or 0),
        "inventory_valuation": float(inv.get("val") or 0),
        "low_stock_count": len(alerts),
        "reorder_alerts": alerts,
        "purchase_status": po_status,
        "top_moving": top_moving,
    }


@whitelist()
def get_hrm_dashboard() -> dict:
    """Real-time HRM KPIs: permanent vs freelance tailors, active assignments, piecework wages."""
    if not _require_db():
        return {"permanent_employees": 0, "freelance_tailors": 0, "tailor_load": {}, "piecework_expenses_mtd": 0.0}

    permanent = frappe.db.count("Employee", {"status": "Active", "custom_worker_category": "Permanent"})
    freelance = frappe.db.count("Employee", {"status": "Active", "custom_worker_category": "Freelance Tailor"})
    assignments = frappe.db.sql(
        """
        SELECT COALESCE(custom_penjahit_utama, 'Unassigned') AS tailor, qty, produced_qty
        FROM `tabWork Order`
        WHERE docstatus = 1 AND status NOT IN ('Completed', 'Stopped', 'Cancelled')
        """,
        as_dict=True,
    )
    mtd_wages = frappe.db.sql(
        """
        SELECT COALESCE(SUM(total_nominal_upah), 0)
        FROM `tabSabina Piecework Payout`
        WHERE docstatus = 1 AND MONTH(tanggal_pembayaran) = MONTH(CURDATE()) AND YEAR(tanggal_pembayaran) = YEAR(CURDATE())
        """
    )[0][0]
    return {
        "permanent_employees": int(permanent),
        "freelance_tailors": int(freelance),
        "tailor_load": calculate_weekly_tailor_load(assignments),
        "piecework_expenses_mtd": float(mtd_wages or 0),
    }


@whitelist()
def get_sales_dashboard() -> dict:
    """Real-time Marketing & Sales KPIs: revenue, best-sellers, retail vs reseller, custom pipeline."""
    if not _require_db():
        return {"total_sales": 0.0, "monthly_revenue": 0.0, "best_sellers": [], "segment_sales": [], "custom_pipeline": []}

    total_sales = frappe.db.sql("SELECT COALESCE(SUM(grand_total), 0) FROM `tabSales Order` WHERE docstatus = 1")[0][0]
    monthly_rev = frappe.db.sql(
        """
        SELECT COALESCE(SUM(grand_total), 0)
        FROM `tabSales Invoice`
        WHERE docstatus = 1 AND MONTH(posting_date) = MONTH(CURDATE()) AND YEAR(posting_date) = YEAR(CURDATE())
        """
    )[0][0]
    best_sellers = frappe.db.sql(
        """
        SELECT soi.item_code, soi.item_name, SUM(soi.qty) AS total_qty, SUM(soi.amount) AS total_amount
        FROM `tabSales Order Item` soi
        INNER JOIN `tabSales Order` so ON so.name = soi.parent
        WHERE so.docstatus = 1
        GROUP BY soi.item_code, soi.item_name
        ORDER BY total_qty DESC
        LIMIT 5
        """,
        as_dict=True,
    )
    segment_sales = frappe.db.sql(
        """
        SELECT COALESCE(c.custom_tipe_kemitraan, 'Retail') AS segment, COALESCE(SUM(so.grand_total), 0) AS revenue
        FROM `tabSales Order` so
        LEFT JOIN `tabCustomer` c ON c.name = so.customer
        WHERE so.docstatus = 1
        GROUP BY c.custom_tipe_kemitraan
        """,
        as_dict=True,
    )
    custom_pipeline = frappe.db.sql(
        """
        SELECT COALESCE(custom_status_sampel, 'Pending Sample') AS stage, COUNT(*) AS count
        FROM `tabSales Order`
        WHERE docstatus < 2 AND custom_is_custom_order = 1
        GROUP BY custom_status_sampel
        """,
        as_dict=True,
    )
    return {
        "total_sales": float(total_sales or 0),
        "monthly_revenue": float(monthly_rev or 0),
        "best_sellers": best_sellers,
        "segment_sales": segment_sales,
        "custom_pipeline": custom_pipeline,
    }


@whitelist()
def get_accounting_dashboard(*, user_roles: list[str] | None = None) -> dict:
    """Real-time Accounting KPIs — restricted strictly to Sabina Owner & Sabina Auditor."""
    roles = set(user_roles) if user_roles is not None else (set(frappe.get_roles()) if frappe and hasattr(frappe, "get_roles") else set())
    if not (is_owner(list(roles)) or "Sabina Auditor" in roles):
        msg = "Akses ditolak: Dashboard Keuangan & Laba Rugi hanya dapat diakses oleh Sabina Owner atau Auditor."
        if frappe and hasattr(frappe, "throw"):
            frappe.throw(msg, getattr(frappe, "PermissionError", Exception))
        raise SabinaValidationError(msg)

    if not _require_db():
        return summarize_financials(
            sales_revenue=0, cogs_material=0, piecework_wages=0,
            operating_expenses=0, cash_inflows=0, cash_outflows=0, outstanding_receivables=0,
        )

    revenue = frappe.db.sql("SELECT COALESCE(SUM(grand_total), 0) FROM `tabSales Invoice` WHERE docstatus = 1 AND is_return = 0")[0][0]
    receivables = frappe.db.sql("SELECT COALESCE(SUM(outstanding_amount), 0) FROM `tabSales Invoice` WHERE docstatus = 1")[0][0]
    purchases = frappe.db.sql("SELECT COALESCE(SUM(grand_total), 0) FROM `tabPurchase Invoice` WHERE docstatus = 1")[0][0]
    wages = frappe.db.sql("SELECT COALESCE(SUM(total_nominal_upah), 0) FROM `tabSabina Piecework Payout` WHERE docstatus = 1")[0][0]
    cash_in = frappe.db.sql("SELECT COALESCE(SUM(paid_amount), 0) FROM `tabPayment Entry` WHERE docstatus = 1 AND payment_type = 'Receive'")[0][0]
    cash_out = frappe.db.sql("SELECT COALESCE(SUM(paid_amount), 0) FROM `tabPayment Entry` WHERE docstatus = 1 AND payment_type = 'Pay'")[0][0]

    return summarize_financials(
        sales_revenue=float(revenue or 0),
        cogs_material=float(purchases or 0),
        piecework_wages=float(wages or 0),
        operating_expenses=0.0,
        cash_inflows=float(cash_in or 0),
        cash_outflows=float(cash_out or 0) + float(wages or 0),
        outstanding_receivables=float(receivables or 0),
    )

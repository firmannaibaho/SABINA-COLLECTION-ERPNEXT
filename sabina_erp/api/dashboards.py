"""
Live ERPNext Dashboard API for SABINA ERP.
Matches the exact Chapter IV Figma designs (4.6 CRM, 4.7 SCM, 4.8 HRM,
4.9 Marketing & Sales, plus Owner/Auditor Accounting & HPP).
All metrics are calculated dynamically from real ERPNext MariaDB tables.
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


def _active_company() -> str:
    """Return primary Sabina Collection company so ERPNext Demo Company records never pollute dashboards."""
    if _require_db():
        if frappe.db.exists("Company", "Sabina Collection"):
            return "Sabina Collection"
        default_co = frappe.db.get_single_value("Global Defaults", "default_company")
        if default_co:
            return default_co
    return "Sabina Collection"


DEMO_EXTERNAL_CUSTOMERS = (
    "Palmer Productions Ltd.",
    "West View Software Ltd.",
    "Grant Plastics Ltd.",
    "Blue Ridge Logistics",
)


@whitelist()
def get_crm_dashboard() -> dict:
    """4.6 CRM KPIs, segmentation, Ulos Heritage B2B Seminar Radar, and +62 directory."""
    if not _require_db():
        return {
            "total_customers": 0,
            "new_customers_30d": 0,
            "retention_pct": 0.0,
            "reseller_receivables": 0.0,
            "segments": [],
            "pipeline": [],
            "b2b_radar": [],
            "customers_directory": [],
        }

    company = _active_company()
    demo_excluded = list(DEMO_EXTERNAL_CUSTOMERS)

    total_customers = int(
        frappe.db.count("Customer", {"disabled": 0, "name": ["not in", demo_excluded]})
    )
    new_customers = int(
        frappe.db.sql(
            """
            SELECT COUNT(*) FROM `tabCustomer`
            WHERE disabled = 0
              AND name NOT IN %(demo)s
              AND creation >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            """,
            {"demo": tuple(demo_excluded)},
        )[0][0]
    )
    segments = frappe.db.sql(
        """
        SELECT COALESCE(custom_tipe_kemitraan, 'Retail') AS segment, COUNT(*) AS count
        FROM `tabCustomer`
        WHERE disabled = 0 AND name NOT IN %(demo)s
        GROUP BY custom_tipe_kemitraan
        ORDER BY count DESC
        """,
        {"demo": tuple(demo_excluded)},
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
            FROM `tabSales Order`
            WHERE docstatus = 1 AND company = %s
            GROUP BY customer
        ) t
        """,
        (company,),
        as_dict=True,
    )[0]
    buying = int(repeat_row.get("buying_customers") or 0)
    repeat = int(repeat_row.get("repeat_customers") or 0)

    reseller_ar = float(
        frappe.db.sql(
            """
            SELECT COALESCE(SUM(si.outstanding_amount), 0)
            FROM `tabSales Invoice` si
            INNER JOIN `tabCustomer` c ON c.name = si.customer
            WHERE si.docstatus = 1 AND si.company = %s AND c.custom_tipe_kemitraan = 'Reseller'
            """,
            (company,),
        )[0][0]
        or 0
    )

    b2b_radar = frappe.get_all(
        "Customer",
        filters={"custom_tipe_kemitraan": "Instansi B2B", "disabled": 0, "name": ["not in", demo_excluded]},
        fields=["name", "customer_name", "custom_preferred_ulos", "custom_b2b_seminar_month", "mobile_no"],
        order_by="customer_name asc",
        limit_page_length=10,
    )

    customers_directory = frappe.get_all(
        "Customer",
        filters={"disabled": 0, "name": ["not in", demo_excluded]},
        fields=[
            "name",
            "customer_name",
            "custom_tipe_kemitraan",
            "mobile_no",
            "custom_preferred_ulos",
            "custom_plafon_kredit",
            "default_price_list",
        ],
        order_by="modified desc",
        limit_page_length=12,
    )

    return {
        "total_customers": total_customers,
        "new_customers_30d": new_customers,
        "retention_pct": round((repeat / buying) * 100, 1) if buying > 0 else 0.0,
        "reseller_receivables": reseller_ar,
        "segments": segments,
        "pipeline": pipeline,
        "b2b_radar": b2b_radar,
        "customers_directory": customers_directory,
    }


@whitelist()
def get_scm_dashboard() -> dict:
    """4.7 SCM KPIs, Dynamic Regional Ulos Buffer Alerts (3-5d), PO Approval Status, Top-Moving."""
    if not _require_db():
        return {
            "total_inventory_qty": 0.0,
            "inventory_valuation": 0.0,
            "low_stock_count": 0,
            "open_po_count": 0,
            "avg_lead_time_days": 4.0,
            "reorder_alerts": [],
            "purchase_status": [],
            "recent_pos": [],
            "top_moving": [],
        }

    company = _active_company()
    inv = frappe.db.sql(
        """
        SELECT COALESCE(SUM(b.actual_qty), 0) AS qty, COALESCE(SUM(b.stock_value), 0) AS val
        FROM `tabBin` b
        INNER JOIN `tabWarehouse` w ON w.name = b.warehouse
        WHERE w.company = %s AND w.disabled = 0
        """,
        (company,),
        as_dict=True,
    )[0]
    alerts = check_daily_reorder_alerts()
    po_status = frappe.db.sql(
        "SELECT status, COUNT(*) AS count, COALESCE(SUM(grand_total), 0) AS total FROM `tabPurchase Order` WHERE docstatus < 2 AND company = %s GROUP BY status",
        (company,),
        as_dict=True,
    )
    open_po_count = int(
        frappe.db.count("Purchase Order", {"company": company, "docstatus": ["<", 2], "status": ["not in", ["Completed", "Closed", "Cancelled"]]})
    )
    avg_lt = float(
        frappe.db.sql(
            "SELECT COALESCE(AVG(custom_default_lead_time_days), 4.0) FROM `tabSupplier` WHERE disabled = 0 AND custom_default_lead_time_days > 0"
        )[0][0]
        or 4.0
    )
    recent_pos = frappe.get_all(
        "Purchase Order",
        filters={"company": company, "docstatus": ["<", 2]},
        fields=["name", "supplier", "grand_total", "status", "custom_owner_approved", "transaction_date"],
        order_by="creation desc",
        limit_page_length=8,
    )
    top_moving = frappe.db.sql(
        """
        SELECT sle.item_code, COALESCE(i.item_name, sle.item_code) AS item_name,
               COALESCE(i.stock_uom, 'Unit') AS uom, ABS(SUM(sle.actual_qty)) AS moved_qty
        FROM `tabStock Ledger Entry` sle
        LEFT JOIN `tabItem` i ON i.name = sle.item_code
        WHERE sle.company = %s
          AND sle.actual_qty < 0
          AND sle.posting_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
        GROUP BY sle.item_code, i.item_name, i.stock_uom
        ORDER BY moved_qty DESC
        LIMIT 5
        """,
        (company,),
        as_dict=True,
    )
    return {
        "total_inventory_qty": float(inv.get("qty") or 0),
        "inventory_valuation": float(inv.get("val") or 0),
        "low_stock_count": len(alerts),
        "open_po_count": open_po_count,
        "avg_lead_time_days": round(avg_lt, 1),
        "reorder_alerts": alerts,
        "purchase_status": po_status,
        "recent_pos": recent_pos,
        "top_moving": top_moving,
    }


@whitelist()
def get_hrm_dashboard() -> dict:
    """4.8 HRM KPIs, 3 Permanent + Freelance Tailors, Capacity Overload, and Instant Cash Voucher."""
    if not _require_db():
        return {
            "permanent_employees": 0,
            "freelance_tailors": 0,
            "capacity_utilization_pct": 0.0,
            "piecework_expenses_mtd": 0.0,
            "tailor_load": {"tailors": [], "overloaded_count": 0, "total_backlog_units": 0},
            "employees": [],
            "latest_payout": None,
        }

    company = _active_company()
    permanent = int(frappe.db.count("Employee", {"status": "Active", "custom_worker_category": "Permanent"}))
    freelance = int(frappe.db.count("Employee", {"status": "Active", "custom_worker_category": "Freelance Tailor"}))
    employees = frappe.get_all(
        "Employee",
        filters={"status": "Active"},
        fields=["name", "employee_name", "custom_worker_category", "custom_tailor_specialty"],
        order_by="custom_worker_category asc, employee_name asc",
        limit_page_length=20,
    )
    assignments = frappe.db.sql(
        """
        SELECT COALESCE(custom_penjahit_utama, 'Unassigned') AS tailor, qty, produced_qty
        FROM `tabWork Order`
        WHERE docstatus = 1 AND company = %s AND status NOT IN ('Completed', 'Stopped', 'Cancelled')
        """,
        (company,),
        as_dict=True,
    )
    tailor_load = calculate_weekly_tailor_load(assignments)
    tailors = tailor_load.get("tailors", [])
    avg_util = round(sum(t["utilization_pct"] for t in tailors) / len(tailors), 1) if tailors else 0.0

    mtd_wages = float(
        frappe.db.sql(
            """
            SELECT COALESCE(SUM(total_nominal_upah), 0)
            FROM `tabSabina Piecework Payout`
            WHERE docstatus = 1 AND MONTH(tanggal_pembayaran) = MONTH(CURDATE()) AND YEAR(tanggal_pembayaran) = YEAR(CURDATE())
            """
        )[0][0]
        or 0
    )

    latest_payout = None
    payout_names = frappe.get_all(
        "Sabina Piecework Payout",
        filters={"docstatus": ["<", 2]},
        fields=["name"],
        order_by="creation desc",
        limit_page_length=1,
    )
    if payout_names:
        pdoc = frappe.get_doc("Sabina Piecework Payout", payout_names[0].name)
        latest_payout = {
            "name": pdoc.name,
            "penjahit": pdoc.penjahit,
            "tanggal_pembayaran": str(pdoc.tanggal_pembayaran),
            "total_qty_selesai": pdoc.total_qty_selesai,
            "total_nominal_upah": float(pdoc.total_nominal_upah or 0),
            "qc_verified_by": pdoc.qc_verified_by,
            "status_pembayaran": pdoc.status_pembayaran,
            "journal_entry_ref": pdoc.journal_entry_ref,
            "docstatus": pdoc.docstatus,
            "items": [
                {
                    "work_order_ref": r.work_order_ref,
                    "item_tas": r.item_tas,
                    "qty_selesai": r.qty_selesai,
                    "tarif_upah_per_unit": float(r.tarif_upah_per_unit or 0),
                    "total_upah": float(r.total_upah or 0),
                }
                for r in (pdoc.rincian_pengerjaan or [])
            ],
        }

    return {
        "permanent_employees": permanent,
        "freelance_tailors": freelance,
        "capacity_utilization_pct": avg_util,
        "piecework_expenses_mtd": mtd_wages,
        "tailor_load": tailor_load,
        "employees": employees,
        "latest_payout": latest_payout,
    }


@whitelist()
def get_sales_dashboard() -> dict:
    """4.9 Marketing & Sales KPIs, Multi-Channel Mix, Kanban Sample ACC Portal, Lion Parcel AWB."""
    if not _require_db():
        return {
            "total_sales": 0.0,
            "monthly_revenue": 0.0,
            "dp_verified_total": 0.0,
            "custom_orders_active": 0,
            "best_sellers": [],
            "channel_sales": [],
            "segment_sales": [],
            "custom_pipeline": [],
            "kanban_orders": [],
            "recent_deliveries": [],
        }

    company = _active_company()
    total_sales = float(frappe.db.sql("SELECT COALESCE(SUM(grand_total), 0) FROM `tabSales Order` WHERE docstatus = 1 AND company = %s", (company,))[0][0] or 0)
    monthly_rev = float(
        frappe.db.sql(
            """
            SELECT COALESCE(SUM(grand_total), 0)
            FROM `tabSales Invoice`
            WHERE docstatus = 1 AND is_return = 0 AND company = %s
              AND MONTH(posting_date) = MONTH(CURDATE()) AND YEAR(posting_date) = YEAR(CURDATE())
            """,
            (company,),
        )[0][0]
        or 0
    )
    dp_verified = float(
        frappe.db.sql(
            "SELECT COALESCE(SUM(custom_dp_paid_amount), 0) FROM `tabSales Order` WHERE docstatus < 2 AND company = %s AND custom_dp_paid_amount > 0",
            (company,),
        )[0][0]
        or 0
    )
    custom_active = int(
        frappe.db.count("Sales Order", {"company": company, "docstatus": ["<", 2], "custom_is_custom_order": 1, "status": ["not in", ["Completed", "Closed", "Cancelled"]]})
    )
    best_sellers = frappe.db.sql(
        """
        SELECT soi.item_code, soi.item_name, SUM(soi.qty) AS total_qty, SUM(soi.amount) AS total_amount
        FROM `tabSales Order Item` soi
        INNER JOIN `tabSales Order` so ON so.name = soi.parent
        WHERE so.docstatus = 1 AND so.company = %s
        GROUP BY soi.item_code, soi.item_name
        ORDER BY total_qty DESC
        LIMIT 5
        """,
        (company,),
        as_dict=True,
    )
    channel_sales = frappe.db.sql(
        """
        SELECT COALESCE(custom_channel_penjualan, 'WhatsApp') AS channel,
               COUNT(*) AS order_count,
               COALESCE(SUM(grand_total), 0) AS revenue
        FROM `tabSales Order`
        WHERE docstatus < 2 AND company = %s
        GROUP BY custom_channel_penjualan
        ORDER BY revenue DESC
        """,
        (company,),
        as_dict=True,
    )
    segment_sales = frappe.db.sql(
        """
        SELECT COALESCE(c.custom_tipe_kemitraan, 'Retail') AS segment, COALESCE(SUM(so.grand_total), 0) AS revenue
        FROM `tabSales Order` so
        LEFT JOIN `tabCustomer` c ON c.name = so.customer
        WHERE so.docstatus < 2 AND so.company = %s
        GROUP BY c.custom_tipe_kemitraan
        """,
        (company,),
        as_dict=True,
    )
    custom_pipeline = frappe.db.sql(
        """
        SELECT COALESCE(custom_status_sampel, 'Pending Sample') AS stage, COUNT(*) AS count
        FROM `tabSales Order`
        WHERE docstatus < 2 AND company = %s AND custom_is_custom_order = 1
        GROUP BY custom_status_sampel
        """,
        (company,),
        as_dict=True,
    )
    kanban_orders = frappe.get_all(
        "Sales Order",
        filters={"company": company, "docstatus": ["<", 2], "custom_is_custom_order": 1},
        fields=[
            "name",
            "customer",
            "grand_total",
            "custom_status_sampel",
            "custom_dp_status",
            "custom_dp_paid_amount",
            "custom_customer_specifications",
            "custom_sample_approval",
        ],
        order_by="modified desc",
        limit_page_length=12,
    )
    recent_deliveries = frappe.get_all(
        "Delivery Note",
        filters={"company": company, "docstatus": ["<", 2]},
        fields=["name", "customer", "custom_ekspedisi", "custom_nomor_resi", "custom_ongkos_kirim_riil", "status"],
        order_by="creation desc",
        limit_page_length=8,
    )
    return {
        "total_sales": total_sales,
        "monthly_revenue": monthly_rev,
        "dp_verified_total": dp_verified,
        "custom_orders_active": custom_active,
        "best_sellers": best_sellers,
        "channel_sales": channel_sales,
        "segment_sales": segment_sales,
        "custom_pipeline": custom_pipeline,
        "kanban_orders": kanban_orders,
        "recent_deliveries": recent_deliveries,
    }


@whitelist()
def get_accounting_dashboard(*, user_roles: list[str] | None = None) -> dict:
    """Real-time Accounting & HPP KPIs — restricted strictly to Sabina Owner & Sabina Auditor."""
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

    company = _active_company()
    revenue = frappe.db.sql("SELECT COALESCE(SUM(grand_total), 0) FROM `tabSales Invoice` WHERE docstatus = 1 AND is_return = 0 AND company = %s", (company,))[0][0]
    receivables = frappe.db.sql("SELECT COALESCE(SUM(outstanding_amount), 0) FROM `tabSales Invoice` WHERE docstatus = 1 AND company = %s", (company,))[0][0]
    purchases = frappe.db.sql("SELECT COALESCE(SUM(grand_total), 0) FROM `tabPurchase Invoice` WHERE docstatus = 1 AND company = %s", (company,))[0][0]
    wages = frappe.db.sql("SELECT COALESCE(SUM(total_nominal_upah), 0) FROM `tabSabina Piecework Payout` WHERE docstatus = 1")[0][0]
    cash_in = frappe.db.sql("SELECT COALESCE(SUM(paid_amount), 0) FROM `tabPayment Entry` WHERE docstatus = 1 AND payment_type = 'Receive' AND company = %s", (company,))[0][0]
    cash_out = frappe.db.sql("SELECT COALESCE(SUM(paid_amount), 0) FROM `tabPayment Entry` WHERE docstatus = 1 AND payment_type = 'Pay' AND company = %s", (company,))[0][0]

    return summarize_financials(
        sales_revenue=float(revenue or 0),
        cogs_material=float(purchases or 0),
        piecework_wages=float(wages or 0),
        operating_expenses=0.0,
        cash_inflows=float(cash_in or 0),
        cash_outflows=float(cash_out or 0) + float(wages or 0),
        outstanding_receivables=float(receivables or 0),
    )

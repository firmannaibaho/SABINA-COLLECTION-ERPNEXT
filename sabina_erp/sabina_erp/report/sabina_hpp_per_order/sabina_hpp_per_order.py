"""Script Report: Sabina HPP Per Order (Real-time COGM & Gross Margin from ERPNext Work Orders)."""

from __future__ import annotations

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None

from sabina_erp.controllers.manufacturing import calculate_hpp


def get_columns():
    return [
        {"label": "Work Order", "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order", "width": 150},
        {"label": "Sales Order", "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 150},
        {"label": "Product", "fieldname": "production_item", "fieldtype": "Link", "options": "Item", "width": 160},
        {"label": "Qty", "fieldname": "produced_qty", "fieldtype": "Int", "width": 70},
        {"label": "Material Cost", "fieldname": "direct_material_cost", "fieldtype": "Currency", "width": 130},
        {"label": "Piecework Labor", "fieldname": "direct_piecework_labor", "fieldtype": "Currency", "width": 130},
        {"label": "Overhead", "fieldname": "overhead_cost", "fieldtype": "Currency", "width": 110},
        {"label": "Total HPP", "fieldname": "total_hpp", "fieldtype": "Currency", "width": 130},
        {"label": "HPP / Unit", "fieldname": "hpp_per_unit", "fieldtype": "Currency", "width": 120},
        {"label": "Revenue", "fieldname": "selling_revenue", "fieldtype": "Currency", "width": 130},
        {"label": "Gross Profit", "fieldname": "gross_profit", "fieldtype": "Currency", "width": 130},
        {"label": "Margin %", "fieldname": "gross_margin_pct", "fieldtype": "Percent", "width": 90},
    ]


def resolve_piecework_labor_cost(
    *,
    payout_labor: float = 0.0,
    stock_entry_labor: float = 0.0,
    produced_qty: int = 0,
    item_piecework_rate: float = 0.0,
) -> float:
    """
    Resolve direct piecework labor cost for a Work Order in priority order:
    1) Actual paid Sabina Piecework Payout Item total (submitted),
    2) Explicit Stock Entry (Manufacture) custom_upah_borongan_total,
    3) Estimated catalog piecework rate * produced_qty when payout not yet posted.
    """
    if float(payout_labor or 0) > 0:
        return round(float(payout_labor), 2)
    if float(stock_entry_labor or 0) > 0:
        return round(float(stock_entry_labor), 2)
    if int(produced_qty or 0) > 0 and float(item_piecework_rate or 0) > 0:
        return round(int(produced_qty) * float(item_piecework_rate), 2)
    return 0.0


def execute(filters=None):
    columns = get_columns()
    if not frappe or not getattr(frappe, "db", None):
        return columns, []

    company = "Sabina Collection" if frappe.db.exists("Company", "Sabina Collection") else (
        frappe.db.get_single_value("Global Defaults", "default_company") or "Sabina Collection"
    )
    work_orders = frappe.db.sql(
        """
        SELECT
            wo.name AS work_order,
            wo.sales_order,
            wo.production_item,
            wo.produced_qty AS produced_qty,
            COALESCE(se_agg.material_cost, 0) AS material_cost,
            COALESCE(se_agg.labor_cost, 0) AS stock_entry_labor,
            COALESCE(pw_agg.payout_labor, 0) AS payout_labor,
            COALESCE(it.custom_piecework_rate, 0) AS item_piecework_rate,
            COALESCE(so.grand_total, 0) AS selling_revenue
        FROM `tabWork Order` wo
        LEFT JOIN (
            SELECT
                work_order,
                SUM(total_outgoing_value) AS material_cost,
                SUM(custom_upah_borongan_total) AS labor_cost
            FROM `tabStock Entry`
            WHERE docstatus = 1 AND stock_entry_type = 'Manufacture'
            GROUP BY work_order
        ) se_agg ON se_agg.work_order = wo.name
        LEFT JOIN (
            SELECT
                pwi.work_order_ref AS work_order,
                SUM(pwi.total_upah) AS payout_labor
            FROM `tabSabina Piecework Payout Item` pwi
            INNER JOIN `tabSabina Piecework Payout` pw ON pw.name = pwi.parent
            WHERE pw.docstatus = 1 AND pwi.work_order_ref IS NOT NULL AND pwi.work_order_ref != ''
            GROUP BY pwi.work_order_ref
        ) pw_agg ON pw_agg.work_order = wo.name
        LEFT JOIN `tabItem` it
            ON it.name = wo.production_item
        LEFT JOIN `tabSales Order` so
            ON so.name = wo.sales_order
        WHERE wo.docstatus = 1 AND wo.company = %s AND wo.produced_qty > 0
        ORDER BY wo.creation DESC
        """,
        (company,),
        as_dict=True,
    )

    data = []
    for row in work_orders:
        produced_qty = int(float(row.produced_qty or 0))
        if produced_qty <= 0:
            continue
        labor_cost = resolve_piecework_labor_cost(
            payout_labor=float(row.payout_labor or 0),
            stock_entry_labor=float(row.stock_entry_labor or 0),
            produced_qty=produced_qty,
            item_piecework_rate=float(row.item_piecework_rate or 0),
        )
        hpp = calculate_hpp(
            direct_material_cost=float(row.material_cost or 0),
            direct_piecework_labor=labor_cost,
            produced_qty=produced_qty,
            selling_revenue=float(row.selling_revenue or 0) or None,
        )
        data.append(
            {
                "work_order": row.work_order,
                "sales_order": row.sales_order,
                "production_item": row.production_item,
                **hpp,
            }
        )
    return columns, data

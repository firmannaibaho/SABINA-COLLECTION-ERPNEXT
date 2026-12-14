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
            GREATEST(wo.produced_qty, 1) AS produced_qty,
            COALESCE(SUM(se.total_outgoing_value), 0) AS material_cost,
            COALESCE(SUM(se.custom_upah_borongan_total), 0) AS labor_cost,
            COALESCE(so.grand_total, 0) AS selling_revenue
        FROM `tabWork Order` wo
        LEFT JOIN `tabStock Entry` se
            ON se.work_order = wo.name AND se.docstatus = 1 AND se.stock_entry_type = 'Manufacture'
        LEFT JOIN `tabSales Order` so
            ON so.name = wo.sales_order
        WHERE wo.docstatus = 1 AND wo.company = %s
        GROUP BY wo.name
        ORDER BY wo.creation DESC
        """,
        (company,),
        as_dict=True,
    )

    data = []
    for row in work_orders:
        hpp = calculate_hpp(
            direct_material_cost=float(row.material_cost or 0),
            direct_piecework_labor=float(row.labor_cost or 0),
            produced_qty=int(row.produced_qty or 1),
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

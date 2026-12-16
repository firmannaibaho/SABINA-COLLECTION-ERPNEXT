"""Script Report: Sabina Reseller Receivables (Credit Limit & Outstanding Monitoring)."""

from __future__ import annotations

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None


def get_columns():
    return [
        {"label": "Reseller", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 180},
        {"label": "Credit Limit (IDR)", "fieldname": "credit_limit", "fieldtype": "Currency", "width": 150},
        {"label": "Outstanding (IDR)", "fieldname": "outstanding", "fieldtype": "Currency", "width": 150},
        {"label": "Available Credit", "fieldname": "available_credit", "fieldtype": "Currency", "width": 150},
        {"label": "Utilization %", "fieldname": "utilization_pct", "fieldtype": "Percent", "width": 110},
        {"label": "Open Invoices", "fieldname": "open_invoices", "fieldtype": "Int", "width": 110},
    ]


def execute(filters=None):
    columns = get_columns()
    if not frappe or not getattr(frappe, "db", None):
        return columns, []

    company = "Sabina Collection" if frappe.db.exists("Company", "Sabina Collection") else (
        frappe.db.get_single_value("Global Defaults", "default_company") or "Sabina Collection"
    )

    rows = frappe.db.sql(
        """
        SELECT
            c.name AS customer,
            COALESCE(c.custom_plafon_kredit, 0) AS credit_limit,
            COALESCE(SUM(si.outstanding_amount), 0) AS outstanding,
            COUNT(si.name) AS open_invoices
        FROM `tabCustomer` c
        LEFT JOIN `tabSales Invoice` si
            ON si.customer = c.name
            AND si.docstatus = 1
            AND si.company = %s
            AND si.outstanding_amount > 0
        WHERE c.custom_tipe_kemitraan = 'Reseller' AND c.disabled = 0
        GROUP BY c.name, c.custom_plafon_kredit
        ORDER BY outstanding DESC
        """,
        (company,),
        as_dict=True,
    )

    data = []
    for r in rows:
        limit = float(r.credit_limit or 0)
        out = float(r.outstanding or 0)
        data.append(
            {
                "customer": r.customer,
                "credit_limit": limit,
                "outstanding": out,
                "available_credit": max(0.0, limit - out),
                "utilization_pct": round((out / limit) * 100, 1) if limit > 0 else 0.0,
                "open_invoices": int(r.open_invoices or 0),
            }
        )
    return columns, data

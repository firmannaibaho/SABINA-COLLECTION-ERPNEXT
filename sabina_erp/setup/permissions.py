"""
Role-Based Access Control (RBAC) & Segregation of Duties (SoD) Permission Matrix
for SABINA ERP.
"""

from __future__ import annotations

try:
    import frappe
    from frappe.permissions import add_permission, update_permission_property
except ImportError:  # pragma: no cover
    frappe = None

# Declarative RBAC Matrix: DocType -> Role -> flags
# Ensures Segregation of Duties:
# - Sabina Owner: Full governance, approvals, financial statements, BOM/HPP, cancel/delete
# - Sabina Admin: Daily operational entry (CRM, Sales, Stock, Buying draft, Payments) — NO cancel on submitted financials, NO BOM/Profit-Loss governance
# - Sabina Lead Tailor: Production Work Orders, Job Cards, Waste recording — ZERO access to financial/pricing docs
# - Sabina Auditor: Strict Read-Only across operational & financial docs
PERMISSION_MATRIX: dict[str, dict[str, dict[str, int]]] = {
    "Customer": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 1, "export": 1, "report": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "delete": 0, "export": 0, "report": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0, "export": 0, "report": 1},
    },
    "Supplier": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Sales Order": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1, "delete": 0, "report": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0, "delete": 0, "report": 1},
    },
    "Purchase Order": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0, "delete": 0},
    },
    "Purchase Receipt": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
    },
    "Delivery Note": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
    },
    "BOM": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
    },
    "Work Order": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1, "report": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 1, "create": 0, "submit": 0, "cancel": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0, "report": 1},
    },
    "Stock Entry": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 1, "create": 1, "submit": 0, "cancel": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
    },
    "Stock Reconciliation": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 0, "cancel": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
    },
    "Sabina Piecework Payout": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1, "delete": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 0, "cancel": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0, "delete": 0},
    },
    "Sabina Sample Approval": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1, "delete": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 0, "cancel": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0, "delete": 0},
    },
    "Sales Invoice": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1, "report": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0, "report": 1},
    },
    "Payment Entry": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
    },
    "Journal Entry": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "submit": 1, "cancel": 1},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "submit": 0, "cancel": 0},
    },
    "Item": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 1},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Item Group": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Price List": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Warehouse": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Bin": {
        "Sabina Owner": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Employee": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Company": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 0, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Account": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Letter Head": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Address": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Lead Tailor": {"read": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Item Price": {
        "Sabina Owner": {"read": 1, "write": 1, "create": 1, "delete": 1, "select": 1},
        "Sabina Admin": {"read": 1, "write": 0, "create": 0, "delete": 0, "select": 1},
        "Sabina Auditor": {"read": 1, "write": 0, "create": 0, "delete": 0, "select": 1},
    },
    "Territory": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Customer Group": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Supplier Group": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
    "UOM": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Currency": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Cost Center": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Mode of Payment": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Contact": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
    },
    "Sales Taxes and Charges Template": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
    "Terms and Conditions": {
        "Sabina Owner": {"read": 1, "select": 1, "write": 1, "create": 1, "delete": 0},
        "Sabina Admin": {"read": 1, "select": 1, "write": 0, "create": 0, "delete": 0},
    },
}


OWNER_ONLY_PERMLEVEL1_DOCTYPES = ("Sales Order", "Purchase Order")


def apply_permissions():
    """Apply the declarative RBAC matrix to the active Frappe site."""
    if not frappe or not getattr(frappe, "db", None):
        return {"status": "skipped"}

    applied = 0
    for doctype, role_map in PERMISSION_MATRIX.items():
        if not frappe.db.exists("DocType", doctype):
            continue
        for role, perms in role_map.items():
            if not frappe.db.exists("Role", role):
                continue
            add_permission(doctype, role, 0)
            for ptype, value in perms.items():
                update_permission_property(doctype, role, 0, ptype, value)
            applied += 1

    # Protect Owner-only approval fields (permlevel 1) from Admin tampering
    for doctype in OWNER_ONLY_PERMLEVEL1_DOCTYPES:
        if not frappe.db.exists("DocType", doctype):
            continue
        if frappe.db.exists("Role", "Sabina Owner"):
            add_permission(doctype, "Sabina Owner", 1)
            update_permission_property(doctype, "Sabina Owner", 1, "read", 1)
            update_permission_property(doctype, "Sabina Owner", 1, "write", 1)
            applied += 1
        if frappe.db.exists("Role", "Sabina Admin"):
            add_permission(doctype, "Sabina Admin", 1)
            update_permission_property(doctype, "Sabina Admin", 1, "read", 1)
            update_permission_property(doctype, "Sabina Admin", 1, "write", 0)
            applied += 1

    frappe.db.commit()
    return {"status": "ok", "rules_applied": applied}

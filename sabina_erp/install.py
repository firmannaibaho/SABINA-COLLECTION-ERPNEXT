"""Installation and migration bootstrap hooks for SABINA ERP."""

from __future__ import annotations

try:
    import frappe
except ImportError:  # pragma: no cover - allows offline unit testing outside bench
    frappe = None


KEEP_WORKSPACES = {
    "Sabina ERP",
    "Selling",
    "Buying",
    "Stock",
    "Manufacturing",
    "Accounting",
}


def after_install():
    """Run initial SABINA ERP setup after `bench install-app sabina_erp`."""
    _log("Running SABINA ERP after_install hook...")
    setup_branding()
    from sabina_erp.setup.master_data import seed_all
    from sabina_erp.setup.permissions import apply_permissions

    seed_all()
    apply_permissions()
    cleanup_unused_workspaces()
    _log("SABINA ERP after_install completed.")


def after_migrate():
    """Ensure SABINA ERP configuration stays synchronized after `bench migrate`."""
    _log("Running SABINA ERP after_migrate hook...")
    setup_branding()
    from sabina_erp.setup.permissions import apply_permissions

    apply_permissions()
    cleanup_unused_workspaces()
    _log("SABINA ERP after_migrate completed.")


def cleanup_unused_workspaces():
    """Hide unused ERPNext built-in workspaces so sidebar stays clean and focused on Sabina ERP."""
    if not frappe or not getattr(frappe, "db", None):
        return {"status": "skipped"}

    hidden = []
    for ws in frappe.get_all("Workspace", filters={"public": 1}, fields=["name", "is_hidden"]):
        if ws["name"] not in KEEP_WORKSPACES and not ws["is_hidden"]:
            frappe.db.set_value("Workspace", ws["name"], "is_hidden", 1, update_modified=False)
            hidden.append(ws["name"])
        elif ws["name"] in KEEP_WORKSPACES and ws["is_hidden"]:
            frappe.db.set_value("Workspace", ws["name"], "is_hidden", 0, update_modified=False)

    # Place Sabina ERP at the very top of the sidebar
    if frappe.db.exists("Workspace", "Sabina ERP"):
        frappe.db.set_value("Workspace", "Sabina ERP", "sequence_id", 1, update_modified=False)

    # Set default landing workspace for operational users to Sabina ERP
    for email in ("owner@sabinacollection.id", "admin@sabinacollection.id"):
        if frappe.db.exists("User", email):
            frappe.db.set_value("User", email, "default_workspace", "Sabina ERP", update_modified=False)

    frappe.db.commit()
    return {"status": "ok", "hidden_count": len(hidden), "hidden": hidden}


def setup_branding():
    """Configure Navbar and Website branding for SABINA ERP."""
    if not frappe or not getattr(frappe, "db", None):
        return

    if frappe.db.exists("DocType", "Navbar Settings"):
        frappe.db.set_single_value("Navbar Settings", "app_logo", "/assets/sabina_erp/images/sabina_logo.svg")

    if frappe.db.exists("DocType", "Website Settings"):
        frappe.db.set_single_value("Website Settings", "app_name", "SABINA ERP")


def _log(message: str):
    if frappe and hasattr(frappe, "logger"):
        frappe.logger("sabina_erp").info(message)

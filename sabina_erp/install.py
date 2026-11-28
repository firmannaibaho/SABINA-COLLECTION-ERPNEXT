"""Installation and migration bootstrap hooks for SABINA ERP."""

from __future__ import annotations

try:
    import frappe
except ImportError:  # pragma: no cover - allows offline unit testing outside bench
    frappe = None


def after_install():
    """Run initial SABINA ERP setup after `bench install-app sabina_erp`."""
    _log("Running SABINA ERP after_install hook...")
    setup_branding()
    from sabina_erp.setup.master_data import seed_all
    from sabina_erp.setup.permissions import apply_permissions

    seed_all()
    apply_permissions()
    _log("SABINA ERP after_install completed.")


def after_migrate():
    """Ensure SABINA ERP configuration stays synchronized after `bench migrate`."""
    _log("Running SABINA ERP after_migrate hook...")
    setup_branding()
    from sabina_erp.setup.permissions import apply_permissions

    apply_permissions()
    _log("SABINA ERP after_migrate completed.")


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

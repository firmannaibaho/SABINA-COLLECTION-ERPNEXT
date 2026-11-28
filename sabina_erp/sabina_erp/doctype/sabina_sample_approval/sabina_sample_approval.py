"""
Controller for Sabina Sample Approval (Sales Innovation: Interactive Make-to-Order ACC Portal).
Enforces Owner-only final ACC authorization and syncs status back to Sales Order.
"""

from __future__ import annotations

try:
    import frappe
    from frappe.model.document import Document
    from frappe.utils import now_datetime
except ImportError:  # pragma: no cover
    frappe = None

    class Document:  # type: ignore
        pass

    def now_datetime():
        return "2026-11-29 00:00:00"

from sabina_erp.controllers.crm import SabinaValidationError
from sabina_erp.controllers.sales import is_owner


def _throw(message: str):
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(message)
    raise SabinaValidationError(message)


def validate_sample_approval_doc(doc, *, user_roles: list[str] | None = None):
    """Validate Sample Approval transitions and Segregation of Duties."""
    if not getattr(doc, "sales_order_ref", None):
        _throw("Referensi Sales Order wajib diisi.")

    status = getattr(doc, "status_persetujuan", "Pending Sample")
    if status == "Sample Sent" and not getattr(doc, "ekspedisi_sampel", None):
        _throw("Ekspedisi Sampel wajib dipilih ketika status adalah 'Sample Sent'.")

    if status == "Sample Approved" and not is_owner(user_roles):
        _throw(
            "Hanya Sabina Owner yang berwenang menetapkan status 'Sample Approved' (ACC) "
            "untuk membuka gerbang produksi massal."
        )


class SabinaSampleApproval(Document):
    def validate(self):
        validate_sample_approval_doc(self)

    def before_submit(self):
        if getattr(self, "status_persetujuan", None) != "Sample Approved":
            _throw("Dokumen Sample Approval hanya dapat disubmit apabila statusnya 'Sample Approved'.")
        validate_sample_approval_doc(self)
        if frappe and getattr(frappe, "session", None):
            self.disetujui_oleh = frappe.session.user
        self.tanggal_disetujui = now_datetime()

    def on_submit(self):
        self._sync_to_sales_order("Sample Approved")

    def on_update(self):
        if getattr(self, "docstatus", 0) == 0:
            self._sync_to_sales_order(getattr(self, "status_persetujuan", "Pending Sample"))

    def on_cancel(self):
        self._sync_to_sales_order("Rejected")

    def _sync_to_sales_order(self, status: str):
        if frappe and getattr(frappe, "db", None) and getattr(self, "sales_order_ref", None):
            frappe.db.set_value(
                "Sales Order",
                self.sales_order_ref,
                {
                    "custom_sample_approval": self.name,
                    "custom_status_sampel": status,
                },
            )

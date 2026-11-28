"""Controller for Sabina Production Waste Entry."""

from __future__ import annotations

try:
    import frappe
    from frappe.model.document import Document
except ImportError:  # pragma: no cover
    frappe = None

    class Document:  # type: ignore
        pass

from sabina_erp.controllers.crm import SabinaValidationError


def validate_waste_entry(doc):
    qty = float(getattr(doc, "kuantitas_limbah", 0) or 0)
    if qty <= 0:
        msg = "Kuantitas limbah produksi harus lebih besar dari 0."
        if frappe and hasattr(frappe, "throw"):
            frappe.throw(msg)
        raise SabinaValidationError(msg)


class SabinaProductionWasteEntry(Document):
    def validate(self):
        validate_waste_entry(self)

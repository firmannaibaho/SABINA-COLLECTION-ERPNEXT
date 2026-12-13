"""
Controller for Sabina Piecework Payout (HRM Innovation: Instant Cash Voucher Generator).
Calculates piecework tailor wages, enforces QC-before-cash Segregation of Duties,
and posts Cash Journal Entry on submit.
"""

from __future__ import annotations

try:
    import frappe
    from frappe.model.document import Document
except ImportError:  # pragma: no cover
    frappe = None

    class Document:  # type: ignore
        pass

from sabina_erp.controllers.crm import SabinaValidationError


def _throw(message: str):
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(message)
    raise SabinaValidationError(message)


def compute_piecework_totals(doc):
    """Validate child rows and compute total completed units and IDR piecework wage."""
    rows = getattr(doc, "rincian_pengerjaan", []) or []
    if not rows:
        _throw("Rincian pengerjaan penjahit tidak boleh kosong.")

    total_qty = 0
    total_upah = 0.0
    for row in rows:
        qty = int(getattr(row, "qty_selesai", 0) or 0)
        rate = float(getattr(row, "tarif_upah_per_unit", 0) or 0)
        if qty <= 0:
            _throw(f"Qty selesai untuk '{getattr(row, 'item_tas', '')}' harus lebih besar dari 0.")
        if rate <= 0:
            _throw(f"Tarif upah per unit untuk '{getattr(row, 'item_tas', '')}' harus lebih besar dari 0.")
        row.total_upah = round(qty * rate, 2)
        total_qty += qty
        total_upah += row.total_upah

    doc.total_qty_selesai = total_qty
    doc.total_nominal_upah = round(total_upah, 2)
    return doc.total_qty_selesai, doc.total_nominal_upah


def validate_qc_before_payout(doc):
    """HRM Internal Control (SoD): Physical QC verification is mandatory before cash payout."""
    if not getattr(doc, "qc_verified_by", None):
        _throw(
            "Verifikasi QC (qc_verified_by) wajib diisi oleh Lead Tailor atau Sabina Owner "
            "sebelum pencairan kas upah borongan dapat disubmit."
        )


class SabinaPieceworkPayout(Document):
    def validate(self):
        compute_piecework_totals(self)
        if getattr(self, "periode_mulai", None) and getattr(self, "periode_selesai", None):
            if str(self.periode_selesai) < str(self.periode_mulai):
                _throw("Periode Selesai tidak boleh lebih awal dari Periode Mulai.")

    def before_submit(self):
        validate_qc_before_payout(self)

    def on_submit(self):
        self.status_pembayaran = "Dibayar"
        if frappe and getattr(frappe, "db", None):
            je_name = _post_piecework_journal_entry(self)
            if je_name:
                self.db_set("journal_entry_ref", je_name)
                self.db_set("status_pembayaran", "Dibayar")

    def on_cancel(self):
        self.status_pembayaran = "Dibatalkan"


def _post_piecework_journal_entry(doc) -> str | None:
    """Create balanced double-entry Journal Entry for cash piecework wage payout."""
    company = frappe.db.get_single_value("Global Defaults", "default_company")
    if not company:
        return None
    currency = frappe.db.get_value("Company", company, "default_currency") or "IDR"
    expense_acc = frappe.db.get_value("Account", {"account_name": ["like", "%Upah Borongan%"], "company": company})
    cash_acc = (
        frappe.db.get_value(
            "Account",
            {"account_type": "Cash", "company": company, "is_group": 0, "account_currency": currency},
        )
        or frappe.db.get_value("Account", {"account_type": "Cash", "company": company, "is_group": 0})
    )
    if not expense_acc or not cash_acc:
        return None

    je = frappe.get_doc(
        {
            "doctype": "Journal Entry",
            "voucher_type": "Cash Entry",
            "posting_date": doc.tanggal_pembayaran,
            "company": company,
            "user_remark": f"Pembayaran Upah Borongan {doc.name} - Penjahit {doc.penjahit}",
            "accounts": [
                {"account": expense_acc, "debit_in_account_currency": doc.total_nominal_upah},
                {"account": cash_acc, "credit_in_account_currency": doc.total_nominal_upah},
            ],
        }
    )
    je.insert(ignore_permissions=True)
    je.submit()
    return je.name

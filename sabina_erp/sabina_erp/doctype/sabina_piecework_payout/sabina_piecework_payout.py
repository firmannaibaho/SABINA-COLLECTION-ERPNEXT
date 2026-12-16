"""
Controller for Sabina Piecework Payout (HRM Innovation: Instant Cash Voucher Generator).
Calculates piecework tailor wages, enforces QC-before-cash Segregation of Duties,
and posts Cash Journal Entry on submit.
"""

from __future__ import annotations

try:
    import frappe
    from frappe.model.document import Document
    whitelist = frappe.whitelist
except ImportError:  # pragma: no cover
    frappe = None

    class Document:  # type: ignore
        pass

    def whitelist(*args, **kwargs):
        def decorator(fn):
            return fn
        return decorator

from sabina_erp.controllers.crm import SabinaValidationError

DEFAULT_PIECEWORK_RATE = 30000.0


def _throw(message: str):
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(message)
    raise SabinaValidationError(message)


def build_unpaid_payout_rows(
    work_orders: list[dict],
    already_paid_wos: set[str] | None = None,
    default_rate: float = DEFAULT_PIECEWORK_RATE,
) -> list[dict]:
    """Build auto-filled payout item rows from completed Work Orders, excluding already-paid WOs."""
    paid = set(already_paid_wos or ())
    rows: list[dict] = []
    for wo in work_orders or []:
        wo_name = wo.get("name") or wo.get("work_order_ref")
        if not wo_name or wo_name in paid:
            continue
        qty = int(float(wo.get("produced_qty") or 0))
        if qty <= 0:
            continue
        rate = float(wo.get("piecework_rate") or wo.get("custom_piecework_rate") or 0)
        if rate <= 0:
            rate = float(default_rate)
        rows.append(
            {
                "work_order_ref": wo_name,
                "item_tas": wo.get("production_item") or wo.get("item_tas") or "",
                "qty_selesai": qty,
                "tarif_upah_per_unit": round(rate, 2),
                "total_upah": round(qty * rate, 2),
            }
        )
    return rows


def validate_no_duplicate_paid_work_orders(doc, already_paid_wos: set[str] | None = None):
    """Prevent paying the same Work Order twice across submitted Piecework Payouts."""
    paid = set(already_paid_wos or ())
    seen_in_doc: set[str] = set()
    for row in getattr(doc, "rincian_pengerjaan", []) or []:
        wo_ref = getattr(row, "work_order_ref", None)
        if not wo_ref:
            continue
        if wo_ref in seen_in_doc:
            _throw(f"Work Order '{wo_ref}' terduplikasi di dalam rincian pengerjaan yang sama.")
        seen_in_doc.add(wo_ref)
        if wo_ref in paid:
            _throw(
                f"Work Order '{wo_ref}' sudah pernah dibayarkan pada slip upah borongan lain (anti-bayar dobel)."
            )


def _get_paid_work_order_set(exclude_payout: str | None = None) -> set[str]:
    if not (frappe and getattr(frappe, "db", None)):
        return set()
    params: list = []
    extra = ""
    if exclude_payout:
        extra = " AND p.name != %s"
        params.append(exclude_payout)
    rows = frappe.db.sql(
        f"""
        SELECT DISTINCT i.work_order_ref
        FROM `tabSabina Piecework Payout Item` i
        INNER JOIN `tabSabina Piecework Payout` p ON p.name = i.parent
        WHERE p.docstatus = 1 AND i.work_order_ref IS NOT NULL AND i.work_order_ref != ''{extra}
        """,
        tuple(params),
    )
    return {r[0] for r in rows}


@whitelist()
def get_unpaid_completed_work_orders(
    penjahit: str,
    periode_mulai: str | None = None,
    periode_selesai: str | None = None,
    exclude_payout: str | None = None,
) -> list[dict]:
    """Fetch completed Work Orders for a freelance tailor that have not yet been paid."""
    if not penjahit or not (frappe and getattr(frappe, "db", None)):
        return []

    conditions = [
        "wo.docstatus = 1",
        "wo.custom_penjahit_utama = %s",
        "wo.produced_qty > 0",
    ]
    params: list = [penjahit]

    if frappe.db.exists("Company", "Sabina Collection"):
        conditions.append("wo.company = %s")
        params.append("Sabina Collection")
    if periode_mulai:
        conditions.append("DATE(COALESCE(wo.actual_end_date, wo.modified)) >= %s")
        params.append(periode_mulai)
    if periode_selesai:
        conditions.append("DATE(COALESCE(wo.actual_end_date, wo.modified)) <= %s")
        params.append(periode_selesai)

    work_orders = frappe.db.sql(
        f"""
        SELECT
            wo.name,
            wo.production_item,
            wo.produced_qty,
            COALESCE(it.custom_piecework_rate, 0) AS custom_piecework_rate
        FROM `tabWork Order` wo
        LEFT JOIN `tabItem` it ON it.name = wo.production_item
        WHERE {' AND '.join(conditions)}
        ORDER BY wo.creation ASC
        """,
        tuple(params),
        as_dict=True,
    )
    paid_set = _get_paid_work_order_set(exclude_payout=exclude_payout)
    return build_unpaid_payout_rows(work_orders, already_paid_wos=paid_set)


@whitelist()
def get_work_order_piecework_detail(work_order: str) -> dict:
    """Return item, produced qty, and piecework rate when a user manually picks a Work Order row."""
    if not work_order or not (frappe and getattr(frappe, "db", None)):
        return {}
    wo = frappe.db.get_value(
        "Work Order",
        work_order,
        ["production_item", "produced_qty", "qty"],
        as_dict=True,
    )
    if not wo:
        return {}
    rate = float(frappe.db.get_value("Item", wo.production_item, "custom_piecework_rate") or 0) or DEFAULT_PIECEWORK_RATE
    qty = int(float(wo.produced_qty or wo.qty or 0))
    return {
        "item_tas": wo.production_item,
        "qty_selesai": qty,
        "tarif_upah_per_unit": round(rate, 2),
        "total_upah": round(qty * rate, 2),
    }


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
        if frappe and getattr(frappe, "db", None):
            paid_set = _get_paid_work_order_set(exclude_payout=getattr(self, "name", None))
            validate_no_duplicate_paid_work_orders(self, already_paid_wos=paid_set)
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
        if frappe and getattr(frappe, "db", None):
            self.db_set("status_pembayaran", "Dibatalkan")
            je_ref = getattr(self, "journal_entry_ref", None)
            if je_ref and frappe.db.exists("Journal Entry", je_ref):
                je_doc = frappe.get_doc("Journal Entry", je_ref)
                if getattr(je_doc, "docstatus", 0) == 1:
                    je_doc.flags.ignore_permissions = True
                    je_doc.cancel()


def resolve_payout_voucher_and_account_type(metode_pembayaran: str | None) -> tuple[str, str]:
    """Map payout payment method to ERPNext Journal Entry voucher_type and Account account_type."""
    if "bank" in (metode_pembayaran or "").lower():
        return ("Bank Entry", "Bank")
    return ("Cash Entry", "Cash")


def _post_piecework_journal_entry(doc) -> str | None:
    """Create balanced double-entry Journal Entry for cash or bank piecework wage payout."""
    company = frappe.db.get_single_value("Global Defaults", "default_company")
    if not company:
        return None
    currency = frappe.db.get_value("Company", company, "default_currency") or "IDR"
    expense_acc = frappe.db.get_value("Account", {"account_name": ["like", "%Upah Borongan%"], "company": company})

    voucher_type, target_acc_type = resolve_payout_voucher_and_account_type(getattr(doc, "metode_pembayaran", None))
    pay_acc = (
        frappe.db.get_value(
            "Account",
            {"account_type": target_acc_type, "company": company, "is_group": 0, "account_currency": currency},
        )
        or frappe.db.get_value("Account", {"account_type": target_acc_type, "company": company, "is_group": 0})
    )
    if not pay_acc and target_acc_type != "Cash":
        voucher_type = "Cash Entry"
        pay_acc = (
            frappe.db.get_value(
                "Account",
                {"account_type": "Cash", "company": company, "is_group": 0, "account_currency": currency},
            )
            or frappe.db.get_value("Account", {"account_type": "Cash", "company": company, "is_group": 0})
        )
    if not expense_acc or not pay_acc:
        return None

    je = frappe.get_doc(
        {
            "doctype": "Journal Entry",
            "voucher_type": voucher_type,
            "posting_date": doc.tanggal_pembayaran,
            "company": company,
            "user_remark": f"Pembayaran Upah Borongan {doc.name} - Penjahit {doc.penjahit}",
            "accounts": [
                {"account": expense_acc, "debit_in_account_currency": doc.total_nominal_upah},
                {"account": pay_acc, "credit_in_account_currency": doc.total_nominal_upah},
            ],
        }
    )
    je.insert(ignore_permissions=True)
    je.submit()
    return je.name

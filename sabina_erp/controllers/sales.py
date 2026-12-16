"""
Marketing & Sales Controller for SABINA ERP.
Enforces multi-channel tracking, discount Segregation of Duties, reseller credit limits,
custom order DP & Sample ACC initialization, Delivery Note AWB validation, and Return governance.
"""

from __future__ import annotations

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None

from sabina_erp.controllers.crm import SabinaValidationError

ADMIN_MAX_DISCOUNT_PCT = 10.0
OWNER_MAX_PROMO_DISCOUNT_PCT = 25.0
CUSTOM_ORDER_MIN_DP_RATIO = 0.30
EXPEDITION_REQUIRING_AWB = {"Lion Parcel", "Kargo Darat/Udara", "Kurir Lokal Medan"}


def _throw(message: str):
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(message)
    raise SabinaValidationError(message)


def _current_user_roles(user_roles: list[str] | None = None) -> set[str]:
    if user_roles is not None:
        return set(user_roles)
    if frappe and hasattr(frappe, "get_roles"):
        return set(frappe.get_roles())
    return set()


def is_owner(user_roles: list[str] | None = None) -> bool:
    roles = _current_user_roles(user_roles)
    return bool(roles.intersection({"Sabina Owner", "System Manager", "Administrator"}))


def _is_unauthorized_owner_approval_change(doc, owner_actor: bool, previous_owner_approved: int | None = None) -> bool:
    """Return True if a non-Owner attempts to newly set custom_owner_approved = 1."""
    if owner_actor or not bool(getattr(doc, "custom_owner_approved", 0)):
        return False
    if previous_owner_approved is not None:
        return not bool(previous_owner_approved)
    if hasattr(doc, "get_doc_before_save"):
        prev = doc.get_doc_before_save()
        if prev is None:
            return True
        return not bool(getattr(prev, "custom_owner_approved", 0))
    return False


def _compute_effective_discount_pct(doc) -> float:
    """Compute highest effective discount % across header %, flat discount amount, and line items."""
    candidates = [float(getattr(doc, "additional_discount_percentage", 0) or 0)]

    for row in getattr(doc, "items", []) or []:
        candidates.append(float(getattr(row, "discount_percentage", 0) or 0))

    discount_amount = float(getattr(doc, "discount_amount", 0) or 0)
    if discount_amount > 0:
        base_total = float(getattr(doc, "total", 0) or 0) or float(getattr(doc, "net_total", 0) or 0)
        if base_total <= 0:
            base_total = float(getattr(doc, "grand_total", 0) or 0) + discount_amount
        if base_total > 0:
            candidates.append((discount_amount / base_total) * 100.0)

    return max(candidates)


def validate_sales_order(
    doc,
    method=None,
    *,
    user_roles: list[str] | None = None,
    outstanding_receivable: float | None = None,
    customer_credit_limit: float | None = None,
    customer_tipe: str | None = None,
    previous_owner_approved: int | None = None,
):
    """Server-side validation hook for Sales Order."""
    # 1. Multi-channel enforcement
    if not getattr(doc, "custom_channel_penjualan", None):
        _throw("Channel Penjualan (WhatsApp, Instagram, Facebook, Offline Workshop, atau Marketplace) wajib diisi.")

    # 2. Positive quantity & rate validation
    items = getattr(doc, "items", []) or []
    for row in items:
        if float(getattr(row, "qty", 0) or 0) <= 0:
            _throw(f"Kuantitas item '{getattr(row, 'item_code', '')}' harus lebih besar dari 0.")
        if float(getattr(row, "rate", 0) or 0) < 0:
            _throw(f"Harga satuan item '{getattr(row, 'item_code', '')}' tidak boleh negatif.")

    # 3. Discount Ceiling & Segregation of Duties
    owner_actor = is_owner(user_roles)
    if _is_unauthorized_owner_approval_change(doc, owner_actor, previous_owner_approved):
        _throw(
            "Hanya Sabina Owner yang berwenang mengaktifkan 'Owner Approved' (Segregation of Duties)."
        )

    discount_pct = _compute_effective_discount_pct(doc)
    owner_approved = bool(getattr(doc, "custom_owner_approved", 0))

    if discount_pct > ADMIN_MAX_DISCOUNT_PCT and not (owner_approved or owner_actor):
        _throw(
            f"Diskon {discount_pct:.1f}% melebihi batas kewenangan Admin ({ADMIN_MAX_DISCOUNT_PCT:.0f}%). "
            "Diperlukan persetujuan Sabina Owner (Override Approval)."
        )
    if discount_pct > OWNER_MAX_PROMO_DISCOUNT_PCT and not owner_actor:
        _throw(
            f"Diskon di atas {OWNER_MAX_PROMO_DISCOUNT_PCT:.0f}% hanya dapat disubmit langsung oleh Sabina Owner."
        )

    # 4. Reseller Credit Limit Enforcement
    grand_total = float(getattr(doc, "grand_total", 0) or 0)
    if customer_tipe is None and frappe and getattr(frappe, "db", None) and getattr(doc, "customer", None):
        cust_info = frappe.db.get_value(
            "Customer",
            doc.customer,
            ["custom_tipe_kemitraan", "custom_plafon_kredit"],
            as_dict=True,
        ) or {}
        customer_tipe = cust_info.get("custom_tipe_kemitraan")
        customer_credit_limit = float(cust_info.get("custom_plafon_kredit") or 0)

    if customer_tipe == "Reseller" and customer_credit_limit and customer_credit_limit > 0:
        if outstanding_receivable is None:
            outstanding_receivable = _get_customer_outstanding(getattr(doc, "customer", None))
        projected = float(outstanding_receivable or 0) + grand_total
        if projected > customer_credit_limit and not (owner_approved or owner_actor):
            _throw(
                f"Plafon kredit Reseller terlampaui (Piutang berjalan + Pesanan ini = Rp {projected:,.0f} "
                f"> Plafon Rp {customer_credit_limit:,.0f}). Diperlukan override dari Sabina Owner."
            )

    # 5. Custom Order / B2B Initialization (Sample ACC & 30% DP target)
    if getattr(doc, "custom_is_custom_order", 0):
        if not (getattr(doc, "custom_customer_specifications", "") or "").strip():
            _throw("Pesanan Custom / B2B wajib mencantumkan Spesifikasi Custom Pelanggan.")
        if not getattr(doc, "custom_status_sampel", None) or doc.custom_status_sampel == "Not Required":
            doc.custom_status_sampel = "Pending Sample"
        min_dp = round(grand_total * CUSTOM_ORDER_MIN_DP_RATIO, 2)
        if float(getattr(doc, "custom_nominal_dp", 0) or 0) < min_dp and grand_total > 0:
            doc.custom_nominal_dp = min_dp
    else:
        doc.custom_status_sampel = "Not Required"

    # 6. Update DP status
    sync_dp_status(doc)


def sync_dp_status(doc):
    """Synchronize DP status based on verified paid amount vs target DP and grand total."""
    grand_total = float(getattr(doc, "grand_total", 0) or 0)
    target_dp = float(getattr(doc, "custom_nominal_dp", 0) or 0)
    paid = float(getattr(doc, "custom_dp_paid_amount", 0) or 0)

    if grand_total > 0 and paid >= grand_total:
        doc.custom_dp_status = "Paid in Full"
    elif target_dp > 0 and paid >= target_dp:
        doc.custom_dp_status = "DP Verified"
    elif paid > 0:
        doc.custom_dp_status = "Partial DP"
    else:
        doc.custom_dp_status = "Unpaid"


def validate_delivery_note(
    doc,
    method=None,
    *,
    existing_awb_doc: str | None = None,
    user_roles: list[str] | None = None,
):
    """Server-side validation hook for Delivery Note (Lion Parcel / Cargo AWB & Return SoD)."""
    if getattr(doc, "is_return", 0) and not is_owner(user_roles):
        _throw(
            "Pengajuan Retur Pengiriman (Delivery Note Return) hanya dapat disetujui oleh Sabina Owner "
            "(Segregation of Duties)."
        )

    ekspedisi = getattr(doc, "custom_ekspedisi", None)
    resi = (getattr(doc, "custom_nomor_resi", "") or "").strip().upper()
    doc.custom_nomor_resi = resi

    ongkir = float(getattr(doc, "custom_ongkos_kirim_riil", 0) or 0)
    if ongkir < 0:
        _throw("Ongkos kirim riil tidak boleh bernilai negatif.")

    if ekspedisi in EXPEDITION_REQUIRING_AWB and not resi:
        _throw(f"Nomor Resi (AWB) wajib diisi untuk pengiriman menggunakan '{ekspedisi}'.")

    if resi:
        duplicate = existing_awb_doc
        if duplicate is None and frappe and getattr(frappe, "db", None):
            duplicate = frappe.db.get_value(
                "Delivery Note",
                {
                    "custom_nomor_resi": resi,
                    "docstatus": ["!=", 2],
                    "name": ["!=", getattr(doc, "name", "")],
                },
                "name",
            )
        if duplicate:
            _throw(f"Nomor Resi '{resi}' sudah digunakan pada Delivery Note '{duplicate}'.")


def validate_sales_return(doc, method=None, *, user_roles: list[str] | None = None):
    """Enforce Owner authorization for Sales Return / Credit Note."""
    if getattr(doc, "is_return", 0) and not is_owner(user_roles):
        _throw(
            "Pengajuan Retur Penjualan / Credit Note hanya dapat disetujui dan disubmit oleh Sabina Owner "
            "(Segregation of Duties)."
        )


def _get_customer_outstanding(customer: str | None) -> float:
    if not customer or not frappe or not getattr(frappe, "db", None):
        return 0.0
    result = frappe.db.sql(
        """
        SELECT COALESCE(SUM(outstanding_amount), 0)
        FROM `tabSales Invoice`
        WHERE customer = %s AND docstatus = 1
        """,
        (customer,),
    )
    return float(result[0][0]) if result else 0.0

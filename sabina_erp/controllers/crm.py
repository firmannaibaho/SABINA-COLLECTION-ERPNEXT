"""
CRM Controller for SABINA ERP.
Handles customer segmentation, phone normalization, anti-duplication,
automatic Price List mapping, and the Ulos Heritage B2B Seminar Radar.
"""

from __future__ import annotations

import re

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None

PARTNERSHIP_PRICE_LIST_MAP = {
    "Retail": "Standard Selling (Retail)",
    "Reseller": "Reseller Price List",
    "Dropshipper": "Dropshipper Price List",
    "Instansi B2B": "B2B Instansi Price List",
}

DEFAULT_RESELLER_CREDIT_LIMIT = 2_000_000.0


class SabinaValidationError(Exception):
    """Raised when a SABINA ERP business rule is violated."""


def _throw(message: str):
    if frappe and hasattr(frappe, "throw"):
        frappe.throw(message)
    raise SabinaValidationError(message)


def normalize_indonesian_phone(phone: str | None) -> str:
    """Normalize Indonesian mobile numbers to +62 format to prevent duplicates."""
    if not phone:
        return ""
    digits = re.sub(r"[^\d+]", "", str(phone).strip())
    if digits.startswith("08"):
        return "+62" + digits[1:]
    if digits.startswith("628"):
        return "+" + digits
    return digits


def resolve_price_list_for_partnership(tipe_kemitraan: str | None) -> str:
    return PARTNERSHIP_PRICE_LIST_MAP.get(tipe_kemitraan or "Retail", "Standard Selling (Retail)")


def validate_customer(doc, method=None):
    """Server-side validation hook for Customer DocType."""
    tipe = getattr(doc, "custom_tipe_kemitraan", None) or "Retail"
    doc.custom_tipe_kemitraan = tipe

    # Auto-align Customer Group & Default Price List
    if hasattr(doc, "customer_group") and not getattr(doc, "customer_group", None):
        doc.customer_group = tipe
    doc.default_price_list = resolve_price_list_for_partnership(tipe)

    # Set default credit limit for new Resellers
    plafon = float(getattr(doc, "custom_plafon_kredit", 0) or 0)
    if tipe == "Reseller" and plafon <= 0:
        doc.custom_plafon_kredit = DEFAULT_RESELLER_CREDIT_LIMIT
    elif plafon < 0:
        _throw("Plafon kredit pelanggan tidak boleh bernilai negatif.")

    # Normalize mobile number and check duplicates
    mobile = getattr(doc, "mobile_no", None)
    if mobile:
        normalized = normalize_indonesian_phone(mobile)
        doc.mobile_no = normalized
        if frappe and getattr(frappe, "db", None):
            existing = frappe.db.get_value(
                "Customer",
                {"mobile_no": normalized, "name": ["!=", getattr(doc, "name", "")]},
                "name",
            )
            if existing:
                _throw(
                    f"Nomor telepon {normalized} sudah terdaftar pada pelanggan '{existing}'. "
                    "Gunakan data pelanggan yang sudah ada untuk mencegah duplikasi."
                )


def get_b2b_seminar_reorder_radar(target_month: str) -> list[dict]:
    """
    CRM Innovation: Ulos Heritage Customer Profiler & B2B Seminar Radar.
    Returns B2B/Instansi clients whose annual seminar/souvenir cycle falls in `target_month`.
    """
    if not frappe or not getattr(frappe, "db", None):
        return []
    return frappe.get_all(
        "Customer",
        filters={
            "custom_tipe_kemitraan": "Instansi B2B",
            "custom_b2b_seminar_month": target_month,
            "disabled": 0,
        },
        fields=["name", "customer_name", "custom_preferred_ulos", "custom_b2b_seminar_month", "mobile_no"],
        order_by="customer_name asc",
    )

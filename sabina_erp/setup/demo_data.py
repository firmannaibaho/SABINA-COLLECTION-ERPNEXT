"""
Idempotent Demo & Realistic Operational Data Seeder for SABINA ERP.
Populates real ERPNext records that match the Bab IV Figma screens so the
live Executive Dashboard at `/app/sabina-dashboard` displays authentic
Sabina Collection Medan transactions immediately after Setup Wizard completion.

Run inside Docker / Bench:
    bench --site sabina.localhost execute sabina_erp.setup.demo_data.seed_demo_transactions
"""

from __future__ import annotations

try:
    import frappe
    from frappe.utils import add_days, today
except ImportError:  # pragma: no cover
    frappe = None

    def today():
        return "2026-11-30"

    def add_days(date_str, days):
        return date_str

from sabina_erp.setup.master_data import (
    CATALOG_PRODUCTS,
    RAW_MATERIALS,
    WORKFORCE,
    seed_all,
)

DEMO_CUSTOMERS = [
    {
        "customer_name": "Bank Sumut Medan",
        "custom_tipe_kemitraan": "Instansi B2B",
        "mobile_no": "+6281260001122",
        "custom_preferred_ulos": "Ulos Sadum",
        "custom_b2b_seminar_month": "October",
        "custom_plafon_kredit": 0,
    },
    {
        "customer_name": "Hotel Santika Premiere Medan",
        "custom_tipe_kemitraan": "Instansi B2B",
        "mobile_no": "+6281260002233",
        "custom_preferred_ulos": "Ulos Ragihidup",
        "custom_b2b_seminar_month": "November",
        "custom_plafon_kredit": 0,
    },
    {
        "customer_name": "Dinas Pariwisata Sumut",
        "custom_tipe_kemitraan": "Instansi B2B",
        "mobile_no": "+6281260003344",
        "custom_preferred_ulos": "Ulos Mandailing",
        "custom_b2b_seminar_month": "December",
        "custom_plafon_kredit": 0,
    },
    {
        "customer_name": "Butik Etnik Medan",
        "custom_tipe_kemitraan": "Reseller",
        "mobile_no": "+6281370002233",
        "custom_preferred_ulos": "Ulos Ragihidup",
        "custom_b2b_seminar_month": "",
        "custom_plafon_kredit": 2_000_000,
    },
    {
        "customer_name": "Rina Siahaan",
        "custom_tipe_kemitraan": "Retail",
        "mobile_no": "+6281161003344",
        "custom_preferred_ulos": "Ulos Mangiring",
        "custom_b2b_seminar_month": "",
        "custom_plafon_kredit": 0,
    },
    {
        "customer_name": "Medan Craft Dropship",
        "custom_tipe_kemitraan": "Dropshipper",
        "mobile_no": "+6285272004455",
        "custom_preferred_ulos": "Ulos Mandailing",
        "custom_b2b_seminar_month": "",
        "custom_plafon_kredit": 0,
    },
]

DEMO_USERS = [
    {"email": "owner@sabinacollection.id", "first_name": "Sabina", "last_name": "Owner", "role": "Sabina Owner"},
    {"email": "admin@sabinacollection.id", "first_name": "Sari", "last_name": "Admin", "role": "Sabina Admin"},
    {"email": "tailor@sabinacollection.id", "first_name": "Rudianto", "last_name": "Lead Tailor", "role": "Sabina Lead Tailor"},
    {"email": "auditor@sabinacollection.id", "first_name": "Tim", "last_name": "Auditor", "role": "Sabina Auditor"},
]


def seed_demo_transactions() -> dict:
    """Seed realistic Sabina Collection operational records idempotently."""
    if not frappe or not getattr(frappe, "db", None):
        return {"status": "skipped", "reason": "No active Frappe DB session"}

    seed_all()
    company = frappe.db.get_single_value("Global Defaults", "default_company")
    if not company:
        return {
            "status": "needs_setup_wizard",
            "message": "Selesaikan ERPNext Setup Wizard terlebih dahulu agar Company & Chart of Accounts tersedia.",
        }

    created = {
        "customers": _ensure_demo_customers(),
        "employees": _ensure_employees(company),
        "users": _ensure_demo_users(),
        "accounts": _ensure_piecework_expense_account(company),
        "opening_stock": _ensure_opening_stock(company),
        "sales_orders": _ensure_demo_sales_orders(company),
        "purchase_orders": _ensure_demo_purchase_orders(company),
    }
    frappe.db.commit()
    return {"status": "ok", "company": company, "created": created}


def _ensure_demo_customers() -> int:
    if not frappe.db.exists("Territory", "All Territories"):
        frappe.get_doc({"doctype": "Territory", "territory_name": "All Territories", "is_group": 1}).insert(
            ignore_permissions=True
        )
    if not frappe.db.exists("Territory", "Medan"):
        frappe.get_doc(
            {"doctype": "Territory", "territory_name": "Medan", "parent_territory": "All Territories", "is_group": 0}
        ).insert(ignore_permissions=True)

    count = 0
    for c in DEMO_CUSTOMERS:
        if not frappe.db.exists("Customer", c["customer_name"]):
            doc = frappe.get_doc(
                {
                    "doctype": "Customer",
                    "customer_type": "Company" if c["custom_tipe_kemitraan"] == "Instansi B2B" else "Individual",
                    "customer_group": c["custom_tipe_kemitraan"],
                    "territory": "Medan",
                    **c,
                }
            )
            doc.insert(ignore_permissions=True)
            count += 1
    return count


def _ensure_employees(company: str) -> int:
    count = 0
    for w in WORKFORCE:
        if not frappe.db.exists("Employee", {"employee_name": w["employee_name"]}):
            frappe.get_doc(
                {
                    "doctype": "Employee",
                    "first_name": w["employee_name"],
                    "employee_name": w["employee_name"],
                    "gender": "Female" if "Br." in w["employee_name"] or "Sari" in w["employee_name"] or "Dewi" in w["employee_name"] else "Male",
                    "date_of_birth": "1992-05-10",
                    "date_of_joining": "2023-01-15",
                    "company": company,
                    "status": "Active",
                    "custom_worker_category": w["category"],
                    "custom_tailor_specialty": w["specialty"],
                }
            ).insert(ignore_permissions=True)
            count += 1
    return count


def _ensure_demo_users() -> int:
    count = 0
    for u in DEMO_USERS:
        if not frappe.db.exists("User", u["email"]):
            user = frappe.get_doc(
                {
                    "doctype": "User",
                    "email": u["email"],
                    "first_name": u["first_name"],
                    "last_name": u["last_name"],
                    "enabled": 1,
                    "new_password": "SabinaUser#2026",
                    "send_welcome_email": 0,
                    "roles": [{"role": u["role"]}],
                }
            )
            user.insert(ignore_permissions=True)
            count += 1
    return count


def _ensure_piecework_expense_account(company: str) -> int:
    if frappe.db.exists("Account", {"account_name": ["like", "%Upah Borongan%"], "company": company}):
        return 0
    parent = frappe.db.get_value(
        "Account",
        {"company": company, "is_group": 1, "root_type": "Expense", "account_name": ["like", "%Direct Expenses%"]},
    ) or frappe.db.get_value("Account", {"company": company, "is_group": 1, "root_type": "Expense"})
    if not parent:
        return 0
    frappe.get_doc(
        {
            "doctype": "Account",
            "account_name": "Beban Upah Borongan",
            "parent_account": parent,
            "company": company,
            "account_type": "Expense Account",
        }
    ).insert(ignore_permissions=True)
    return 1


def _ensure_opening_stock(company: str) -> int:
    wh = frappe.db.get_value("Warehouse", {"warehouse_name": "Gudang Bahan Baku Ulos", "company": company})
    if not wh or frappe.db.count("Stock Entry", {"stock_entry_type": "Material Receipt", "docstatus": 1}) > 0:
        return 0

    items = []
    for idx, rm in enumerate(RAW_MATERIALS):
        # Intentionally leave Ulos Ragihidup (idx 0) & Ulos Sadum (idx 2) below reorder level for live SCM Buffer Alerts!
        qty = 3 if idx in (0, 2) else (rm["reorder_level"] * 2)
        items.append(
            {
                "item_code": rm["item_code"],
                "t_warehouse": wh,
                "qty": qty,
                "basic_rate": rm["valuation"],
            }
        )
    se = frappe.get_doc(
        {
            "doctype": "Stock Entry",
            "stock_entry_type": "Material Receipt",
            "company": company,
            "items": items,
        }
    )
    se.insert(ignore_permissions=True)
    se.submit()
    return len(items)


def _ensure_demo_sales_orders(company: str) -> int:
    if frappe.db.count("Sales Order", {"docstatus": ["<", 2]}) >= 4:
        return 0

    fg_wh = frappe.db.get_value("Warehouse", {"warehouse_name": "Gudang Produk Jadi", "company": company}) or frappe.db.get_value("Warehouse", {"company": company, "is_group": 0})
    specs = [
        ("Bank Sumut Medan", "Offline Workshop", "CAT-012", 100, 150000, 1, "100x Totebag Bulan Custom Drill + Ulos Tarutung + Bordir Logo Bank Sumut", "Sample Approved", 4500000),
        ("Hotel Santika Premiere Medan", "WhatsApp", "CAT-003", 60, 200000, 1, "60x Tas Gemoy Ragihidup Suvenir VIP + Tag Hotel Santika", "Pending Sample", 0),
        ("Dinas Pariwisata Sumut", "Offline Workshop", "CAT-008", 80, 275000, 1, "80x Clutch Ayu Edisi HUT Sumut + Box Eksklusif", "Sample Sent", 0),
        ("Butik Etnik Medan", "WhatsApp", "CAT-005", 5, 300000, 0, "", "Not Required", 0),
        ("Rina Siahaan", "Instagram", "CAT-001", 3, 135000, 0, "", "Not Required", 405000),
    ]
    created = 0
    for cust, ch, item, qty, rate, is_custom, spec_txt, smp_status, dp_paid in specs:
        item_row = {"item_code": item, "qty": qty, "rate": rate}
        if fg_wh:
            item_row["warehouse"] = fg_wh
        so = frappe.get_doc(
            {
                "doctype": "Sales Order",
                "company": company,
                "customer": cust,
                "delivery_date": add_days(today(), 14),
                "custom_channel_penjualan": ch,
                "custom_is_custom_order": is_custom,
                "custom_customer_specifications": spec_txt,
                "custom_status_sampel": smp_status,
                "custom_dp_paid_amount": dp_paid,
                "custom_owner_approved": 1,
                "items": [item_row],
            }
        )
        so.insert(ignore_permissions=True)
        created += 1
    return created


def _ensure_demo_purchase_orders(company: str) -> int:
    if frappe.db.count("Purchase Order", {"docstatus": ["<", 2]}) >= 2:
        return 0

    rm_wh = frappe.db.get_value("Warehouse", {"warehouse_name": "Gudang Bahan Baku Ulos", "company": company}) or frappe.db.get_value("Warehouse", {"company": company, "is_group": 0})
    pos = [
        ("Pengrajin Ulos Tarutung", "RM-ULOS-RAGIHIDUP", 26, 250000, 1),  # Rp 6.5M (Owner approval demo)
        ("Toko Sumber Makmur Medan", "RM-KANVAS", 40, 42000, 0),          # Rp 1.68M (Admin allowed)
    ]
    created = 0
    for sup, item, qty, rate, owner_ok in pos:
        item_row = {"item_code": item, "qty": qty, "rate": rate}
        if rm_wh:
            item_row["warehouse"] = rm_wh
        po = frappe.get_doc(
            {
                "doctype": "Purchase Order",
                "company": company,
                "supplier": sup,
                "schedule_date": add_days(today(), 5),
                "custom_owner_approved": owner_ok,
                "items": [item_row],
            }
        )
        po.insert(ignore_permissions=True)
        created += 1
    return created

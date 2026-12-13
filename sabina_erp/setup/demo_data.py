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

OWNER_ROLES = [
    "Sabina Owner",
    "System Manager",
    "Accounts Manager",
    "Stock Manager",
    "Sales Manager",
    "Purchase Manager",
    "Manufacturing Manager",
]

DEMO_USERS = [
    {"email": "owner@sabinacollection.id", "first_name": "Pemilik Usaha", "last_name": "Sabina Collection", "role": "Sabina Owner", "roles": OWNER_ROLES},
    {"email": "admin@sabinacollection.id", "first_name": "Admin Operasional", "last_name": "Sabina Collection", "role": "Sabina Admin", "roles": ["Sabina Admin"]},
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
        "piecework": _ensure_demo_piecework_data(company),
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
                    "roles": [{"role": r} for r in u.get("roles", [u["role"]])],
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


def seed_piecework_demo() -> dict:
    """Standalone idempotent entrypoint to seed freelance tailor Work Orders & Piecework Payouts."""
    if not frappe or not getattr(frappe, "db", None):
        return {"status": "skipped"}
    company = frappe.db.get_single_value("Global Defaults", "default_company")
    if not company:
        return {"status": "needs_setup_wizard"}
    _ensure_employees(company)
    _ensure_piecework_expense_account(company)
    result = _ensure_demo_piecework_data(company)
    frappe.db.commit()
    return {"status": "ok", "company": company, **result}


def _ensure_demo_piecework_data(company: str) -> dict:
    """Seed realistic active Work Orders assigned to freelance tailors and Sabina Piecework Payout vouchers."""
    wip_wh = (
        frappe.db.get_value("Warehouse", {"warehouse_name": "Workshop Produksi", "company": company})
        or frappe.db.get_value("Warehouse", {"company": company, "is_group": 0})
    )
    fg_wh = (
        frappe.db.get_value("Warehouse", {"warehouse_name": "Gudang Produk Jadi", "company": company})
        or wip_wh
    )
    src_wh = (
        frappe.db.get_value("Warehouse", {"warehouse_name": "Gudang Bahan Baku Ulos", "company": company})
        or wip_wh
    )

    emp_marni = frappe.db.get_value("Employee", {"employee_name": "Marni Br. Hutabarat (Penjahit Borongan)"}, "name")
    emp_budi = frappe.db.get_value("Employee", {"employee_name": "Budi Santoso (Penjahit Borongan)"}, "name")
    emp_togar = frappe.db.get_value("Employee", {"employee_name": "Togar Panggabean (Penjahit Borongan)"}, "name")

    wo_created = []
    if frappe.db.count("Work Order", {"docstatus": 1}) == 0:
        wo_specs = [
            # Marni: 35 + 20 = 55 units (> 45 cap -> 122.2% OVERLOADED high-season alert!)
            ("CAT-012", 35, emp_marni),
            ("CAT-001", 20, emp_marni),
            # Budi: 24 + 12 = 36 units (80.0% optimal utilization)
            ("CAT-005", 24, emp_budi),
            ("CAT-004", 12, emp_budi),
            # Togar: 15 units (33.3% available capacity)
            ("CAT-008", 15, emp_togar),
        ]
        for item_code, qty, tailor_id in wo_specs:
            bom_no = frappe.db.get_value("BOM", {"item": item_code, "docstatus": 1, "is_active": 1}, "name")
            if not bom_no or not tailor_id:
                continue
            wo = frappe.get_doc(
                {
                    "doctype": "Work Order",
                    "company": company,
                    "production_item": item_code,
                    "bom_no": bom_no,
                    "qty": qty,
                    "wip_warehouse": wip_wh,
                    "fg_warehouse": fg_wh,
                    "source_warehouse": src_wh,
                    "planned_start_date": today(),
                    "custom_penjahit_utama": tailor_id,
                    "custom_is_sample_wo": 0,
                }
            )
            wo.insert(ignore_permissions=True)
            wo.submit()
            wo_created.append(wo.name)

    # Fetch Work Order references per item for Piecework Payouts
    def _wo_for(item_code: str) -> str:
        return frappe.db.get_value("Work Order", {"production_item": item_code, "docstatus": 1}, "name") or ""

    payouts_created = []
    if frappe.db.count("Sabina Piecework Payout", {"docstatus": ["<", 2]}) == 0:
        qc_user = "owner@sabinacollection.id" if frappe.db.exists("User", "owner@sabinacollection.id") else "Administrator"
        payout_specs = [
            # 1. Submitted & Paid (with auto Cash Journal Entry): Marni Br. Hutabarat -> Rp 1.280.000
            {
                "penjahit": emp_marni,
                "periode_mulai": add_days(today(), -7),
                "periode_selesai": today(),
                "tanggal_pembayaran": today(),
                "qc_verified_by": qc_user,
                "catatan": "Upah borongan minggu ini — lolos QC fisik Lead Tailor (Totebag Bulan & Totebag Simanis).",
                "items": [
                    {"work_order_ref": _wo_for("CAT-012"), "item_tas": "CAT-012", "qty_selesai": 30, "tarif_upah_per_unit": 26000},
                    {"work_order_ref": _wo_for("CAT-001"), "item_tas": "CAT-001", "qty_selesai": 20, "tarif_upah_per_unit": 25000},
                ],
                "submit": True,
            },
            # 2. Submitted & Paid (with auto Cash Journal Entry): Budi Santoso -> Rp 1.240.000
            {
                "penjahit": emp_budi,
                "periode_mulai": add_days(today(), -7),
                "periode_selesai": today(),
                "tanggal_pembayaran": today(),
                "qc_verified_by": qc_user,
                "catatan": "Upah borongan tas premium kulit sapi & Ulos — lolos QC fisik Lead Tailor.",
                "items": [
                    {"work_order_ref": _wo_for("CAT-005"), "item_tas": "CAT-005", "qty_selesai": 12, "tarif_upah_per_unit": 60000},
                    {"work_order_ref": _wo_for("CAT-004"), "item_tas": "CAT-004", "qty_selesai": 8, "tarif_upah_per_unit": 65000},
                ],
                "submit": True,
            },
            # 3. Draft (Menunggu QC Lead Tailor): Togar Panggabean -> Rp 440.000
            {
                "penjahit": emp_togar,
                "periode_mulai": add_days(today(), -5),
                "periode_selesai": today(),
                "tanggal_pembayaran": today(),
                "qc_verified_by": "",
                "catatan": "Menunggu verifikasi QC fisik oleh Lead Tailor sebelum pencairan kas tunai.",
                "items": [
                    {"work_order_ref": _wo_for("CAT-008"), "item_tas": "CAT-008", "qty_selesai": 10, "tarif_upah_per_unit": 44000},
                ],
                "submit": False,
            },
        ]
        for spec in payout_specs:
            if not spec["penjahit"]:
                continue
            rows = [r for r in spec["items"] if r["work_order_ref"]]
            if not rows:
                continue
            pdoc = frappe.get_doc(
                {
                    "doctype": "Sabina Piecework Payout",
                    "penjahit": spec["penjahit"],
                    "periode_mulai": spec["periode_mulai"],
                    "periode_selesai": spec["periode_selesai"],
                    "tanggal_pembayaran": spec["tanggal_pembayaran"],
                    "qc_verified_by": spec["qc_verified_by"],
                    "catatan": spec["catatan"],
                    "rincian_pengerjaan": rows,
                }
            )
            pdoc.insert(ignore_permissions=True)
            if spec["submit"]:
                pdoc.submit()
            payouts_created.append(pdoc.name)

    return {"work_orders": wo_created, "piecework_payouts": payouts_created}

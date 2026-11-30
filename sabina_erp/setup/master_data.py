"""
Idempotent Master Data Seeder for SABINA ERP (Sabina Collection, Medan).
Creates Company, Warehouses, Customer Groups, Price Lists, 12 Standard Catalog
Products, Ulos & Supporting Raw Materials, Suppliers, and Workforce Records.
"""

from __future__ import annotations

try:
    import frappe
except ImportError:  # pragma: no cover
    frappe = None

COMPANY_NAME = "Sabina Collection"
COMPANY_ABBR = "SC"

CUSTOMER_GROUPS = ["Retail", "Reseller", "Dropshipper", "Instansi B2B"]

PRICE_LISTS = [
    {"price_list_name": "Standard Selling (Retail)", "selling": 1, "currency": "IDR"},
    {"price_list_name": "Reseller Price List", "selling": 1, "currency": "IDR"},
    {"price_list_name": "Dropshipper Price List", "selling": 1, "currency": "IDR"},
    {"price_list_name": "B2B Instansi Price List", "selling": 1, "currency": "IDR"},
]

ITEM_GROUPS = [
    "Tas Katalog Ritel",
    "Tas Custom B2B",
    "Bahan Baku Kain Ulos",
    "Bahan Baku Pendukung",
    "Aksesoris & Lining",
]

WAREHOUSES = [
    "Gudang Bahan Baku Ulos",
    "Gudang Bahan Pendukung",
    "Workshop Produksi",
    "Gudang Produk Jadi",
    "Gudang Sisa Limbah",
]

# 12 Standard Catalog Products (Rp 135.000 - Rp 375.000)
CATALOG_PRODUCTS = [
    {"item_code": "CAT-001", "item_name": "Totebag Simanis", "ulos": "Ulos Sadum", "dim": "35 x 10 x 30 cm", "retail": 135000, "reseller": 115000, "dropship": 122000, "piecework": 25000},
    {"item_code": "CAT-002", "item_name": "Amena Bag", "ulos": "Ulos Mangiring", "dim": "28 x 12 x 22 cm", "retail": 185000, "reseller": 158000, "dropship": 168000, "piecework": 32000},
    {"item_code": "CAT-003", "item_name": "Tas Gemoy Ragihidup", "ulos": "Ulos Ragihidup", "dim": "30 x 14 x 24 cm", "retail": 225000, "reseller": 192000, "dropship": 205000, "piecework": 38000},
    {"item_code": "CAT-004", "item_name": "Layla Bag", "ulos": "Ulos Mandailing", "dim": "32 x 12 x 25 cm", "retail": 245000, "reseller": 210000, "dropship": 222000, "piecework": 40000},
    {"item_code": "CAT-005", "item_name": "Maha Bag Etnik", "ulos": "Ulos Ragihidup", "dim": "36 x 15 x 28 cm", "retail": 375000, "reseller": 320000, "dropship": 340000, "piecework": 65000},
    {"item_code": "CAT-006", "item_name": "Slingbag Sadum Klasik", "ulos": "Ulos Sadum", "dim": "22 x 8 x 16 cm", "retail": 165000, "reseller": 140000, "dropship": 150000, "piecework": 28000},
    {"item_code": "CAT-007", "item_name": "Pouch Ulos Mangiring", "ulos": "Ulos Mangiring", "dim": "24 x 6 x 15 cm", "retail": 140000, "reseller": 118000, "dropship": 126000, "piecework": 22000},
    {"item_code": "CAT-008", "item_name": "Clutch Mandailing Gold", "ulos": "Ulos Mandailing", "dim": "26 x 5 x 14 cm", "retail": 260000, "reseller": 220000, "dropship": 235000, "piecework": 42000},
    {"item_code": "CAT-009", "item_name": "Ransel Etnik Hande-Hande", "ulos": "Ulos Hande-Hande", "dim": "32 x 14 x 40 cm", "retail": 340000, "reseller": 290000, "dropship": 310000, "piecework": 55000},
    {"item_code": "CAT-010", "item_name": "Handbag Tarutung Premium", "ulos": "Ulos Tarutung", "dim": "34 x 13 x 26 cm", "retail": 355000, "reseller": 302000, "dropship": 322000, "piecework": 60000},
    {"item_code": "CAT-011", "item_name": "Shopper Bag Kanvas Ulos", "ulos": "Ulos Sadum", "dim": "38 x 12 x 34 cm", "retail": 195000, "reseller": 166000, "dropship": 176000, "piecework": 30000},
    {"item_code": "CAT-012", "item_name": "Tas Seminar Drill Ulos", "ulos": "Ulos Mangiring", "dim": "36 x 9 x 28 cm", "retail": 150000, "reseller": 125000, "dropship": 135000, "piecework": 24000},
]

# Raw Materials (Ulos fabrics + Supporting materials) with 3-5 day lead time & reorder thresholds
RAW_MATERIALS = [
    {"item_code": "RM-ULOS-RAGIHIDUP", "item_name": "Kain Ulos Ragihidup", "group": "Bahan Baku Kain Ulos", "uom": "Lembar", "ulos": "Ulos Ragihidup", "valuation": 250000, "reorder_level": 5, "reorder_qty": 10, "lead_time": 5},
    {"item_code": "RM-ULOS-MANGIRING", "item_name": "Kain Ulos Mangiring", "group": "Bahan Baku Kain Ulos", "uom": "Lembar", "ulos": "Ulos Mangiring", "valuation": 85000, "reorder_level": 8, "reorder_qty": 15, "lead_time": 4},
    {"item_code": "RM-ULOS-SADUM", "item_name": "Kain Ulos Sadum Lama", "group": "Bahan Baku Kain Ulos", "uom": "Lembar", "ulos": "Ulos Sadum", "valuation": 120000, "reorder_level": 8, "reorder_qty": 15, "lead_time": 4},
    {"item_code": "RM-ULOS-MANDAILING", "item_name": "Kain Ulos Mandailing", "group": "Bahan Baku Kain Ulos", "uom": "Lembar", "ulos": "Ulos Mandailing", "valuation": 180000, "reorder_level": 5, "reorder_qty": 10, "lead_time": 5},
    {"item_code": "RM-ULOS-HANDE", "item_name": "Kain Ulos Hande-Hande", "group": "Bahan Baku Kain Ulos", "uom": "Lembar", "ulos": "Ulos Hande-Hande", "valuation": 150000, "reorder_level": 5, "reorder_qty": 10, "lead_time": 5},
    {"item_code": "RM-ULOS-TARUTUNG", "item_name": "Kain Ulos Tarutung Tenun", "group": "Bahan Baku Kain Ulos", "uom": "Lembar", "ulos": "Ulos Tarutung", "valuation": 350000, "reorder_level": 4, "reorder_qty": 8, "lead_time": 5},
    {"item_code": "RM-KULIT-SAPI", "item_name": "Kulit Sapi Asli Premium", "group": "Bahan Baku Pendukung", "uom": "Feet", "ulos": "Non-Ulos", "valuation": 45000, "reorder_level": 20, "reorder_qty": 50, "lead_time": 3},
    {"item_code": "RM-KULIT-SINTETIS", "item_name": "Kulit Sintetis Viroteq", "group": "Bahan Baku Pendukung", "uom": "Meter", "ulos": "Non-Ulos", "valuation": 55000, "reorder_level": 15, "reorder_qty": 30, "lead_time": 3},
    {"item_code": "RM-KANVAS", "item_name": "Kain Kanvas Marsoto", "group": "Bahan Baku Pendukung", "uom": "Meter", "ulos": "Non-Ulos", "valuation": 42000, "reorder_level": 20, "reorder_qty": 40, "lead_time": 3},
    {"item_code": "RM-DRILL", "item_name": "Kain American Drill", "group": "Bahan Baku Pendukung", "uom": "Meter", "ulos": "Non-Ulos", "valuation": 32000, "reorder_level": 25, "reorder_qty": 50, "lead_time": 3},
    {"item_code": "RM-KARUNG-LAM", "item_name": "Karung Goni Laminating", "group": "Bahan Baku Pendukung", "uom": "Meter", "ulos": "Non-Ulos", "valuation": 38000, "reorder_level": 15, "reorder_qty": 30, "lead_time": 4},
    {"item_code": "RM-INNER-LINING", "item_name": "Kain Inner Furing Suede/Satin", "group": "Aksesoris & Lining", "uom": "Meter", "ulos": "Non-Ulos", "valuation": 18000, "reorder_level": 30, "reorder_qty": 60, "lead_time": 3},
    {"item_code": "RM-AKSESORIS-SET", "item_name": "Set Resleting YKK & Ring D Logam", "group": "Aksesoris & Lining", "uom": "Set", "ulos": "Non-Ulos", "valuation": 12000, "reorder_level": 50, "reorder_qty": 100, "lead_time": 3},
]

SUPPLIERS = [
    {"supplier_name": "Pengrajin Ulos Tarutung", "category": "Pengrajin Ulos Daerah", "lead_time": 5},
    {"supplier_name": "Pengrajin Ulos Samosir", "category": "Pengrajin Ulos Daerah", "lead_time": 5},
    {"supplier_name": "Toko Sumber Makmur Medan", "category": "Toko Bahan Medan", "lead_time": 3},
    {"supplier_name": "Toko King Jaya Medan", "category": "Toko Bahan Medan", "lead_time": 3},
]

WORKFORCE = [
    {"employee_name": "Sari Br. Siregar", "category": "Permanent", "specialty": "Admin Workshop & QC"},
    {"employee_name": "Rudianto Manalu", "category": "Permanent", "specialty": "Master Pattern & Cutting"},
    {"employee_name": "Dewi Br. Simanjuntak", "category": "Permanent", "specialty": "Finishing & Packaging"},
    {"employee_name": "Budi Santoso (Penjahit Borongan)", "category": "Freelance Tailor", "specialty": "Tas Kulit Sapi & Ransel"},
    {"employee_name": "Marni Br. Hutabarat (Penjahit Borongan)", "category": "Freelance Tailor", "specialty": "Totebag & Tas Seminar Ulos"},
]


def seed_all():
    """Run all idempotent seed routines inside an active Frappe site."""
    if not frappe or not getattr(frappe, "db", None):
        return {"status": "skipped", "reason": "No active Frappe DB session"}

    _ensure_workflow_masters()
    _ensure_uoms()
    _ensure_customer_groups()
    _ensure_price_lists()
    _ensure_item_groups()
    _ensure_warehouses()
    _ensure_catalog_items_and_prices()
    _ensure_raw_materials()
    _ensure_suppliers()
    frappe.db.commit()
    return {"status": "ok", "catalog_count": len(CATALOG_PRODUCTS), "raw_material_count": len(RAW_MATERIALS)}


def _ensure_workflow_masters():
    states = [
        ("Draft", ""),
        ("Pending Sample", "Warning"),
        ("Sample Sent", "Info"),
        ("Sample Revision", "Warning"),
        ("Sample Approved", "Success"),
        ("Pending Owner Approval", "Warning"),
        ("Approved", "Success"),
        ("Rejected", "Danger"),
    ]
    for name, style in states:
        if not frappe.db.exists("Workflow State", name):
            frappe.get_doc({"doctype": "Workflow State", "workflow_state_name": name, "style": style}).insert(
                ignore_permissions=True
            )
    actions = ["Send Sample", "Request Revision", "Approve Sample", "Submit for Owner Approval", "Approve", "Reject"]
    for action in actions:
        if not frappe.db.exists("Workflow Action Master", action):
            frappe.get_doc({"doctype": "Workflow Action Master", "workflow_action_name": action}).insert(
                ignore_permissions=True
            )


def _ensure_uoms():
    for uom in ("Lembar", "Feet", "Meter", "Set", "Unit", "Kg", "Lembar Kecil"):
        if not frappe.db.exists("UOM", uom):
            frappe.get_doc({"doctype": "UOM", "uom_name": uom}).insert(ignore_permissions=True)


def _ensure_customer_groups():
    if not frappe.db.exists("Customer Group", "All Customer Groups"):
        frappe.get_doc(
            {"doctype": "Customer Group", "customer_group_name": "All Customer Groups", "is_group": 1}
        ).insert(ignore_permissions=True)
    for group in CUSTOMER_GROUPS:
        if not frappe.db.exists("Customer Group", group):
            frappe.get_doc(
                {"doctype": "Customer Group", "customer_group_name": group, "parent_customer_group": "All Customer Groups"}
            ).insert(ignore_permissions=True)


def _ensure_price_lists():
    if frappe.db.exists("Currency", "IDR"):
        frappe.db.set_value("Currency", "IDR", "enabled", 1)
    for pl in PRICE_LISTS:
        if not frappe.db.exists("Price List", pl["price_list_name"]):
            frappe.get_doc({"doctype": "Price List", **pl}).insert(ignore_permissions=True)


def _ensure_item_groups():
    if not frappe.db.exists("Item Group", "All Item Groups"):
        frappe.get_doc(
            {"doctype": "Item Group", "item_group_name": "All Item Groups", "is_group": 1}
        ).insert(ignore_permissions=True)
    for group in ITEM_GROUPS:
        if not frappe.db.exists("Item Group", group):
            frappe.get_doc(
                {"doctype": "Item Group", "item_group_name": group, "parent_item_group": "All Item Groups"}
            ).insert(ignore_permissions=True)


def _ensure_warehouses():
    company = _get_default_company()
    if not company:
        return
    for wh in WAREHOUSES:
        if not frappe.db.exists("Warehouse", {"warehouse_name": wh, "company": company}):
            frappe.get_doc({"doctype": "Warehouse", "warehouse_name": wh, "company": company}).insert(
                ignore_permissions=True
            )


def _ensure_catalog_items_and_prices():
    for prod in CATALOG_PRODUCTS:
        if not frappe.db.exists("Item", prod["item_code"]):
            frappe.get_doc(
                {
                    "doctype": "Item",
                    "item_code": prod["item_code"],
                    "item_name": prod["item_name"],
                    "item_group": "Tas Katalog Ritel",
                    "stock_uom": "Unit",
                    "is_stock_item": 1,
                    "custom_is_catalog_product": 1,
                    "custom_jenis_ulos": prod["ulos"],
                    "custom_dimensi_tas": prod["dim"],
                    "custom_piecework_rate": prod["piecework"],
                }
            ).insert(ignore_permissions=True)

        _upsert_item_price(prod["item_code"], "Standard Selling (Retail)", prod["retail"])
        _upsert_item_price(prod["item_code"], "Reseller Price List", prod["reseller"])
        _upsert_item_price(prod["item_code"], "Dropshipper Price List", prod["dropship"])


def _upsert_item_price(item_code: str, price_list: str, rate: float):
    if not frappe.db.exists("Item Price", {"item_code": item_code, "price_list": price_list}):
        frappe.get_doc(
            {
                "doctype": "Item Price",
                "item_code": item_code,
                "price_list": price_list,
                "price_list_rate": rate,
                "currency": "IDR",
            }
        ).insert(ignore_permissions=True)


def _ensure_raw_materials():
    company = _get_default_company()
    default_wh = frappe.db.get_value("Warehouse", {"warehouse_name": "Gudang Bahan Baku Ulos", "company": company}) if company else None

    for rm in RAW_MATERIALS:
        if not frappe.db.exists("Item", rm["item_code"]):
            item_dict = {
                "doctype": "Item",
                "item_code": rm["item_code"],
                "item_name": rm["item_name"],
                "item_group": rm["group"],
                "stock_uom": rm["uom"],
                "is_stock_item": 1,
                "valuation_rate": rm["valuation"],
                "custom_jenis_ulos": rm["ulos"],
                "custom_buffer_lead_time_days": rm["lead_time"],
            }
            if default_wh:
                item_dict["reorder_levels"] = [
                    {
                        "warehouse": default_wh,
                        "warehouse_reorder_level": rm["reorder_level"],
                        "warehouse_reorder_qty": rm["reorder_qty"],
                        "material_request_type": "Purchase",
                    }
                ]
            frappe.get_doc(item_dict).insert(ignore_permissions=True)


def _ensure_suppliers():
    if not frappe.db.exists("Supplier Group", "All Supplier Groups"):
        frappe.get_doc(
            {"doctype": "Supplier Group", "supplier_group_name": "All Supplier Groups", "is_group": 1}
        ).insert(ignore_permissions=True)

    # Create non-group (leaf) Supplier Groups for ERPNext v15 validation
    for leaf_group in ("Pengrajin Ulos Daerah", "Toko Bahan Medan", "Ekspedisi & Kargo"):
        if not frappe.db.exists("Supplier Group", leaf_group):
            frappe.get_doc(
                {
                    "doctype": "Supplier Group",
                    "supplier_group_name": leaf_group,
                    "parent_supplier_group": "All Supplier Groups",
                    "is_group": 0,
                }
            ).insert(ignore_permissions=True)

    for sup in SUPPLIERS:
        if not frappe.db.exists("Supplier", sup["supplier_name"]):
            frappe.get_doc(
                {
                    "doctype": "Supplier",
                    "supplier_name": sup["supplier_name"],
                    "supplier_group": sup["category"],
                    "custom_supplier_category": sup["category"],
                    "custom_default_lead_time_days": sup["lead_time"],
                }
            ).insert(ignore_permissions=True)


def _get_default_company() -> str | None:
    if frappe.db.exists("Company", COMPANY_NAME):
        return COMPANY_NAME
    return frappe.db.get_single_value("Global Defaults", "default_company")

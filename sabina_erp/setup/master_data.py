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

# Official Brand & Storefront Profile (Source: Sabina Collection Official Catalogue PDF)
COMPANY_PROFILE = {
    "company_name": COMPANY_NAME,
    "abbr": COMPANY_ABBR,
    "established_year": 2017,
    "tagline": "Perpaduan Tas Modern & Kain Tenun Ulos Batak",
    "address_line1": "Jl. Pelajar No. 52, Teladan Timur",
    "city": "Medan Kota, Medan",
    "state": "Sumatera Utara",
    "country": "Indonesia",
    "full_address": "Jl. Pelajar No. 52, Teladan Timur, Medan Kota, Medan, Sumatera Utara",
    "whatsapp": "0812-7392-635",
    "phone_e164": "+628127392635",
    "instagram": "@sabina.collection",
    "facebook": "sabinacollection & homemade product",
    "logo_path": "/assets/sabina_erp/images/sabina_logo.svg",
    "print_logo_path": "/assets/sabina_erp/images/sabina_mark.svg",
    "letter_head_name": "Sabina Collection Official",
}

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
    "Gudang Produk Jadi",
]

# 12 Official Standard Catalog Products (Source: Sabina Collection Official Catalogue PDF, Rp 135.000 - Rp 375.000)
CATALOG_PRODUCTS = [
    {
        "item_code": "CAT-001",
        "item_name": "Totebag Simanis",
        "ulos": "Ulos Tarutung",
        "dim": "30 x 40 x 10 cm",
        "materials": "Drill + Ulos Tarutung + Inner Kain Lapis",
        "retail": 135000,
        "reseller": 115000,
        "dropship": 122000,
        "piecework": 25000,
        "image": "/assets/sabina_erp/images/products/cat-001-totebag-simanis.jpg",
        "bom_items": [
            ("RM-DRILL", 0.6),
            ("RM-ULOS-TARUTUNG", 0.15),
            ("RM-INNER-LINING", 0.5),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-002",
        "item_name": "Amena Bag",
        "ulos": "Ulos Mandailing",
        "dim": "32 x 20 x 10 cm",
        "materials": "Kanvas Kombinasi Ulos Mandailing",
        "retail": 185000,
        "reseller": 158000,
        "dropship": 168000,
        "piecework": 32000,
        "image": "/assets/sabina_erp/images/products/cat-002-amena-bag.jpg",
        "bom_items": [
            ("RM-KANVAS", 0.55),
            ("RM-ULOS-MANDAILING", 0.2),
            ("RM-INNER-LINING", 0.4),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-003",
        "item_name": "Tas Gemoy Ragihidup",
        "ulos": "Ulos Mangiring",
        "dim": "23 x 10 x 18 cm",
        "materials": "Kulit Sintetis + Ulos Mangiring + Inner Kain Lapis",
        "retail": 200000,
        "reseller": 170000,
        "dropship": 180000,
        "piecework": 36000,
        "image": "/assets/sabina_erp/images/products/cat-003-tas-gemoy-ragihidup.jpg",
        "bom_items": [
            ("RM-KULIT-SINTETIS", 0.45),
            ("RM-ULOS-MANGIRING", 0.25),
            ("RM-INNER-LINING", 0.4),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-004",
        "item_name": "Layla Bag",
        "ulos": "Ulos Hande-Hande",
        "dim": "32 x 10 x 12 cm",
        "materials": "Ulos Hande-Hande + Kombinasi Kulit",
        "retail": 375000,
        "reseller": 320000,
        "dropship": 340000,
        "piecework": 65000,
        "image": "/assets/sabina_erp/images/products/cat-004-layla-bag.jpg",
        "bom_items": [
            ("RM-ULOS-HANDE", 0.35),
            ("RM-KULIT-SAPI", 1.5),
            ("RM-INNER-LINING", 0.45),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-005",
        "item_name": "Maha Bag Etnik",
        "ulos": "Ulos Sadum",
        "dim": "20 x 30 x 12 cm",
        "materials": "Karung Laminating + Handle Kulit Sapi + Inner Lapis Kain",
        "retail": 350000,
        "reseller": 300000,
        "dropship": 315000,
        "piecework": 60000,
        "image": "/assets/sabina_erp/images/products/cat-005-maha-bag-etnik.jpg",
        "bom_items": [
            ("RM-KARUNG-LAM", 0.6),
            ("RM-KULIT-SAPI", 1.0),
            ("RM-ULOS-SADUM", 0.15),
            ("RM-INNER-LINING", 0.5),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-006",
        "item_name": "Tas Ulos Sadum",
        "ulos": "Ulos Sadum",
        "dim": "23 x 10 x 18 cm",
        "materials": "Kulit Sintetis + Ulos Sadum Lama",
        "retail": 200000,
        "reseller": 170000,
        "dropship": 180000,
        "piecework": 36000,
        "image": "/assets/sabina_erp/images/products/cat-006-tas-ulos-sadum.jpg",
        "bom_items": [
            ("RM-KULIT-SINTETIS", 0.45),
            ("RM-ULOS-SADUM", 0.25),
            ("RM-INNER-LINING", 0.4),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-007",
        "item_name": "Tas Serut Ulos",
        "ulos": "Ulos Sadum",
        "dim": "25 x 20 x 15 cm",
        "materials": "Ulos Sadum Lama + Kulit Sintetis",
        "retail": 270000,
        "reseller": 230000,
        "dropship": 245000,
        "piecework": 45000,
        "image": "/assets/sabina_erp/images/products/cat-007-tas-serut-ulos.jpg",
        "bom_items": [
            ("RM-ULOS-SADUM", 0.35),
            ("RM-KULIT-SINTETIS", 0.5),
            ("RM-INNER-LINING", 0.45),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-008",
        "item_name": "Clutch Ayu",
        "ulos": "Ulos Mandailing",
        "dim": "18 x 32 cm",
        "materials": "Kulit Sintetis + Kain Tenun Ulos",
        "retail": 275000,
        "reseller": 235000,
        "dropship": 248000,
        "piecework": 44000,
        "image": "/assets/sabina_erp/images/products/cat-008-clutch-ayu.jpg",
        "bom_items": [
            ("RM-KULIT-SINTETIS", 0.4),
            ("RM-ULOS-MANDAILING", 0.25),
            ("RM-INNER-LINING", 0.35),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-009",
        "item_name": "Sling Bag Ulos Mini",
        "ulos": "Ulos Hande-Hande",
        "dim": "20 x 20 x 12 cm",
        "materials": "Ulos Hande-Hande + Kulit",
        "retail": 300000,
        "reseller": 255000,
        "dropship": 270000,
        "piecework": 50000,
        "image": "/assets/sabina_erp/images/products/cat-009-sling-bag-ulos-mini.jpg",
        "bom_items": [
            ("RM-ULOS-HANDE", 0.3),
            ("RM-KULIT-SAPI", 1.0),
            ("RM-INNER-LINING", 0.35),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-010",
        "item_name": "Tas Lily",
        "ulos": "Ulos Hande-Hande",
        "dim": "25 x 15 x 10 cm",
        "materials": "Kain Ulos Hande-Hande + Kulit Sintetis + Inner Kain Lapis",
        "retail": 215000,
        "reseller": 183000,
        "dropship": 194000,
        "piecework": 38000,
        "image": "/assets/sabina_erp/images/products/cat-010-tas-lily.jpg",
        "bom_items": [
            ("RM-ULOS-HANDE", 0.25),
            ("RM-KULIT-SINTETIS", 0.45),
            ("RM-INNER-LINING", 0.4),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-011",
        "item_name": "Tas Ijo",
        "ulos": "Ulos Hande-Hande",
        "dim": "20 x 24 x 10 cm",
        "materials": "Bahan Ulos Hande-Hande",
        "retail": 185000,
        "reseller": 158000,
        "dropship": 168000,
        "piecework": 34000,
        "image": "/assets/sabina_erp/images/products/cat-011-tas-ijo.jpg",
        "bom_items": [
            ("RM-ULOS-HANDE", 0.3),
            ("RM-INNER-LINING", 0.4),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
    {
        "item_code": "CAT-012",
        "item_name": "Totebag Bulan",
        "ulos": "Ulos Tarutung",
        "dim": "30 x 35 x 12 cm",
        "materials": "Drill + Ulos Tarutung + Inner Kain Lapis",
        "retail": 150000,
        "reseller": 128000,
        "dropship": 135000,
        "piecework": 26000,
        "image": "/assets/sabina_erp/images/products/cat-012-totebag-bulan.jpg",
        "bom_items": [
            ("RM-DRILL", 0.6),
            ("RM-ULOS-TARUTUNG", 0.15),
            ("RM-INNER-LINING", 0.5),
            ("RM-AKSESORIS-SET", 1.0),
        ],
    },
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
    {"employee_name": "Budi Santoso (Penjahit Borongan)", "category": "Freelance Tailor", "specialty": "Tas Kulit Sapi & Layla/Maha Bag"},
    {"employee_name": "Marni Br. Hutabarat (Penjahit Borongan)", "category": "Freelance Tailor", "specialty": "Totebag & Tas Seminar Ulos"},
    {"employee_name": "Togar Panggabean (Penjahit Borongan)", "category": "Freelance Tailor", "specialty": "Clutch Ayu & Sling Bag Ulos"},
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
    _ensure_raw_materials()
    _ensure_catalog_items_and_prices()
    _ensure_custom_b2b_item()
    _ensure_catalog_boms()
    _ensure_suppliers()
    _ensure_company_profile_and_letterhead()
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
        existing = frappe.db.get_value("Warehouse", {"warehouse_name": wh, "company": company}, "name")
        if not existing:
            frappe.get_doc({"doctype": "Warehouse", "warehouse_name": wh, "company": company}).insert(
                ignore_permissions=True
            )
        else:
            frappe.db.set_value("Warehouse", existing, "disabled", 0, update_modified=False)

    # Simplify to 2 active operational warehouses by disabling ERPNext default/unused warehouses
    active_names = set(WAREHOUSES)
    for row in frappe.get_all("Warehouse", fields=["name", "warehouse_name", "company", "is_group", "disabled"]):
        if row["company"] != company:
            if not row["disabled"]:
                frappe.db.set_value("Warehouse", row["name"], "disabled", 1, update_modified=False)
            continue
        if not row["is_group"] and row["warehouse_name"] not in active_names and not row["disabled"]:
            frappe.db.set_value("Warehouse", row["name"], "disabled", 1, update_modified=False)

    rm_wh = frappe.db.get_value("Warehouse", {"warehouse_name": "Gudang Bahan Baku Ulos", "company": company}, "name")
    fg_wh = frappe.db.get_value("Warehouse", {"warehouse_name": "Gudang Produk Jadi", "company": company}, "name")
    if frappe.db.exists("DocType", "Stock Settings"):
        frappe.db.set_single_value("Stock Settings", "allow_negative_stock", 0)
        if rm_wh:
            frappe.db.set_single_value("Stock Settings", "default_warehouse", rm_wh)
    if frappe.db.exists("DocType", "Manufacturing Settings"):
        frappe.db.set_single_value("Manufacturing Settings", "backflush_raw_materials_based_on", "BOM")
        frappe.db.set_single_value("Manufacturing Settings", "default_wip_warehouse", "")
        if fg_wh:
            frappe.db.set_single_value("Manufacturing Settings", "default_fg_warehouse", fg_wh)


def _ensure_catalog_items_and_prices():
    for prod in CATALOG_PRODUCTS:
        description = (
            f"<b>{prod['item_name']}</b> &mdash; Sabina Collection (Est. {COMPANY_PROFILE['established_year']})<br>"
            f"Dimensi: {prod['dim']}<br>"
            f"Komposisi Bahan: {prod['materials']}"
        )
        if not frappe.db.exists("Item", prod["item_code"]):
            frappe.get_doc(
                {
                    "doctype": "Item",
                    "item_code": prod["item_code"],
                    "item_name": prod["item_name"],
                    "item_group": "Tas Katalog Ritel",
                    "stock_uom": "Unit",
                    "is_stock_item": 1,
                    "standard_rate": prod["retail"],
                    "image": prod["image"],
                    "description": description,
                    "custom_is_catalog_product": 1,
                    "custom_jenis_ulos": prod["ulos"],
                    "custom_dimensi_tas": prod["dim"],
                    "custom_piecework_rate": prod["piecework"],
                }
            ).insert(ignore_permissions=True)
        else:
            # Synchronize existing catalog Item with official Sabina Collection PDF catalogue
            frappe.db.set_value(
                "Item",
                prod["item_code"],
                {
                    "item_name": prod["item_name"],
                    "standard_rate": prod["retail"],
                    "image": prod["image"],
                    "description": description,
                    "custom_is_catalog_product": 1,
                    "custom_jenis_ulos": prod["ulos"],
                    "custom_dimensi_tas": prod["dim"],
                    "custom_piecework_rate": prod["piecework"],
                },
                update_modified=False,
            )

        _upsert_item_price(prod["item_code"], "Standard Selling (Retail)", prod["retail"])
        _upsert_item_price(prod["item_code"], "Reseller Price List", prod["reseller"])
        _upsert_item_price(prod["item_code"], "Dropshipper Price List", prod["dropship"])


def _upsert_item_price(item_code: str, price_list: str, rate: float):
    existing = frappe.db.get_value(
        "Item Price", {"item_code": item_code, "price_list": price_list}, "name"
    )
    if not existing:
        frappe.get_doc(
            {
                "doctype": "Item Price",
                "item_code": item_code,
                "price_list": price_list,
                "price_list_rate": rate,
                "currency": "IDR",
            }
        ).insert(ignore_permissions=True)
    else:
        frappe.db.set_value("Item Price", existing, "price_list_rate", rate, update_modified=False)


def _ensure_custom_b2b_item():
    """Ensure generic Make-to-Order custom item (CUSTOM-TAS-B2B) + default BOM exist in Tas Custom B2B."""
    code = "CUSTOM-TAS-B2B"
    if not frappe.db.exists("Item", code):
        frappe.get_doc(
            {
                "doctype": "Item",
                "item_code": code,
                "item_name": "Tas Custom / Pesanan Khusus B2B",
                "item_group": "Tas Custom B2B",
                "stock_uom": "Unit",
                "is_stock_item": 1,
                "standard_rate": 150000,
                "description": (
                    "Model tas custom / pesanan khusus instansi B2B (seminar, suvenir, bordir logo). "
                    "Detail ukuran, motif Ulos, dan bahan dituliskan pada Spesifikasi Custom Pelanggan di Sales Order."
                ),
                "custom_is_catalog_product": 0,
                "custom_jenis_ulos": "Ulos Sadum",
                "custom_dimensi_tas": "Custom sesuai pesanan",
                "custom_piecework_rate": 30000,
            }
        ).insert(ignore_permissions=True)

    _upsert_item_price(code, "B2B Instansi Price List", 150000)
    _upsert_item_price(code, "Standard Selling (Retail)", 150000)

    company = _get_default_company()
    if not company or frappe.db.exists("BOM", {"item": code, "docstatus": 1, "is_active": 1}):
        return
    currency = frappe.db.get_value("Company", company, "default_currency") or "IDR"
    rm_lookup = {rm["item_code"]: rm for rm in RAW_MATERIALS}
    bom_specs = [
        ("RM-DRILL", 0.6),
        ("RM-ULOS-SADUM", 0.2),
        ("RM-INNER-LINING", 0.5),
        ("RM-AKSESORIS-SET", 1.0),
    ]
    bom_items = [
        {"item_code": c, "qty": q, "uom": rm_lookup[c]["uom"], "rate": rm_lookup[c]["valuation"]}
        for c, q in bom_specs
        if c in rm_lookup and frappe.db.exists("Item", c)
    ]
    if bom_items:
        bom = frappe.get_doc(
            {
                "doctype": "BOM",
                "item": code,
                "company": company,
                "quantity": 1,
                "currency": currency,
                "is_active": 1,
                "is_default": 1,
                "rm_cost_as_per": "Valuation Rate",
                "items": bom_items,
            }
        )
        bom.insert(ignore_permissions=True)
        bom.submit()


def _ensure_catalog_boms():
    """Create & submit default Bill of Materials (BOM) for all 12 catalog products if not present."""
    company = _get_default_company()
    if not company:
        return
    currency = frappe.db.get_value("Company", company, "default_currency") or "IDR"
    rm_lookup = {rm["item_code"]: rm for rm in RAW_MATERIALS}

    for prod in CATALOG_PRODUCTS:
        if frappe.db.exists("BOM", {"item": prod["item_code"], "docstatus": 1, "is_active": 1}):
            continue
        bom_items = []
        for rm_code, qty in prod.get("bom_items", []):
            rm = rm_lookup.get(rm_code)
            if not rm or not frappe.db.exists("Item", rm_code):
                continue
            bom_items.append(
                {
                    "item_code": rm_code,
                    "qty": qty,
                    "uom": rm["uom"],
                    "rate": rm["valuation"],
                }
            )
        if not bom_items:
            continue
        bom = frappe.get_doc(
            {
                "doctype": "BOM",
                "item": prod["item_code"],
                "company": company,
                "quantity": 1,
                "currency": currency,
                "is_active": 1,
                "is_default": 1,
                "rm_cost_as_per": "Valuation Rate",
                "items": bom_items,
            }
        )
        bom.insert(ignore_permissions=True)
        bom.submit()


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


def build_letterhead_html() -> str:
    """Official print header HTML for Sabina Collection (Invoice, Delivery Note, PO, Voucher Upah)."""
    p = COMPANY_PROFILE
    return (
        '<div style="display:flex;align-items:center;justify-content:space-between;'
        'border-bottom:2px solid #0D5550;padding-bottom:10px;margin-bottom:14px;'
        'font-family:Inter,Arial,sans-serif;color:#292B2A;">'
        '<div style="display:flex;align-items:center;gap:12px;">'
        f'<img src="{p["print_logo_path"]}" alt="Sabina Collection" style="height:44px;width:44px;" />'
        '<div>'
        f'<div style="font-size:16px;font-weight:700;color:#0D5550;letter-spacing:0.4px;">'
        f'{p["company_name"].upper()}</div>'
        f'<div style="font-size:10.5px;color:#B9684D;font-weight:600;">'
        f'Est. {p["established_year"]} &bull; {p["tagline"]}</div>'
        '</div>'
        '</div>'
        '<div style="text-align:right;font-size:10px;line-height:1.45;color:#5A5E5C;">'
        f'<div><b>Workshop &amp; Galeri:</b> {p["full_address"]}</div>'
        f'<div><b>WhatsApp:</b> {p["whatsapp"]} &bull; <b>IG:</b> {p["instagram"]}</div>'
        f'<div><b>Facebook:</b> {p["facebook"]}</div>'
        '</div>'
        '</div>'
    )


def build_letterhead_footer_html() -> str:
    """Official print footer HTML for Sabina Collection."""
    p = COMPANY_PROFILE
    return (
        '<div style="border-top:1px solid #EAE8E2;padding-top:6px;margin-top:12px;'
        'text-align:center;font-family:Inter,Arial,sans-serif;font-size:9.5px;color:#5A5E5C;">'
        f'<b>{p["company_name"]}</b> (Est. {p["established_year"]}) &mdash; {p["full_address"]} '
        f'| WA {p["whatsapp"]} | IG {p["instagram"]} | FB {p["facebook"]}'
        '</div>'
    )


def _ensure_company_profile_and_letterhead():
    """Synchronize official Company contact profile, Medan Address, and default Print Letter Head."""
    p = COMPANY_PROFILE
    lh_name = p["letter_head_name"]
    header_html = build_letterhead_html()
    footer_html = build_letterhead_footer_html()

    if frappe.db.exists("DocType", "Letter Head"):
        if not frappe.db.exists("Letter Head", lh_name):
            frappe.get_doc(
                {
                    "doctype": "Letter Head",
                    "letter_head_name": lh_name,
                    "source": "HTML",
                    "content": header_html,
                    "footer_source": "HTML",
                    "footer": footer_html,
                    "is_default": 1,
                    "disabled": 0,
                }
            ).insert(ignore_permissions=True)
        else:
            frappe.db.set_value(
                "Letter Head",
                lh_name,
                {
                    "source": "HTML",
                    "content": header_html,
                    "footer_source": "HTML",
                    "footer": footer_html,
                    "is_default": 1,
                    "disabled": 0,
                },
                update_modified=False,
            )

    if frappe.db.exists("DocType", "Print Settings"):
        frappe.db.set_single_value("Print Settings", "with_letterhead", 1)

    company = _get_default_company()
    if not company:
        return

    frappe.db.set_value(
        "Company",
        company,
        {
            "default_letter_head": lh_name,
            "phone_no": p["whatsapp"],
            "company_description": (
                f"{p['company_name']} (Est. {p['established_year']}) — {p['tagline']}. "
                f"Workshop: {p['full_address']}. WhatsApp: {p['whatsapp']}, "
                f"Instagram: {p['instagram']}, Facebook: {p['facebook']}."
            ),
        },
        update_modified=False,
    )

    if frappe.db.exists("DocType", "Address"):
        addr_title = f"{company} - Workshop Medan"
        existing_addr = frappe.db.get_value("Address", {"address_title": addr_title}, "name")
        if not existing_addr:
            frappe.get_doc(
                {
                    "doctype": "Address",
                    "address_title": addr_title,
                    "address_type": "Office",
                    "address_line1": p["address_line1"],
                    "city": p["city"],
                    "state": p["state"],
                    "country": p["country"],
                    "phone": p["whatsapp"],
                    "is_primary_address": 1,
                    "is_shipping_address": 1,
                    "links": [{"link_doctype": "Company", "link_name": company}],
                }
            ).insert(ignore_permissions=True)


def _get_default_company() -> str | None:
    if frappe.db.exists("Company", COMPANY_NAME):
        return COMPANY_NAME
    return frappe.db.get_single_value("Global Defaults", "default_company")

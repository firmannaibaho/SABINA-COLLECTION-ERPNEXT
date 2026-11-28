# SABINA ERP — Technical & Test Documentation

## 1. Architecture Overview
- **Custom Frappe Application:** `sabina_erp` (completely isolated from core `frappe` and `erpnext`).
- **Color Palette (WCAG 2.1 Level AA Verified):**
  - Deep Teal `#0D5550` (8.55:1 on white)
  - Terracotta `#B9684D` (accent / focus rings)
  - Warm Cream `#FAF7F0` (workspace canvas)
  - Charcoal `#292B2A` (13.4:1 on Warm Cream)
  - Soft Gray `#EAE8E2` (borders & cards)

## 2. Custom DocTypes & Standard Extensions
- **Custom DocTypes:**
  1. `Sabina Sample Approval` (Submittable, Owner-only ACC workflow, syncs to Sales Order)
  2. `Sabina Piecework Payout` + `Sabina Piecework Payout Item` (Submittable, QC-before-cash SoD, auto Cash Journal Entry)
  3. `Sabina Production Waste Entry` (Tracks Ulos/leather scrap & upcycling disposition)
- **Custom Script Reports:**
  1. `Sabina HPP Per Order` (Live COGM, HPP/unit, Gross Margin %)
  2. `Sabina Reseller Receivables` (Credit limits, outstanding balances, utilization %)
- **Live Executive Dashboard API (`sabina_erp/api/dashboards.py`):**
  - `get_crm_dashboard`, `get_scm_dashboard`, `get_hrm_dashboard`, `get_sales_dashboard`, `get_accounting_dashboard` (Owner/Auditor only).

## 3. Server-Side Hooks (`hooks.py`)
| ERPNext DocType | Event | Controller | Control Purpose |
| :--- | :--- | :--- | :--- |
| `Customer` | `validate` | `crm.validate_customer` | Phone normalization, duplicate guard, tier Price List, Reseller credit limit |
| `Sales Order` | `validate` | `sales.validate_sales_order` | Channel required, Admin <=5% discount SoD, Reseller credit check, Custom DP 30% |
| `Delivery Note` | `validate` | `sales.validate_delivery_note` | Mandatory & unique AWB (Nomor Resi) for Lion Parcel / Cargo |
| `Sales Invoice` | `validate` | `sales.validate_sales_return` | Owner-only Sales Return / Credit Note authorization |
| `Purchase Order` | `validate` | `scm.validate_purchase_order` | Ulos Rp25k–Rp3.5M price check, PO > Rp5M Owner approval |
| `Purchase Receipt` | `validate` | `scm.validate_purchase_receipt` | 3-way matching over-receipt guard (max 105%) |
| `Work Order` | `validate` | `manufacturing.validate_work_order` | Blocks custom mass production until Sample ACC + DP Verified |
| `Stock Entry` | `validate` | `manufacturing.validate_stock_entry` | Non-negative waste & piecework labor validation |
| `Payment Entry` | `validate`, `on_submit` | `accounting.*` | Blocks personal accounts; syncs verified DP to Sales Order |

## 4. Automated Test Coverage Matrix
| Suite | Scope Verified |
| :--- | :--- |
| `test_iteration_1_scaffold.py` | Frappe app structure, `hooks.py`, brand CSS palette, `docker-compose.yml` |
| `test_iteration_2_master_data.py` | Roles/Custom Fields fixtures, 12 catalog items, 6 Ulos variants, 3–5d lead time, RBAC SoD |
| `test_iteration_3_crm_sales.py` | Phone normalization, Price Lists, discount SoD, reseller credit, custom DP, AWB, returns |
| `test_iteration_4_scm.py` | PO > Rp5M SoD, Ulos price bounds, 105% over-receipt guard, dynamic reorder alerts |
| `test_iteration_5_hrm.py` | Piecework Payout schema, wage calc, QC-before-cash SoD, high-season tailor load |
| `test_iteration_6_manufacturing.py` | Sample ACC Owner-only, Work Order production gate, waste entry, automatic HPP |
| `test_iteration_7_accounting.py` | Personal account block, P&L & Cash Flow summary, HPP & Receivables reports |
| `test_iteration_8_dashboards_ui.py` | WCAG 2.1 AA luminance contrast math, Workspace/Page JSON, Accounting RBAC |
| `test_iteration_9_security.py` | API token format, 60 req/min rate limiter, SQL/traceback sanitization, Workflows & hooks |
| `test_iteration_10_e2e_workflows.py` | Full 14-step Custom B2B Order E2E + Inventory Reorder & Procurement E2E |

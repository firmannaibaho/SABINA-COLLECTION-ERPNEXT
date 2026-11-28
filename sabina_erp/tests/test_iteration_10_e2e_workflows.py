"""
Iteration 10 End-to-End Business Workflow Verification Tests for SABINA ERP.
Simulates the complete 14-step Custom B2B Order lifecycle and Inventory/Financial workflows.
"""

from __future__ import annotations

import types
import unittest

from sabina_erp.controllers.accounting import summarize_financials, validate_payment_entry
from sabina_erp.controllers.crm import SabinaValidationError, validate_customer
from sabina_erp.controllers.manufacturing import calculate_hpp, validate_stock_entry, validate_work_order
from sabina_erp.controllers.sales import sync_dp_status, validate_delivery_note, validate_sales_order
from sabina_erp.controllers.scm import evaluate_reorder_alerts, validate_purchase_order, validate_purchase_receipt
from sabina_erp.sabina_erp.doctype.sabina_piecework_payout.sabina_piecework_payout import (
    compute_piecework_totals,
    validate_qc_before_payout,
)
from sabina_erp.sabina_erp.doctype.sabina_production_waste_entry.sabina_production_waste_entry import (
    validate_waste_entry,
)
from sabina_erp.sabina_erp.doctype.sabina_sample_approval.sabina_sample_approval import (
    validate_sample_approval_doc,
)


def make_doc(**kwargs):
    return types.SimpleNamespace(**kwargs)


class TestIteration10EndToEndWorkflows(unittest.TestCase):
    def test_full_14_step_custom_b2b_order_lifecycle(self):
        # Step 1: Register B2B Institutional Customer
        customer = make_doc(
            name="Bank Sumut Medan",
            custom_tipe_kemitraan="Instansi B2B",
            custom_plafon_kredit=0,
            mobile_no="081260001122",
            customer_group="",
        )
        validate_customer(customer)
        self.assertEqual(customer.default_price_list, "B2B Instansi Price List")

        # Step 2: Admin creates Custom Sales Order (100 seminar bags @ Rp 150.000 = Rp 15.000.000)
        so = make_doc(
            name="SAL-ORD-2026-00100",
            customer=customer.name,
            custom_channel_penjualan="Offline Workshop",
            custom_is_custom_order=1,
            custom_customer_specifications="100x Tas Seminar Drill + Ulos Sadum + Bordir Logo Bank Sumut",
            custom_status_sampel="Not Required",
            custom_nominal_dp=0,
            custom_dp_paid_amount=0,
            custom_dp_status="Unpaid",
            custom_owner_approved=0,
            additional_discount_percentage=0,
            grand_total=15_000_000,
            items=[make_doc(item_code="CAT-012", qty=100, rate=150_000)],
        )
        validate_sales_order(so, user_roles=["Sabina Admin"])
        self.assertEqual(so.custom_status_sampel, "Pending Sample")
        self.assertEqual(so.custom_nominal_dp, 4_500_000.0)

        # Step 3: Create 1-unit Sample Production Work Order
        sample_wo = make_doc(qty=1, custom_is_sample_wo=1, sales_order=so.name)
        validate_work_order(sample_wo)

        # Step 4-5: Deliver sample & Owner approves ACC
        sample = make_doc(
            name="SMP-2026-00010",
            sales_order_ref=so.name,
            ekspedisi_sampel="Kurir Lokal Medan",
            status_persetujuan="Sample Approved",
        )
        with self.assertRaises(SabinaValidationError):
            validate_sample_approval_doc(sample, user_roles=["Sabina Admin"])
        validate_sample_approval_doc(sample, user_roles=["Sabina Owner"])
        so.custom_status_sampel = "Sample Approved"
        so.custom_sample_approval = sample.name

        # Step 6: Record 30% Down Payment (Rp 4.500.000) into Business Account
        dp_payment = make_doc(paid_amount=4_500_000, paid_from="Bank B2B Client", paid_to="Bank Operasional Sabina - SC")
        validate_payment_entry(dp_payment)
        so.custom_dp_paid_amount = 4_500_000
        sync_dp_status(so)
        self.assertEqual(so.custom_dp_status, "DP Verified")

        # Step 7-8: Release Full Mass Production Work Order (100 units)
        mass_wo = make_doc(
            name="MFG-WO-2026-00100",
            qty=100,
            custom_is_sample_wo=0,
            sales_order=so.name,
            custom_sample_approval_ref=None,
        )
        validate_work_order(
            mass_wo,
            sales_order_info={
                "custom_is_custom_order": 1,
                "custom_status_sampel": so.custom_status_sampel,
                "custom_dp_status": so.custom_dp_status,
                "custom_sample_approval": so.custom_sample_approval,
            },
        )
        self.assertEqual(mass_wo.custom_sample_approval_ref, sample.name)

        # Step 9-10: Material consumption, Waste Entry, and Piecework Payout QC & Cash Voucher
        waste = make_doc(work_order_ref=mass_wo.name, kuantitas_limbah=3.2)
        validate_waste_entry(waste)
        stock_entry = make_doc(custom_sisa_limbah_qty=3.2, custom_upah_borongan_total=2_400_000)
        validate_stock_entry(stock_entry)

        payout = make_doc(
            rincian_pengerjaan=[make_doc(work_order_ref=mass_wo.name, item_tas="CAT-012", qty_selesai=100, tarif_upah_per_unit=24_000, total_upah=0)],
            qc_verified_by="lead.tailor@sabinacollection.id",
        )
        qty_done, wage_total = compute_piecework_totals(payout)
        validate_qc_before_payout(payout)
        self.assertEqual(qty_done, 100)
        self.assertEqual(wage_total, 2_400_000.0)

        # Step 11: Final Settlement Payment (Rp 10.500.000)
        final_payment = make_doc(paid_amount=10_500_000, paid_from="Bank B2B Client", paid_to="Bank Operasional Sabina - SC")
        validate_payment_entry(final_payment)
        so.custom_dp_paid_amount += 10_500_000
        sync_dp_status(so)
        self.assertEqual(so.custom_dp_status, "Paid in Full")

        # Step 12-13: Delivery Note with Lion Parcel AWB & Real Shipping Cost
        dn = make_doc(custom_ekspedisi="Lion Parcel", custom_nomor_resi="lp-b2b-2026001", custom_ongkos_kirim_riil=175_000)
        validate_delivery_note(dn, existing_awb_doc="")
        self.assertEqual(dn.custom_nomor_resi, "LP-B2B-2026001")

        # Step 14: HPP & Financial Reporting Verification
        hpp = calculate_hpp(
            direct_material_cost=6_000_000,
            direct_piecework_labor=wage_total,
            produced_qty=100,
            overhead_cost=600_000,
            selling_revenue=15_000_000,
        )
        self.assertEqual(hpp["hpp_per_unit"], 90_000.0)
        self.assertEqual(hpp["gross_margin_pct"], 40.0)

        fin = summarize_financials(
            sales_revenue=15_000_000,
            cogs_material=6_000_000,
            piecework_wages=wage_total,
            operating_expenses=600_000 + 175_000,
            cash_inflows=15_000_000,
            cash_outflows=6_000_000 + wage_total + 775_000,
            outstanding_receivables=0,
        )
        self.assertEqual(fin["net_profit"], 5_825_000.0)
        self.assertEqual(fin["net_cash_flow"], 5_825_000.0)

    def test_inventory_procurement_and_reorder_workflow(self):
        alerts = evaluate_reorder_alerts(
            [
                {
                    "item_code": "RM-ULOS-SADUM",
                    "item_name": "Kain Ulos Sadum Lama",
                    "warehouse": "Gudang Bahan Baku Ulos - SC",
                    "actual_qty": 3,
                    "reorder_level": 8,
                    "reorder_qty": 15,
                    "lead_time_days": 4,
                    "avg_daily_consumption": 2,
                }
            ]
        )
        self.assertEqual(len(alerts), 1)
        po = make_doc(
            grand_total=1_800_000,
            custom_owner_approved=0,
            items=[make_doc(item_code="RM-ULOS-SADUM", qty=15, rate=120_000)],
        )
        validate_purchase_order(po, user_roles=["Sabina Admin"])
        pr = make_doc(items=[make_doc(item_code="RM-ULOS-SADUM", qty=15, purchase_order_item="POI-SADUM-1")])
        validate_purchase_receipt(pr, po_qty_map={"POI-SADUM-1": 15})


if __name__ == "__main__":
    unittest.main()

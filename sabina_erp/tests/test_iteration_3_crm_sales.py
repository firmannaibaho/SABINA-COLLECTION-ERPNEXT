"""Iteration 3 verification tests: CRM segmentation, multi-channel sales, SoD, DP, AWB, and returns."""

from __future__ import annotations

import types
import unittest

from sabina_erp.controllers.crm import (
    DEFAULT_RESELLER_CREDIT_LIMIT,
    SabinaValidationError,
    normalize_indonesian_phone,
    resolve_price_list_for_partnership,
    validate_customer,
)
from sabina_erp.controllers.sales import (
    validate_delivery_note,
    validate_sales_order,
    validate_sales_return,
)


def make_doc(**kwargs):
    return types.SimpleNamespace(**kwargs)


class TestIteration3CrmAndSales(unittest.TestCase):
    def test_phone_normalization(self):
        self.assertEqual(normalize_indonesian_phone("0812-3456-7890"), "+6281234567890")
        self.assertEqual(normalize_indonesian_phone("6281234567890"), "+6281234567890")
        self.assertEqual(normalize_indonesian_phone("+62 812 3456"), "+628123456")

    def test_customer_segmentation_and_price_list(self):
        self.assertEqual(resolve_price_list_for_partnership("Retail"), "Standard Selling (Retail)")
        self.assertEqual(resolve_price_list_for_partnership("Reseller"), "Reseller Price List")
        self.assertEqual(resolve_price_list_for_partnership("Dropshipper"), "Dropshipper Price List")
        self.assertEqual(resolve_price_list_for_partnership("Instansi B2B"), "B2B Instansi Price List")

        cust = make_doc(custom_tipe_kemitraan="Reseller", custom_plafon_kredit=0, mobile_no="081377778888", customer_group="")
        validate_customer(cust)
        self.assertEqual(cust.default_price_list, "Reseller Price List")
        self.assertEqual(cust.custom_plafon_kredit, DEFAULT_RESELLER_CREDIT_LIMIT)
        self.assertEqual(cust.mobile_no, "+6281377778888")

    def test_sales_order_discount_sod_and_owner_override(self):
        so = make_doc(
            custom_channel_penjualan="WhatsApp",
            items=[make_doc(item_code="CAT-001", qty=2, rate=135000)],
            grand_total=270000,
            additional_discount_percentage=12.0,
            custom_owner_approved=0,
            custom_is_custom_order=0,
            custom_nominal_dp=0,
            custom_dp_paid_amount=0,
        )
        # Admin blocked above 10% (Bab V Tabel 5.11)
        with self.assertRaises(SabinaValidationError):
            validate_sales_order(so, user_roles=["Sabina Admin"])

        # Allowed with Owner override
        so.custom_owner_approved = 1
        validate_sales_order(so, user_roles=["Sabina Admin"])

    def test_reseller_credit_limit_enforcement(self):
        so = make_doc(
            custom_channel_penjualan="WhatsApp",
            items=[make_doc(item_code="CAT-005", qty=5, rate=320000)],
            grand_total=1_600_000,
            additional_discount_percentage=0,
            custom_owner_approved=0,
            custom_is_custom_order=0,
            custom_nominal_dp=0,
            custom_dp_paid_amount=0,
        )
        # Existing receivable 1,000,000 + 1,600,000 > 2,000,000 limit
        with self.assertRaises(SabinaValidationError):
            validate_sales_order(
                so,
                user_roles=["Sabina Admin"],
                customer_tipe="Reseller",
                customer_credit_limit=2_000_000,
                outstanding_receivable=1_000_000,
            )

        # Owner can override
        validate_sales_order(
            so,
            user_roles=["Sabina Owner"],
            customer_tipe="Reseller",
            customer_credit_limit=2_000_000,
            outstanding_receivable=1_000_000,
        )

    def test_custom_order_dp_and_sample_initialization(self):
        so = make_doc(
            custom_channel_penjualan="Offline Workshop",
            items=[make_doc(item_code="CAT-012", qty=100, rate=150000)],
            grand_total=15_000_000,
            additional_discount_percentage=0,
            custom_owner_approved=0,
            custom_is_custom_order=1,
            custom_customer_specifications="Tas seminar Bank Sumut logo bordir + Ulos Sadum",
            custom_status_sampel="Not Required",
            custom_nominal_dp=0,
            custom_dp_paid_amount=4_500_000,
        )
        validate_sales_order(so, user_roles=["Sabina Admin"])
        self.assertEqual(so.custom_status_sampel, "Pending Sample")
        self.assertEqual(so.custom_nominal_dp, 4_500_000.0)
        self.assertEqual(so.custom_dp_status, "DP Verified")

    def test_delivery_note_awb_required_and_unique(self):
        dn = make_doc(custom_ekspedisi="Lion Parcel", custom_nomor_resi="", custom_ongkos_kirim_riil=25000)
        with self.assertRaises(SabinaValidationError):
            validate_delivery_note(dn)

        dn.custom_nomor_resi = " lp-998877 "
        validate_delivery_note(dn, existing_awb_doc="")
        self.assertEqual(dn.custom_nomor_resi, "LP-998877")

        # Duplicate AWB rejected
        with self.assertRaises(SabinaValidationError):
            validate_delivery_note(dn, existing_awb_doc="MAT-DN-2026-00001")

    def test_sales_return_requires_owner(self):
        ret = make_doc(is_return=1)
        with self.assertRaises(SabinaValidationError):
            validate_sales_return(ret, user_roles=["Sabina Admin"])
        validate_sales_return(ret, user_roles=["Sabina Owner"])

    def test_admin_cannot_bypass_discount_via_item_amount_or_self_approval(self):
        # Line-item discount > 10% blocked for Admin
        so_item_disc = make_doc(
            custom_channel_penjualan="WhatsApp",
            items=[make_doc(item_code="CAT-001", qty=2, rate=135000, discount_percentage=20.0)],
            grand_total=216000,
            additional_discount_percentage=0,
            discount_amount=0,
            custom_owner_approved=0,
            custom_is_custom_order=0,
            custom_nominal_dp=0,
            custom_dp_paid_amount=0,
        )
        with self.assertRaises(SabinaValidationError):
            validate_sales_order(so_item_disc, user_roles=["Sabina Admin"])

        # Flat discount_amount > 10% blocked for Admin
        so_amt_disc = make_doc(
            custom_channel_penjualan="WhatsApp",
            items=[make_doc(item_code="CAT-001", qty=2, rate=135000)],
            total=270000,
            grand_total=216000,
            additional_discount_percentage=0,
            discount_amount=54000,  # 20%
            custom_owner_approved=0,
            custom_is_custom_order=0,
            custom_nominal_dp=0,
            custom_dp_paid_amount=0,
        )
        with self.assertRaises(SabinaValidationError):
            validate_sales_order(so_amt_disc, user_roles=["Sabina Admin"])

        # Admin attempting to self-check custom_owner_approved (0 -> 1) blocked
        so_self_approve = make_doc(
            custom_channel_penjualan="WhatsApp",
            items=[make_doc(item_code="CAT-001", qty=2, rate=135000)],
            grand_total=270000,
            additional_discount_percentage=15.0,
            custom_owner_approved=1,
            custom_is_custom_order=0,
            custom_nominal_dp=0,
            custom_dp_paid_amount=0,
        )
        with self.assertRaises(SabinaValidationError):
            validate_sales_order(so_self_approve, user_roles=["Sabina Admin"], previous_owner_approved=0)

    def test_delivery_note_return_requires_owner(self):
        dn_ret = make_doc(
            is_return=1,
            custom_ekspedisi="Diambil di Workshop",
            custom_nomor_resi="",
            custom_ongkos_kirim_riil=0,
        )
        with self.assertRaises(SabinaValidationError):
            validate_delivery_note(dn_ret, user_roles=["Sabina Admin"])
        validate_delivery_note(dn_ret, user_roles=["Sabina Owner"])


if __name__ == "__main__":
    unittest.main()

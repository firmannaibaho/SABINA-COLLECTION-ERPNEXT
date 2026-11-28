frappe.ui.form.on("Sabina Piecework Payout", {
    refresh(frm) {
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__("Print Cash Voucher"), () => {
                frm.print_doc();
            });
        }
    },
});

frappe.ui.form.on("Sabina Piecework Payout Item", {
    qty_selesai(frm, cdt, cdn) {
        sabina_recalc_payout(frm, cdt, cdn);
    },
    tarif_upah_per_unit(frm, cdt, cdn) {
        sabina_recalc_payout(frm, cdt, cdn);
    },
});

function sabina_recalc_payout(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    frappe.model.set_value(cdt, cdn, "total_upah", (row.qty_selesai || 0) * (row.tarif_upah_per_unit || 0));
    let totalQty = 0;
    let totalUpah = 0;
    (frm.doc.rincian_pengerjaan || []).forEach((r) => {
        totalQty += r.qty_selesai || 0;
        totalUpah += (r.qty_selesai || 0) * (r.tarif_upah_per_unit || 0);
    });
    frm.set_value("total_qty_selesai", totalQty);
    frm.set_value("total_nominal_upah", totalUpah);
}

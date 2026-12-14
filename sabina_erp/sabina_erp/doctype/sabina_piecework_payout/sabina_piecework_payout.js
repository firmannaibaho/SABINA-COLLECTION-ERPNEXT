const PAYOUT_API_BASE =
    "sabina_erp.sabina_erp.doctype.sabina_piecework_payout.sabina_piecework_payout";

frappe.ui.form.on("Sabina Piecework Payout", {
    refresh(frm) {
        if (frm.doc.docstatus === 0) {
            frm.add_custom_button(__("Ambil WO Selesai"), () => {
                sabina_fetch_unpaid_wos(frm, true);
            });
        }
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__("Print Cash Voucher"), () => {
                frm.print_doc();
            });
        }
    },

    penjahit(frm) {
        if (frm.doc.docstatus === 0 && frm.doc.penjahit && !(frm.doc.rincian_pengerjaan || []).length) {
            sabina_fetch_unpaid_wos(frm, false);
        }
    },
});

frappe.ui.form.on("Sabina Piecework Payout Item", {
    work_order_ref(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (!row || !row.work_order_ref) return;
        frappe.call({
            method: `${PAYOUT_API_BASE}.get_work_order_piecework_detail`,
            args: { work_order: row.work_order_ref },
            callback(r) {
                const d = r.message || {};
                if (!d.item_tas) return;
                frappe.model.set_value(cdt, cdn, "item_tas", d.item_tas);
                frappe.model.set_value(cdt, cdn, "qty_selesai", d.qty_selesai);
                frappe.model.set_value(cdt, cdn, "tarif_upah_per_unit", d.tarif_upah_per_unit);
                sabina_recalc_payout(frm, cdt, cdn);
            },
        });
    },
    qty_selesai(frm, cdt, cdn) {
        sabina_recalc_payout(frm, cdt, cdn);
    },
    tarif_upah_per_unit(frm, cdt, cdn) {
        sabina_recalc_payout(frm, cdt, cdn);
    },
});

function sabina_fetch_unpaid_wos(frm, notifyWhenEmpty) {
    if (!frm.doc.penjahit) {
        if (notifyWhenEmpty) {
            frappe.msgprint(__("Pilih Penjahit Borongan terlebih dahulu."));
        }
        return;
    }
    frappe.call({
        method: `${PAYOUT_API_BASE}.get_unpaid_completed_work_orders`,
        args: {
            penjahit: frm.doc.penjahit,
            periode_mulai: frm.doc.periode_mulai || null,
            periode_selesai: frm.doc.periode_selesai || null,
            exclude_payout: frm.is_new() ? null : frm.doc.name,
        },
        callback(r) {
            const rows = r.message || [];
            if (!rows.length) {
                if (notifyWhenEmpty) {
                    frappe.show_alert({
                        message: __("Tidak ada Work Order selesai yang belum dibayar untuk penjahit ini."),
                        indicator: "orange",
                    });
                }
                return;
            }
            frm.clear_table("rincian_pengerjaan");
            let totalQty = 0;
            let totalUpah = 0;
            rows.forEach((item) => {
                const child = frm.add_child("rincian_pengerjaan");
                child.work_order_ref = item.work_order_ref;
                child.item_tas = item.item_tas;
                child.qty_selesai = item.qty_selesai;
                child.tarif_upah_per_unit = item.tarif_upah_per_unit;
                child.total_upah = item.total_upah;
                totalQty += item.qty_selesai || 0;
                totalUpah += item.total_upah || 0;
            });
            frm.set_value("total_qty_selesai", totalQty);
            frm.set_value("total_nominal_upah", totalUpah);
            frm.refresh_field("rincian_pengerjaan");
            frappe.show_alert({
                message: __("{0} Work Order selesai berhasil ditarik otomatis.", [rows.length]),
                indicator: "green",
            });
        },
    });
}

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

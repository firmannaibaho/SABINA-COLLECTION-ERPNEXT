frappe.ui.form.on("Delivery Note", {
    custom_nomor_resi(frm) {
        if (frm.doc.custom_nomor_resi) {
            frm.set_value(
                "custom_nomor_resi",
                frm.doc.custom_nomor_resi.trim().toUpperCase()
            );
        }
    },
    validate(frm) {
        const needsAwb = ["Lion Parcel", "Kargo Darat/Udara", "Kurir Lokal Medan"];
        if (needsAwb.includes(frm.doc.custom_ekspedisi) && !frm.doc.custom_nomor_resi) {
            frappe.msgprint({
                title: __("Nomor Resi Wajib Diisi"),
                indicator: "red",
                message: __("Masukkan Nomor Resi (AWB) sebelum menyimpan Delivery Note untuk {0}.", [
                    frm.doc.custom_ekspedisi,
                ]),
            });
            frappe.validated = false;
        }
    },
});

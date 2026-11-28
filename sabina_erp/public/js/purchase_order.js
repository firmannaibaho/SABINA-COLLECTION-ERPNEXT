frappe.ui.form.on("Purchase Order", {
    refresh(frm) {
        if (frm.doc.grand_total > 5000000 && !frm.doc.custom_owner_approved) {
            frm.dashboard.add_indicator(
                __("Requires Sabina Owner Approval (> Rp 5.000.000)"),
                "orange"
            );
        } else if (frm.doc.custom_owner_approved) {
            frm.dashboard.add_indicator(__("Owner Approved"), "green");
        }
    },
});

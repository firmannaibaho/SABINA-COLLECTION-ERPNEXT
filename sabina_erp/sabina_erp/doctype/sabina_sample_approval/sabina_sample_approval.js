frappe.ui.form.on("Sabina Sample Approval", {
    refresh(frm) {
        const colors = {
            "Sample Approved": "green",
            "Sample Sent": "blue",
            "Sample Revision": "orange",
            Rejected: "red",
        };
        frm.dashboard.add_indicator(
            __("Status: {0}", [frm.doc.status_persetujuan || "Draft"]),
            colors[frm.doc.status_persetujuan] || "yellow"
        );
    },
});

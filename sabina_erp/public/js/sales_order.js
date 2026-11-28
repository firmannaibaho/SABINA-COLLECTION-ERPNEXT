frappe.ui.form.on("Sales Order", {
    refresh(frm) {
        if (frm.doc.custom_is_custom_order) {
            const status = frm.doc.custom_status_sampel || "Pending Sample";
            const colorMap = {
                "Sample Approved": "green",
                "Sample Sent": "blue",
                "Sample Revision": "orange",
                Rejected: "red",
            };
            frm.dashboard.add_indicator(
                __("Sample Status: {0}", [status]),
                colorMap[status] || "yellow"
            );

            if (!frm.is_new() && !frm.doc.custom_sample_approval) {
                frm.add_custom_button(__("Create Sample Approval"), () => {
                    frappe.new_doc("Sabina Sample Approval", {
                        sales_order_ref: frm.doc.name,
                        customer: frm.doc.customer,
                        catatan_spesifikasi: frm.doc.custom_customer_specifications,
                    });
                }, __("Sabina Actions"));
            }
        }

        if (frm.doc.custom_dp_status) {
            const dpColors = {
                "Paid in Full": "green",
                "DP Verified": "blue",
                "Partial DP": "orange",
                Unpaid: "red",
            };
            frm.dashboard.add_indicator(
                __("DP Status: {0}", [frm.doc.custom_dp_status]),
                dpColors[frm.doc.custom_dp_status] || "gray"
            );
        }
    },

    customer(frm) {
        if (!frm.doc.customer) return;
        frappe.db.get_value(
            "Customer",
            frm.doc.customer,
            ["custom_tipe_kemitraan", "default_price_list"],
            (r) => {
                if (r && r.default_price_list) {
                    frm.set_value("selling_price_list", r.default_price_list);
                }
            }
        );
    },

    custom_is_custom_order(frm) {
        if (frm.doc.custom_is_custom_order && frm.doc.grand_total) {
            const min_dp = Math.round(frm.doc.grand_total * 0.3);
            if (!frm.doc.custom_nominal_dp || frm.doc.custom_nominal_dp < min_dp) {
                frm.set_value("custom_nominal_dp", min_dp);
            }
        }
    },
});

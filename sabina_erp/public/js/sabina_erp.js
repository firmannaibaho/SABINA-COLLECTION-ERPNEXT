/**
 * SABINA ERP — Global Desk Namespace & Accessibility Helpers
 */
window.sabina_erp = window.sabina_erp || {};

sabina_erp.VERSION = "0.1.0";
sabina_erp.BRAND = {
    name: "SABINA ERP",
    colors: {
        deepTeal: "#0D5550",
        terracotta: "#B9684D",
        warmCream: "#FAF7F0",
        charcoal: "#292B2A",
        softGray: "#EAE8E2",
    },
};

sabina_erp.format_idr = function (amount) {
    const value = Number(amount || 0);
    return new Intl.NumberFormat("id-ID", {
        style: "currency",
        currency: "IDR",
        minimumFractionDigits: 0,
        maximumFractionDigits: 0,
    }).format(value);
};

if (typeof frappe !== "undefined" && frappe.ready) {
    frappe.ready(function () {
        document.title = document.title.replace("ERPNext", "SABINA ERP");
    });
}

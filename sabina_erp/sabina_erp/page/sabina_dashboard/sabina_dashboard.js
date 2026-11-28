frappe.pages["sabina-dashboard"].on_page_load = function (wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: __("SABINA ERP — Live Enterprise Dashboard"),
        single_column: true,
    });

    const tabs = [
        { id: "sales", label: "Marketing & Sales", method: "sabina_erp.api.dashboards.get_sales_dashboard" },
        { id: "crm", label: "CRM", method: "sabina_erp.api.dashboards.get_crm_dashboard" },
        { id: "scm", label: "SCM & Inventory", method: "sabina_erp.api.dashboards.get_scm_dashboard" },
        { id: "hrm", label: "HRM & Tailors", method: "sabina_erp.api.dashboards.get_hrm_dashboard" },
        { id: "accounting", label: "Accounting & HPP", method: "sabina_erp.api.dashboards.get_accounting_dashboard" },
    ];

    const $container = $(`
        <div class="sabina-dashboard-root" style="padding: 16px;">
            <div role="tablist" aria-label="SABINA ERP Modules" class="sabina-tabs" style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:20px;"></div>
            <div id="sabina-dashboard-panel" role="tabpanel" aria-live="polite"></div>
        </div>
    `).appendTo(page.body);

    const $tabList = $container.find(".sabina-tabs");
    const $panel = $container.find("#sabina-dashboard-panel");

    tabs.forEach((tab, idx) => {
        const $btn = $(`
            <button role="tab" aria-selected="${idx === 0}" class="btn ${idx === 0 ? "btn-primary" : "btn-default"}" data-tab="${tab.id}">
                ${frappe.utils.escape_html(tab.label)}
            </button>
        `);
        $btn.on("click", () => {
            $tabList.find("button").removeClass("btn-primary").addClass("btn-default").attr("aria-selected", "false");
            $btn.removeClass("btn-default").addClass("btn-primary").attr("aria-selected", "true");
            loadTab(tab);
        });
        $tabList.append($btn);
    });

    function loadTab(tab) {
        $panel.html(`<p class="text-muted">${__("Memuat data live ERPNext...")}</p>`);
        frappe.call({
            method: tab.method,
            callback(r) {
                const data = r.message || {};
                const cards = Object.entries(data)
                    .filter(([, v]) => typeof v !== "object")
                    .map(
                        ([k, v]) => `
                        <div class="widget number-widget-box" style="padding:16px;min-width:200px;flex:1;">
                            <div class="widget-head"><div class="widget-title">${frappe.utils.escape_html(k.replace(/_/g, " ").toUpperCase())}</div></div>
                            <div class="number" style="font-size:24px;font-weight:700;margin-top:8px;">
                                ${typeof v === "number" && k.match(/revenue|sales|profit|cost|flow|valuation|receivables|expenses|hpp/) ? sabina_erp.format_idr(v) : frappe.utils.escape_html(String(v))}
                            </div>
                        </div>`
                    )
                    .join("");
                $panel.html(`<div style="display:flex;gap:14px;flex-wrap:wrap;">${cards || "<p>No metrics yet.</p>"}</div>`);
            },
            error() {
                $panel.html(`<div class="alert alert-warning">${__("Anda tidak memiliki izin untuk melihat dashboard ini atau terjadi kesalahan.")}</div>`);
            },
        });
    }

    loadTab(tabs[0]);
};

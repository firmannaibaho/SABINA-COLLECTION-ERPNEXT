/**
 * SABINA ERP — Executive Dashboard Page (Pixel-Aligned with Figma Design System)
 * Clean production UI (no academic chapter numbers) featuring the 240px left
 * Workspace Sidebar, Warm Cream canvas, Deep Teal & Terracotta tokens, and
 * 100% live MariaDB queries across CRM, SCM, HRM, Marketing & Sales, and Accounting.
 */
frappe.pages["sabina-dashboard"].on_page_load = function (wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: __("SABINA ERP"),
        single_column: true,
    });

    // Inject self-contained Figma token styles so UI never falls back to unstyled HTML
    if (!document.getElementById("sabina-figma-styles")) {
        const styleEl = document.createElement("style");
        styleEl.id = "sabina-figma-styles";
        styleEl.textContent = `
            .sabina-shell { display:flex; min-height:calc(100vh - 110px); background:#FAF7F0; border:1px solid #EAE8E2; border-radius:12px; overflow:hidden; font-family:Inter,system-ui,-apple-system,sans-serif; color:#292B2A; }
            .sabina-sidebar { width:240px; flex-shrink:0; background:#FFFFFF; border-right:1px solid #EAE8E2; padding:22px 14px; display:flex; flex-direction:column; gap:6px; }
            .sabina-sidebar-title { font-size:11px; font-weight:700; color:#5A5E5C; letter-spacing:0.6px; padding:0 12px 8px; text-transform:uppercase; }
            .sabina-nav-item { display:flex; align-items:center; width:100%; text-align:left; border:none; background:transparent; padding:10px 12px; border-radius:8px; font-size:13px; font-weight:500; color:#292B2A; cursor:pointer; transition:background 0.15s; text-decoration:none; }
            .sabina-nav-item:hover { background:#FAF7F0; color:#0D5550; text-decoration:none; }
            .sabina-nav-item[aria-selected="true"] { background:#E0F2F1; color:#0D5550; font-weight:700; }
            .sabina-sidebar-sep { height:1px; background:#EAE8E2; margin:10px 6px; }
            .sabina-main { flex:1; padding:26px 28px; min-width:0; background:#FAF7F0; }
            .sabina-top-bar { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:20px; }
            .sabina-page-title { font-size:22px; font-weight:700; color:#292B2A; margin:0 0 4px; }
            .sabina-page-sub { font-size:12px; color:#5A5E5C; margin:0; }
            .sabina-role-pill { background:#FAF7F0; border:1px solid #EAE8E2; color:#5A5E5C; font-size:12px; font-weight:600; padding:6px 12px; border-radius:6px; }
            .sabina-btn-primary { background:#0D5550 !important; border:1px solid #0D5550 !important; color:#FFFFFF !important; font-size:13px; font-weight:600; padding:10px 18px; border-radius:8px; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; text-decoration:none; min-height:40px; }
            .sabina-btn-primary:hover { background:#093E3A !important; color:#FFFFFF !important; text-decoration:none; }
            .sabina-btn-terracotta { background:#B9684D !important; border:1px solid #B9684D !important; color:#FFFFFF !important; font-size:13px; font-weight:600; padding:10px 18px; border-radius:8px; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; text-decoration:none; min-height:40px; }
            .sabina-kpi-grid { display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:16px; margin-bottom:20px; }
            .sabina-kpi-card { background:#FFFFFF; border:1px solid #EAE8E2; border-radius:10px; padding:18px 20px; display:block; text-decoration:none; color:inherit; transition:border-color 0.15s, box-shadow 0.15s, transform 0.12s; }
            a.sabina-kpi-card:hover { border-color:#0D5550; box-shadow:0 4px 12px rgba(13,85,80,0.08); transform:translateY(-1px); text-decoration:none; color:inherit; }
            .sabina-link { color:#0D5550; font-weight:600; text-decoration:none; }
            .sabina-link:hover { color:#093E3A; text-decoration:underline; }
            .sabina-row-link { text-decoration:none; color:inherit; transition:background 0.15s, border-color 0.15s; border:1px solid transparent; }
            .sabina-row-link:hover { background:#F2ECE0; border-color:#D8D3C8; text-decoration:none; color:inherit; }
            .sabina-bar-link { display:block; text-decoration:none; color:inherit; padding:4px 6px; margin:-4px -6px 9px; border-radius:6px; transition:background 0.15s; }
            .sabina-bar-link:hover { background:#FAF7F0; text-decoration:none; color:inherit; }
            .sabina-mini-btn { background:#0D5550; color:#FFFFFF !important; border:none; border-radius:6px; padding:5px 10px; font-size:11.5px; font-weight:600; cursor:pointer; white-space:nowrap; transition:background 0.15s; }
            .sabina-mini-btn:hover { background:#093E3A; }
            .sabina-table tbody tr.sabina-clickable-row:hover { background:#FAF7F0; }
            .sabina-kpi-label { font-size:11px; font-weight:600; text-transform:uppercase; color:#5A5E5C; letter-spacing:0.4px; }
            .sabina-kpi-value { font-size:24px; font-weight:700; color:#0D5550; margin:6px 0 4px; font-variant-numeric:tabular-nums; line-height:1.2; }
            .sabina-kpi-value.accent { color:#B9684D; }
            .sabina-kpi-value.danger { color:#A61C1C; }
            .sabina-kpi-value.success { color:#156B45; }
            .sabina-kpi-value.warning { color:#9A5500; }
            .sabina-kpi-sub { font-size:12px; color:#5A5E5C; }
            .sabina-two-col { display:grid; grid-template-columns:repeat(2, minmax(0, 1fr)); gap:20px; margin-bottom:20px; }
            .sabina-card { background:#FFFFFF; border:1px solid #EAE8E2; border-radius:10px; padding:20px 22px; margin-bottom:20px; }
            .sabina-two-col .sabina-card { margin-bottom:0; }
            .sabina-card.innovation { border-left:3px solid #B9684D; }
            .sabina-card-title { font-size:15px; font-weight:700; color:#0D5550; margin:0 0 4px; }
            .sabina-card-sub { font-size:12px; color:#5A5E5C; margin:0 0 14px; }
            .sabina-badge { display:inline-block; padding:4px 10px; border-radius:6px; font-size:12px; font-weight:600; white-space:nowrap; }
            button.sabina-badge { border:1px solid transparent; cursor:pointer; transition:filter 0.15s, transform 0.12s, border-color 0.15s; }
            button.sabina-badge:hover { filter:brightness(0.95); border-color:currentColor; transform:translateY(-1px); }
            .sabina-badge.success { background:#DCFCE7; color:#156B45; }
            .sabina-badge.warning { background:#FEF3C7; color:#9A5500; }
            .sabina-badge.danger  { background:#FEE2E2; color:#A61C1C; }
            .sabina-badge.info    { background:#E0F2F1; color:#0D5550; }
            .sabina-list-row { display:flex; justify-content:space-between; align-items:center; gap:12px; background:#FAF7F0; padding:10px 14px; border-radius:8px; margin-bottom:10px; }
            .sabina-list-row:last-child { margin-bottom:0; }
            .sabina-bar-track { width:100%; height:10px; background:#FAF7F0; border-radius:5px; overflow:hidden; margin-top:5px; }
            .sabina-bar-fill { height:100%; border-radius:5px; background:#0D5550; }
            .sabina-bar-fill.terracotta { background:#B9684D; }
            .sabina-bar-fill.success { background:#156B45; }
            .sabina-table { width:100%; border-collapse:collapse; font-size:12.5px; }
            .sabina-table th { background:#FAF7F0; color:#5A5E5C; font-size:11px; font-weight:700; text-transform:uppercase; text-align:left; padding:10px 12px; }
            .sabina-table td { padding:10px 12px; border-bottom:1px solid #EAE8E2; vertical-align:middle; }
            .sabina-kanban { display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:14px; }
            .sabina-kanban-col { background:#FAF7F0; border-radius:8px; padding:12px; }
            .sabina-kanban-hdr { font-size:11px; font-weight:700; color:#0D5550; text-transform:uppercase; margin-bottom:10px; }
            .sabina-kanban-item { background:#FFFFFF; border:1px solid #EAE8E2; border-radius:8px; padding:12px; margin-bottom:10px; }
            .sabina-shell button:focus-visible, .sabina-shell a:focus-visible { outline:3px solid #B9684D; outline-offset:2px; }
            @media (max-width: 1100px) {
                .sabina-kpi-grid { grid-template-columns:repeat(2, minmax(0, 1fr)); }
                .sabina-two-col { grid-template-columns:1fr; }
                .sabina-kanban { grid-template-columns:repeat(2, minmax(0, 1fr)); }
            }
            @media (max-width: 768px) {
                .sabina-shell { flex-direction:column; }
                .sabina-sidebar { width:100%; border-right:none; border-bottom:1px solid #EAE8E2; flex-direction:row; flex-wrap:wrap; }
                .sabina-kpi-grid, .sabina-kanban { grid-template-columns:1fr; }
                .sabina-nav-item, .sabina-btn-primary, .sabina-btn-terracotta { min-height:44px; }
            }
        `;
        document.head.appendChild(styleEl);
    }

    const esc = (v) => frappe.utils.escape_html(String(v == null ? "" : v));
    const idr = (n) => {
        const val = Number(n || 0);
        return new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR", maximumFractionDigits: 0 }).format(val);
    };

    const userRoles = frappe.user_roles || [];
    const isOwnerOrAdminSys = userRoles.includes("Sabina Owner") || userRoles.includes("Administrator") || userRoles.includes("System Manager");
    const canViewAccounting = isOwnerOrAdminSys || userRoles.includes("Sabina Auditor");
    const activeRole = isOwnerOrAdminSys
        ? "Pemilik Usaha"
        : userRoles.includes("Sabina Auditor")
        ? "Auditor (Read-Only)"
        : userRoles.includes("Sabina Admin")
        ? "Admin Operasional"
        : "Sabina User";

    const allTabs = [
        { id: "crm", label: "CRM & Pelanggan", method: "sabina_erp.api.dashboards.get_crm_dashboard", render: renderCrm },
        { id: "scm", label: "SCM & Inventori", method: "sabina_erp.api.dashboards.get_scm_dashboard", render: renderScm },
        { id: "hrm", label: "HRM & Penjahit", method: "sabina_erp.api.dashboards.get_hrm_dashboard", render: renderHrm },
        { id: "sales", label: "Marketing & Sales", method: "sabina_erp.api.dashboards.get_sales_dashboard", render: renderSales },
        { id: "accounting", label: "Akuntansi & HPP", method: "sabina_erp.api.dashboards.get_accounting_dashboard", render: renderAccounting, ownerOnly: true },
    ];
    const tabs = allTabs.filter((t) => !t.ownerOnly || canViewAccounting);

    const $shell = $(`
        <div class="sabina-shell">
            <aside class="sabina-sidebar" aria-label="Navigasi Modul Sabina ERP">
                <div class="sabina-sidebar-title">DASHBOARD</div>
                <div role="tablist" aria-label="Dashboard Modul" class="sabina-tablist" style="display:flex;flex-direction:column;gap:4px;"></div>
                <div class="sabina-sidebar-sep"></div>
                <div class="sabina-sidebar-title">MENU CEPAT</div>
                <a class="sabina-nav-item" href="/app/item/view/image?custom_is_catalog_product=1">Katalog Produk (12 Tas)</a>
                <a class="sabina-nav-item" href="/app/sales-order">Sales Order</a>
                <a class="sabina-nav-item" href="/app/sabina-sample-approval">Sample Approval (ACC)</a>
                <a class="sabina-nav-item" href="/app/work-order">Work Order</a>
                <a class="sabina-nav-item" href="/app/purchase-order">Purchase Order</a>
                <a class="sabina-nav-item" href="/app/delivery-note">Delivery Note</a>
            </aside>
            <section id="sabina-main-panel" class="sabina-main" role="tabpanel" aria-live="polite"></section>
        </div>
    `).appendTo(page.body);

    const $tabList = $shell.find(".sabina-tablist");
    const $panel = $shell.find("#sabina-main-panel");

    tabs.forEach((tab, idx) => {
        const $btn = $(`
            <button type="button" role="tab" id="sabina-tab-${tab.id}" aria-controls="sabina-main-panel"
                    aria-selected="${idx === 0}" tabindex="${idx === 0 ? 0 : -1}" class="sabina-nav-item">
                ${esc(tab.label)}
            </button>
        `);
        $btn.on("click", () => selectTab(idx, false));
        $btn.on("keydown", (e) => {
            if (e.key === "ArrowDown" || e.key === "ArrowRight") {
                e.preventDefault();
                selectTab((idx + 1) % tabs.length, true);
            } else if (e.key === "ArrowUp" || e.key === "ArrowLeft") {
                e.preventDefault();
                selectTab((idx - 1 + tabs.length) % tabs.length, true);
            }
        });
        $tabList.append($btn);
    });

    $panel.on("click", ".sabina-quick-po-btn", function (e) {
        e.preventDefault();
        const $btn = $(this);
        const itemCode = String($btn.attr("data-item") || "");
        const recQty = Number($btn.attr("data-qty") || 1);
        const warehouse = String($btn.attr("data-warehouse") || "");
        const leadDays = Number($btn.attr("data-lead") || 4);
        if (!itemCode) return;

        frappe.db.get_value("Item", itemCode, ["item_name", "stock_uom", "valuation_rate"], (itemInfo) => {
            frappe.model.with_doctype("Purchase Order", () => {
                const doc = frappe.model.get_new_doc("Purchase Order");
                const reqDate = frappe.datetime.add_days(frappe.datetime.get_today(), leadDays);
                doc.schedule_date = reqDate;
                const row = frappe.model.add_child(doc, "Purchase Order Item", "items");
                row.item_code = itemCode;
                row.qty = recQty;
                row.schedule_date = reqDate;
                if (warehouse) row.warehouse = warehouse;
                if (itemInfo) {
                    if (itemInfo.item_name) row.item_name = itemInfo.item_name;
                    if (itemInfo.stock_uom) {
                        row.uom = itemInfo.stock_uom;
                        row.stock_uom = itemInfo.stock_uom;
                        row.conversion_factor = 1;
                    }
                    if (itemInfo.valuation_rate) row.rate = Number(itemInfo.valuation_rate);
                }
                frappe.set_route("Form", "Purchase Order", doc.name);
            });
        });
    });

    function selectTab(idx, focusBtn) {
        $tabList.find("button").each(function (i) {
            $(this).attr("aria-selected", i === idx ? "true" : "false").attr("tabindex", i === idx ? 0 : -1);
            if (i === idx && focusBtn) this.focus();
        });
        loadTab(tabs[idx]);
    }

    function headerBar(title, subtitle, ctaLabel, ctaAction) {
        return `
            <div class="sabina-top-bar">
                <div>
                    <h2 class="sabina-page-title">${esc(title)}</h2>
                    <p class="sabina-page-sub">${esc(subtitle)}</p>
                </div>
                <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
                    <span class="sabina-role-pill">Role: ${esc(activeRole)}</span>
                    ${ctaLabel ? `<button type="button" class="sabina-btn-primary" onclick="${ctaAction}">${esc(ctaLabel)}</button>` : ""}
                </div>
            </div>`;
    }

    function kpiCard(label, value, sub, variant, href) {
        const inner = `
                <div class="sabina-kpi-label">${esc(label)}</div>
                <div class="sabina-kpi-value ${variant || ""}">${esc(value)}</div>
                <div class="sabina-kpi-sub">${esc(sub || "")}</div>`;
        if (href) {
            return `<a class="sabina-kpi-card" href="${href}" title="Buka ${esc(label)}">${inner}</a>`;
        }
        return `<div class="sabina-kpi-card">${inner}</div>`;
    }

    function barRow(label, rightText, pct, fillClass, href) {
        const safePct = Math.max(5, Math.min(100, Math.round(pct || 0)));
        const inner = `
                <div style="display:flex;justify-content:space-between;font-size:12px;gap:8px;">
                    <span style="font-weight:600;color:${href ? "#0D5550" : "#292B2A"};">${esc(label)}</span>
                    <span style="font-weight:700;color:#0D5550;white-space:nowrap;">${esc(rightText)}</span>
                </div>
                <div class="sabina-bar-track"><div class="sabina-bar-fill ${fillClass || ""}" style="width:${safePct}%;"></div></div>`;
        if (href) {
            return `<a class="sabina-bar-link" href="${href}">${inner}</a>`;
        }
        return `<div style="margin-bottom:13px;">${inner}</div>`;
    }

    // CRM DASHBOARD
    function renderCrm(d) {
        const total = Math.max(1, d.total_customers || 0);
        const segColors = { Retail: "", Reseller: "terracotta", Dropshipper: "", "Instansi B2B": "success" };
        const segHtml = (d.segments || []).length
            ? d.segments.map((s) => barRow(s.segment, `${s.count} Pelanggan (${Math.round((s.count / total) * 100)}%)`, (s.count / total) * 100, segColors[s.segment], `/app/customer?custom_tipe_kemitraan=${encodeURIComponent(s.segment)}`)).join("")
            : `<p class="sabina-card-sub">Belum ada data segmen pelanggan.</p>`;

        const radarHtml = (d.b2b_radar || []).length
            ? d.b2b_radar.map((c) => `
                <div class="sabina-list-row">
                    <div>
                        <a href="/app/customer/${encodeURIComponent(c.name)}" style="font-weight:700;color:#292B2A;font-size:13px;">${esc(c.customer_name)}</a>
                        <div style="font-size:11px;color:#5A5E5C;margin-top:2px;">Motif Favorit: ${esc(c.custom_preferred_ulos || "-")} • Siklus: ${esc(c.custom_b2b_seminar_month || "Tahunan")}</div>
                    </div>
                    <span class="sabina-badge warning">Radar: ${esc(c.custom_b2b_seminar_month || "B2B")}</span>
                </div>`).join("")
            : `<p class="sabina-card-sub">Belum ada klien Instansi B2B terdaftar.</p>`;

        const dirRows = (d.customers_directory || []).map((c) => `
            <tr>
                <td><a href="/app/customer/${encodeURIComponent(c.name)}" style="font-weight:600;color:#0D5550;">${esc(c.customer_name)}</a></td>
                <td><span class="sabina-badge info">${esc(c.custom_tipe_kemitraan || "Retail")}</span></td>
                <td>${esc(c.mobile_no || "-")}</td>
                <td>${esc(c.custom_preferred_ulos || "-")}</td>
                <td>${c.custom_plafon_kredit ? idr(c.custom_plafon_kredit) : esc(c.default_price_list || "-")}</td>
            </tr>`).join("");

        return `
            ${headerBar("CRM & Pelanggan", "Ringkasan pelanggan, segmentasi harga, dan jadwal B2B", "+ Tambah Pelanggan", "frappe.new_doc('Customer')")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Customers", d.total_customers || 0, "Ritel, Reseller, Dropshipper & B2B", "", "/app/customer")}
                ${kpiCard("New Customers (30d)", `+${d.new_customers_30d || 0}`, "Pertumbuhan pelanggan baru", "success", "/app/customer")}
                ${kpiCard("Repeat Retention", `${d.retention_pct || 0}%`, "Pelanggan dengan > 1 transaksi", "", "/app/sales-order")}
                ${kpiCard("Piutang Reseller Aktif", idr(d.reseller_receivables || 0), "Total tagihan tempo reseller", "accent", "/app/query-report/Sabina%20Reseller%20Receivables")}
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Segmentasi Pelanggan & Pemetaan Price List Otomatis</h4>
                    <p class="sabina-card-sub">Tipe kemitraan otomatis menetapkan Default Price List saat membuat Sales Order.</p>
                    ${segHtml}
                </div>
                <div class="sabina-card innovation">
                    <h4 class="sabina-card-title">Ulos Heritage Profiler & B2B Seminar Radar</h4>
                    <p class="sabina-card-sub">Jadwal tahunan klien instansi B2B beserta motif Ulos favorit.</p>
                    ${radarHtml}
                </div>
            </div>
            <div class="sabina-card">
                <h4 class="sabina-card-title">Direktori Pelanggan & Aktivitas Sales (Anti-Duplikat +62)</h4>
                <div style="overflow-x:auto;">
                    <table class="sabina-table">
                        <thead><tr><th>Pelanggan</th><th>Tipe Kemitraan</th><th>HP (+62)</th><th>Motif Ulos</th><th>Plafon / Price List</th></tr></thead>
                        <tbody>${dirRows || '<tr><td colspan="5">Belum ada pelanggan.</td></tr>'}</tbody>
                    </table>
                </div>
            </div>`;
    }

    // SCM DASHBOARD
    function renderScm(d) {
        const alertRows = (d.reorder_alerts || []).map((a) => `
            <tr class="sabina-clickable-row">
                <td><a class="sabina-link" href="/app/item/${encodeURIComponent(a.item_code)}"><strong>${esc(a.item_code)}</strong> — ${esc(a.item_name)}</a></td>
                <td><a class="sabina-link" style="color:#292B2A;font-weight:500;" href="/app/query-report/Stock%20Ledger?item_code=${encodeURIComponent(a.item_code)}">${esc(a.actual_qty)}</a></td>
                <td>${esc(a.reorder_level)}</td>
                <td>${esc(a.lead_time_days)} Hari</td>
                <td>${esc(a.recommended_order_qty)} Unit/Lbr</td>
                <td style="white-space:nowrap;">
                    <button type="button"
                            class="sabina-badge ${a.severity === "CRITICAL_STOCKOUT" ? "danger" : "warning"} sabina-quick-po-btn"
                            title="Klik untuk langsung buat Purchase Order restock"
                            data-item="${esc(a.item_code)}"
                            data-qty="${esc(a.recommended_order_qty || 1)}"
                            data-warehouse="${esc(a.warehouse || "")}"
                            data-lead="${esc(a.lead_time_days || 4)}">${esc(a.severity)} ↗</button>
                    <button type="button" class="sabina-mini-btn sabina-quick-po-btn" style="margin-left:6px;"
                            title="Buat Purchase Order baru untuk ${esc(a.item_code)}"
                            data-item="${esc(a.item_code)}"
                            data-qty="${esc(a.recommended_order_qty || 1)}"
                            data-warehouse="${esc(a.warehouse || "")}"
                            data-lead="${esc(a.lead_time_days || 4)}">+ Buat PO</button>
                </td>
            </tr>`).join("");

        const poHtml = (d.recent_pos || []).map((po) => {
            const needsOwner = Number(po.grand_total || 0) > 5000000 && !po.custom_owner_approved;
            return `
                <div class="sabina-list-row">
                    <div>
                        <a href="/app/purchase-order/${encodeURIComponent(po.name)}" style="font-weight:700;color:#292B2A;font-size:13px;">${esc(po.name)} — ${esc(po.supplier)}</a>
                        <div style="font-size:12px;font-weight:600;color:#0D5550;margin-top:2px;">Nilai: ${idr(po.grand_total)}</div>
                    </div>
                    <span class="sabina-badge ${needsOwner ? "warning" : "success"}">${esc(needsOwner ? "Pending Owner Approval" : (po.status || "Draft"))}</span>
                </div>`;
        }).join("");

        const maxMoved = Math.max(1, ...((d.top_moving || []).map((m) => Number(m.moved_qty || 0))));
        const topHtml = (d.top_moving || []).map((m) =>
            barRow(m.item_name || m.item_code, `${Number(m.moved_qty || 0).toFixed(1)} ${m.uom || ""}`, (Number(m.moved_qty || 0) / maxMoved) * 100, "", `/app/item/${encodeURIComponent(m.item_code)}`)
        ).join("");

        return `
            ${headerBar("SCM & Inventori", "Pemantauan stok kain Ulos, batas reorder, dan pembelian bahan", "+ Buat Purchase Order", "frappe.new_doc('Purchase Order')")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Valuasi Persediaan", idr(d.inventory_valuation || 0), `Total Qty: ${Number(d.total_inventory_qty || 0).toFixed(1)} di 2 gudang`, "", "/app/query-report/Stock%20Balance")}
                ${kpiCard("Low Stock Alerts", `${d.low_stock_count || 0} Bahan Kritis`, "Menyentuh batas reorder / lead time", (d.low_stock_count || 0) > 0 ? "danger" : "success", "/app/item")}
                ${kpiCard("Purchase Order Aktif", `${d.open_po_count || 0} PO Berjalan`, "PO > Rp 5jt wajib approval Owner", "warning", "/app/purchase-order")}
                ${kpiCard("Avg Lead Time Daerah", `${d.avg_lead_time_days || 4.0} Hari`, "Target pengrajin Tarutung/Samosir: 3–5 hari", "", "/app/supplier")}
            </div>
            <div class="sabina-card innovation">
                <h4 class="sabina-card-title">Peringatan Stok Ulos & Lead Time (3–5 Hari)</h4>
                <p class="sabina-card-sub">Bahan baku yang mendekati atau di bawah batas minimum pemesanan ulang.</p>
                <div style="overflow-x:auto;">
                    <table class="sabina-table">
                        <thead><tr><th>Kode & Nama Bahan</th><th>Stok Saat Ini</th><th>Reorder Level</th><th>Lead Time</th><th>Rekomendasi Order</th><th>Severity</th></tr></thead>
                        <tbody>${alertRows || '<tr><td colspan="6">Semua stok bahan baku dalam kondisi aman.</td></tr>'}</tbody>
                    </table>
                </div>
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Status Pembelian & Kontrol Approval PO (> Rp 5.000.000)</h4>
                    ${poHtml || '<p class="sabina-card-sub">Belum ada Purchase Order.</p>'}
                </div>
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Top-Moving Raw Materials (30 Hari Terakhir)</h4>
                    ${topHtml || '<p class="sabina-card-sub">Belum ada pemakaian bahan baku 30 hari terakhir.</p>'}
                </div>
            </div>`;
    }

    // HRM DASHBOARD
    function renderHrm(d) {
        const load = d.tailor_load || { tailors: [], overloaded_count: 0 };
        const p = d.latest_payout;
        const voucherHtml = p
            ? `
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
                    <strong style="font-size:13px;">Penjahit: <a class="sabina-link" href="/app/employee/${encodeURIComponent(p.penjahit)}">${esc(p.penjahit)}</a> (<a class="sabina-link" href="/app/sabina-piecework-payout/${encodeURIComponent(p.name)}">${esc(p.name)}</a>)</strong>
                    <span class="sabina-badge ${p.qc_verified_by ? "success" : "warning"}">${p.qc_verified_by ? "QC Verified: " + esc(p.qc_verified_by) : "Menunggu QC Lead Tailor"}</span>
                </div>
                <table class="sabina-table" style="margin-bottom:12px;">
                    <thead><tr><th>Work Order</th><th>Model Tas</th><th>Qty QC</th><th>Tarif/Unit</th><th>Total</th></tr></thead>
                    <tbody>
                        ${(p.items || []).map((it) => `<tr class="sabina-clickable-row"><td>${it.work_order_ref ? `<a class="sabina-link" href="/app/work-order/${encodeURIComponent(it.work_order_ref)}">${esc(it.work_order_ref)}</a>` : "-"}</td><td>${it.item_tas ? `<a class="sabina-link" href="/app/item/${encodeURIComponent(it.item_tas)}">${esc(it.item_tas)}</a>` : "-"}</td><td>${esc(it.qty_selesai)} pcs</td><td>${idr(it.tarif_upah_per_unit)}</td><td><strong>${idr(it.total_upah)}</strong></td></tr>`).join("")}
                    </tbody>
                </table>
                <div style="background:#FAF7F0;padding:14px;border-radius:8px;">
                    <div style="font-weight:700;color:#0D5550;font-size:14px;">TOTAL CAIR KAS TUNAI (${esc(p.total_qty_selesai)} UNIT): ${idr(p.total_nominal_upah)}</div>
                    <div style="font-size:11px;color:#5A5E5C;margin:4px 0 12px;">Journal Entry: ${p.journal_entry_ref ? `<a class="sabina-link" href="/app/journal-entry/${encodeURIComponent(p.journal_entry_ref)}">${esc(p.journal_entry_ref)}</a>` : "Otomatis dibuat saat Submit"}</div>
                    <a class="sabina-btn-primary" style="width:100%;" href="/app/sabina-piecework-payout/${encodeURIComponent(p.name)}">Buka & Print Cash Voucher</a>
                </div>`
            : `<p class="sabina-card-sub">Belum ada dokumen Sabina Piecework Payout. Klik tombol di kanan atas untuk membuat slip upah borongan.</p>`;

        const empRows = (d.employees || []).map((e) => {
            const isPerm = e.custom_worker_category === "Permanent";
            const tLoad = (load.tailors || []).find((t) => t.tailor === e.name || t.tailor === e.employee_name);
            const badgeCls = isPerm ? "success" : (tLoad && tLoad.status === "OVERLOADED" ? "danger" : "info");
            const badgeTxt = isPerm ? "Karyawan Tetap" : (tLoad ? `${tLoad.status} (${tLoad.utilization_pct}%)` : "Borongan Siap");
            return `
                <div class="sabina-list-row">
                    <div>
                        <a href="/app/employee/${encodeURIComponent(e.name)}" style="font-weight:700;color:#292B2A;font-size:13px;">${esc(e.employee_name)}</a>
                        <div style="font-size:11px;color:#5A5E5C;margin-top:2px;">${esc(e.custom_worker_category || "")} • ${esc(e.custom_tailor_specialty || "-")}</div>
                    </div>
                    <span class="sabina-badge ${badgeCls}">${esc(badgeTxt)}</span>
                </div>`;
        }).join("");

        return `
            ${headerBar("HRM & Penjahit", "Pemantauan karyawan tetap, beban penjahit borongan, dan slip upah", "+ Buat Piecework Payout", "frappe.new_doc('Sabina Piecework Payout')")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Karyawan Tetap", `${d.permanent_employees || 0} Aktif`, "Admin QC • Master Cutting • Finishing", "success", "/app/employee?custom_worker_category=Permanent")}
                ${kpiCard("Penjahit Borongan", `${d.freelance_tailors || 0} Aktif`, "Skala fleksibel 300–500 unit/mgg", "", "/app/employee?custom_worker_category=Freelance%20Tailor")}
                ${kpiCard("Utilisasi Kapasitas", `${d.capacity_utilization_pct || 0}%`, `${load.overloaded_count || 0} penjahit berstatus OVERLOADED`, (load.overloaded_count || 0) > 0 ? "danger" : "accent", "/app/work-order")}
                ${kpiCard("Upah Borongan (MTD)", idr(d.piecework_expenses_mtd || 0), "Tercatat di Beban Upah Borongan", "", "/app/sabina-piecework-payout")}
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card innovation">
                    <h4 class="sabina-card-title">Slip Upah Borongan (Piecework Payout)</h4>
                    <p class="sabina-card-sub">Wajib verifikasi QC & persetujuan Pemilik Usaha sebelum pencairan kas.</p>
                    ${voucherHtml}
                </div>
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Tenaga Kerja Tetap & Monitor Beban Kapasitas Penjahit</h4>
                    <p class="sabina-card-sub">Deteksi otomatis overload di atas 45 unit/minggu saat lonjakan pesanan B2B.</p>
                    ${empRows || '<p class="sabina-card-sub">Belum ada data karyawan.</p>'}
                </div>
            </div>`;
    }

    // MARKETING & SALES DASHBOARD
    function renderSales(d) {
        const topProd = (d.best_sellers && d.best_sellers[0]) ? d.best_sellers[0] : null;
        const orders = d.kanban_orders || [];
        const stages = [
            { title: "1. Pending Sample (1 Unit)", badge: "warning", match: (o) => ["Pending Sample", "Draft", "Sample Revision"].includes(o.custom_status_sampel) },
            { title: "2. Sample Sent (Review)", badge: "info", match: (o) => o.custom_status_sampel === "Sample Sent" },
            { title: "3. Sample Approved (ACC)", badge: "success", match: (o) => o.custom_status_sampel === "Sample Approved" && !["DP Verified", "Paid in Full"].includes(o.custom_dp_status) },
            { title: "4. DP 30% & WO Released", badge: "success", match: (o) => o.custom_status_sampel === "Sample Approved" && ["DP Verified", "Paid in Full"].includes(o.custom_dp_status) },
        ];
        const kanbanHtml = stages.map((st) => {
            const matched = orders.filter(st.match);
            const cards = matched.map((o) => `
                <div class="sabina-kanban-item">
                    <a href="/app/sales-order/${encodeURIComponent(o.name)}" style="font-weight:700;font-size:12px;color:#292B2A;display:block;">${esc(o.name)} • ${esc(o.customer)}</a>
                    <div style="font-size:11px;color:#5A5E5C;margin:4px 0 8px;">${esc((o.custom_customer_specifications || "").slice(0, 80))} • ${idr(o.grand_total)}</div>
                    <span class="sabina-badge ${st.badge}">${esc(o.custom_status_sampel || "Pending")} • DP: ${esc(o.custom_dp_status || "Unpaid")}</span>
                </div>`).join("");
            return `<div class="sabina-kanban-col"><div class="sabina-kanban-hdr">${esc(st.title)} (${matched.length})</div>${cards || '<div style="font-size:11px;color:#5A5E5C;">Kosong</div>'}</div>`;
        }).join("");

        const totalChRev = Math.max(1, (d.channel_sales || []).reduce((acc, x) => acc + Number(x.revenue || 0), 0));
        const chHtml = (d.channel_sales || []).map((c, idx) =>
            barRow(`${c.channel} (${c.order_count} order)`, `${idr(c.revenue)} (${Math.round((Number(c.revenue || 0) / totalChRev) * 100)}%)`, (Number(c.revenue || 0) / totalChRev) * 100, idx === 1 ? "terracotta" : "", `/app/sales-order?custom_channel_penjualan=${encodeURIComponent(c.channel)}`)
        ).join("");

        const dnHtml = (d.recent_deliveries || []).map((dn) => `
            <div class="sabina-list-row">
                <div>
                    <a href="/app/delivery-note/${encodeURIComponent(dn.name)}" style="font-weight:700;color:#292B2A;font-size:13px;">${esc(dn.name)} — ${esc(dn.customer)}</a>
                    <div style="font-size:11px;color:#5A5E5C;margin-top:2px;">Resi: ${esc(dn.custom_nomor_resi || "-")} (${esc(dn.custom_ekspedisi || "-")}) • Ongkir: ${idr(dn.custom_ongkos_kirim_riil || 0)}</div>
                </div>
                <span class="sabina-badge success">${esc(dn.status || "Dispatched")}</span>
            </div>`).join("");

        return `
            ${headerBar("Marketing & Sales", "Penjualan multi-kanal, alur sampel custom, dan pengiriman resi", "+ Buat Sales Order", "frappe.new_doc('Sales Order')")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Penjualan", idr(d.total_sales || 0), `Invoice MTD: ${idr(d.monthly_revenue || 0)}`, "", "/app/sales-order")}
                ${kpiCard("Best-Selling Product", topProd ? topProd.item_name : "-", topProd ? `${topProd.total_qty} pcs terjual (${idr(topProd.total_amount)})` : "Belum ada penjualan", "success", topProd ? `/app/item/${encodeURIComponent(topProd.item_code)}` : "/app/item")}
                ${kpiCard("Custom Order Aktif", `${d.custom_orders_active || 0} Proyek B2B`, "Wajib Sample ACC & DP 30%", "accent", "/app/sales-order?custom_is_custom_order=1")}
                ${kpiCard("DP Terverifikasi", idr(d.dp_verified_total || 0), "Masuk Rekening Usaha Sabina", "", "/app/payment-entry?payment_type=Receive")}
            </div>
            <div class="sabina-card innovation">
                <h4 class="sabina-card-title">Pipeline Persetujuan Sampel (Sample Approval ACC)</h4>
                <p class="sabina-card-sub">Produksi massal otomatis terkunci hingga sampel disetujui Pemilik dan DP 30% masuk.</p>
                <div class="sabina-kanban">${kanbanHtml}</div>
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Performa Penjualan Multi-Kanal</h4>
                    ${chHtml || '<p class="sabina-card-sub">Belum ada transaksi multi-kanal.</p>'}
                </div>
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Pengiriman Ekspedisi Lion Parcel & Kargo (Wajib AWB Unik)</h4>
                    ${dnHtml || '<p class="sabina-card-sub">Belum ada Delivery Note.</p>'}
                </div>
            </div>`;
    }

    // ACCOUNTING & HPP DASHBOARD
    function renderAccounting(d) {
        return `
            ${headerBar("Akuntansi & HPP", "Ringkasan Laba Rugi, Arus Kas, dan Harga Pokok Produksi (khusus Pemilik Usaha)", "", "")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Revenue", idr(d.total_revenue || 0), "Sales Invoice terealisasi", "", "/app/sales-invoice")}
                ${kpiCard("Total HPP (COGM)", idr(d.total_hpp || 0), "Bahan Baku + Upah Borongan", "", "/app/query-report/Sabina%20HPP%20Per%20Order")}
                ${kpiCard("Gross Profit", idr(d.gross_profit || 0), `Gross Margin: ${d.gross_margin_pct || 0}%`, "success", "/app/query-report/Profit%20and%20Loss%20Statement")}
                ${kpiCard("Net Profit", idr(d.net_profit || 0), `Net Margin: ${d.net_margin_pct || 0}%`, (d.net_profit || 0) >= 0 ? "success" : "danger", "/app/query-report/Profit%20and%20Loss%20Statement")}
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Ringkasan Arus Kas & Piutang</h4>
                    <a class="sabina-list-row sabina-row-link" href="/app/payment-entry?payment_type=Receive"><span>Arus Kas Masuk (Cash Inflow)</span><strong>${idr(d.cash_inflows || 0)}</strong></a>
                    <a class="sabina-list-row sabina-row-link" href="/app/payment-entry?payment_type=Pay"><span>Arus Kas Keluar (Cash Outflow)</span><strong>${idr(d.cash_outflows || 0)}</strong></a>
                    <a class="sabina-list-row sabina-row-link" href="/app/query-report/Cash%20Flow"><span>Net Cash Flow</span><strong style="color:#0D5550;">${idr(d.net_cash_flow || 0)}</strong></a>
                    <a class="sabina-list-row sabina-row-link" href="/app/query-report/Sabina%20Reseller%20Receivables"><span>Piutang Belum Tertagih</span><strong style="color:#944D36;">${idr(d.outstanding_receivables || 0)}</strong></a>
                </div>
                <div class="sabina-card innovation">
                    <h4 class="sabina-card-title">Laporan Keuangan & HPP Real-Time</h4>
                    <p class="sabina-card-sub">Buka laporan resmi ERPNext dan Script Report SABINA ERP secara langsung.</p>
                    <div style="display:flex;flex-direction:column;gap:10px;">
                        <a class="sabina-btn-primary" href="/app/query-report/Sabina%20HPP%20Per%20Order">Buka Laporan HPP Per Order</a>
                        <a class="sabina-btn-terracotta" href="/app/query-report/Sabina%20Reseller%20Receivables">Buka Laporan Piutang Reseller</a>
                        <a class="sabina-nav-item" style="border:1px solid #EAE8E2;" href="/app/query-report/Profit%20and%20Loss%20Statement">Laporan Laba Rugi (Profit &amp; Loss)</a>
                        <a class="sabina-nav-item" style="border:1px solid #EAE8E2;" href="/app/query-report/Cash%20Flow">Laporan Arus Kas (Cash Flow)</a>
                    </div>
                </div>
            </div>`;
    }

    function loadTab(tab) {
        $panel.html(`<div class="sabina-card"><p class="sabina-card-sub" style="margin:0;">Memuat data live ERPNext untuk ${esc(tab.label)}...</p></div>`);
        frappe.call({
            method: tab.method,
            callback(r) {
                $panel.html(tab.render(r.message || {}));
            },
            error() {
                $panel.html(`
                    <div class="sabina-card innovation">
                        <h4 class="sabina-card-title">Akses Terbatas (Segregation of Duties)</h4>
                        <p class="sabina-card-sub" style="margin:0;">Dashboard Keuangan & Laba Rugi hanya dapat diakses oleh <strong>Sabina Owner</strong> atau <strong>Sabina Auditor</strong>.</p>
                    </div>`);
            },
        });
    }

    selectTab(0, false);
};

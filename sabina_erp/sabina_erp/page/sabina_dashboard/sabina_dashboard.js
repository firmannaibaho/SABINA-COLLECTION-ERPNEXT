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
            .sabina-role-pill { background:#B9684D; color:#FFFFFF; font-size:12px; font-weight:600; padding:6px 12px; border-radius:6px; }
            .sabina-btn-primary { background:#0D5550 !important; border:1px solid #0D5550 !important; color:#FFFFFF !important; font-size:13px; font-weight:600; padding:10px 18px; border-radius:8px; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; text-decoration:none; min-height:40px; }
            .sabina-btn-primary:hover { background:#093E3A !important; color:#FFFFFF !important; text-decoration:none; }
            .sabina-btn-terracotta { background:#B9684D !important; border:1px solid #B9684D !important; color:#FFFFFF !important; font-size:13px; font-weight:600; padding:10px 18px; border-radius:8px; cursor:pointer; display:inline-flex; align-items:center; justify-content:center; text-decoration:none; min-height:40px; }
            .sabina-kpi-grid { display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:16px; margin-bottom:20px; }
            .sabina-kpi-card { background:#FFFFFF; border:1px solid #EAE8E2; border-radius:10px; padding:18px 20px; }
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
            .sabina-card.innovation { border:2px solid #B9684D; }
            .sabina-card-title { font-size:15px; font-weight:700; color:#0D5550; margin:0 0 4px; }
            .sabina-card-sub { font-size:12px; color:#5A5E5C; margin:0 0 14px; }
            .sabina-badge { display:inline-block; padding:4px 10px; border-radius:6px; font-size:12px; font-weight:600; white-space:nowrap; }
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
    const activeRole = userRoles.includes("Sabina Owner") || userRoles.includes("Administrator")
        ? "Sabina Owner"
        : userRoles.includes("Sabina Admin")
        ? "Sabina Admin"
        : userRoles.includes("Sabina Lead Tailor")
        ? "Sabina Lead Tailor"
        : "Sabina User";

    const tabs = [
        { id: "crm", label: "CRM & Pelanggan", method: "sabina_erp.api.dashboards.get_crm_dashboard", render: renderCrm },
        { id: "scm", label: "SCM & Inventori", method: "sabina_erp.api.dashboards.get_scm_dashboard", render: renderScm },
        { id: "hrm", label: "HRM & Penjahit", method: "sabina_erp.api.dashboards.get_hrm_dashboard", render: renderHrm },
        { id: "sales", label: "Marketing & Sales", method: "sabina_erp.api.dashboards.get_sales_dashboard", render: renderSales },
        { id: "accounting", label: "Akuntansi & HPP", method: "sabina_erp.api.dashboards.get_accounting_dashboard", render: renderAccounting },
    ];

    const $shell = $(`
        <div class="sabina-shell">
            <aside class="sabina-sidebar" aria-label="Navigasi Modul SABINA ERP">
                <div class="sabina-sidebar-title">WORKSPACE SABINA ERP</div>
                <div role="tablist" aria-label="Dashboard Modul" class="sabina-tablist" style="display:flex;flex-direction:column;gap:4px;"></div>
                <div class="sabina-sidebar-sep"></div>
                <div class="sabina-sidebar-title">MODUL ERPNEXT</div>
                <a class="sabina-nav-item" href="/app/sabina-erp">Workspace Shortcuts</a>
                <a class="sabina-nav-item" href="/app/item/view/image?custom_is_catalog_product=1">Katalog Produk (12 Tas)</a>
                <a class="sabina-nav-item" href="/app/sales-order">Sales Order</a>
                <a class="sabina-nav-item" href="/app/sabina-sample-approval">Sample Approval (ACC)</a>
                <a class="sabina-nav-item" href="/app/work-order">Manufaktur (Work Order)</a>
                <a class="sabina-nav-item" href="/app/purchase-order">Purchase Order</a>
                <a class="sabina-nav-item" href="/app/delivery-note">Delivery Note (AWB)</a>
                <a class="sabina-nav-item" href="/app/home">Semua Modul ERPNext</a>
                <div class="sabina-sidebar-sep"></div>
                <div style="padding:4px 12px;font-size:11px;line-height:1.5;color:#5A5E5C;">
                    <div style="font-weight:700;color:#0D5550;">Sabina Collection (Est. 2017)</div>
                    <div>Jl. Pelajar No. 52, Medan Kota</div>
                    <div>WA: 0812-7392-635 &bull; IG: @sabina.collection</div>
                </div>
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

    function kpiCard(label, value, sub, variant) {
        return `
            <div class="sabina-kpi-card">
                <div class="sabina-kpi-label">${esc(label)}</div>
                <div class="sabina-kpi-value ${variant || ""}">${esc(value)}</div>
                <div class="sabina-kpi-sub">${esc(sub || "")}</div>
            </div>`;
    }

    function barRow(label, rightText, pct, fillClass) {
        const safePct = Math.max(5, Math.min(100, Math.round(pct || 0)));
        return `
            <div style="margin-bottom:13px;">
                <div style="display:flex;justify-content:space-between;font-size:12px;gap:8px;">
                    <span style="font-weight:600;color:#292B2A;">${esc(label)}</span>
                    <span style="font-weight:700;color:#0D5550;white-space:nowrap;">${esc(rightText)}</span>
                </div>
                <div class="sabina-bar-track"><div class="sabina-bar-fill ${fillClass || ""}" style="width:${safePct}%;"></div></div>
            </div>`;
    }

    // CRM DASHBOARD
    function renderCrm(d) {
        const total = Math.max(1, d.total_customers || 0);
        const segColors = { Retail: "", Reseller: "terracotta", Dropshipper: "", "Instansi B2B": "success" };
        const segHtml = (d.segments || []).length
            ? d.segments.map((s) => barRow(s.segment, `${s.count} Pelanggan (${Math.round((s.count / total) * 100)}%)`, (s.count / total) * 100, segColors[s.segment])).join("")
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
            ${headerBar("Dashboard Modul CRM & Segmentasi Pelanggan", "Data Live ERPNext • Normalisasi +62 & Pemetaan Price List Otomatis", "+ Tambah Pelanggan", "frappe.new_doc('Customer')")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Customers", d.total_customers || 0, "Ritel, Reseller, Dropshipper & B2B")}
                ${kpiCard("New Customers (30d)", `+${d.new_customers_30d || 0}`, "Pertumbuhan pelanggan baru", "success")}
                ${kpiCard("Repeat Retention", `${d.retention_pct || 0}%`, "Pelanggan dengan > 1 transaksi")}
                ${kpiCard("Piutang Reseller Aktif", idr(d.reseller_receivables || 0), "Total tagihan tempo reseller", "accent")}
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Segmentasi Pelanggan & Pemetaan Price List Otomatis</h4>
                    <p class="sabina-card-sub">Tipe kemitraan otomatis menetapkan Default Price List saat membuat Sales Order.</p>
                    ${segHtml}
                </div>
                <div class="sabina-card innovation">
                    <h4 class="sabina-card-title">INOVASI CRM — Ulos Heritage Profiler & B2B Seminar Radar</h4>
                    <p class="sabina-card-sub">Mengingatkan tim sebelum siklus acara tahunan klien B2B beserta preferensi motif Ulos.</p>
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
            <tr>
                <td><strong>${esc(a.item_code)}</strong> — ${esc(a.item_name)}</td>
                <td>${esc(a.actual_qty)}</td>
                <td>${esc(a.reorder_level)}</td>
                <td>${esc(a.lead_time_days)} Hari</td>
                <td>${esc(a.recommended_order_qty)} Unit/Lbr</td>
                <td><span class="sabina-badge ${a.severity === "CRITICAL_STOCKOUT" ? "danger" : "warning"}">${esc(a.severity)}</span></td>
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
            barRow(m.item_name || m.item_code, `${Number(m.moved_qty || 0).toFixed(1)} ${m.uom || ""}`, (Number(m.moved_qty || 0) / maxMoved) * 100)
        ).join("");

        return `
            ${headerBar("Dashboard Modul SCM, Inventori Ulos & Pengadaan", "Data Live Bin & Stock Ledger • Lead Time Pengrajin Daerah 3–5 Hari", "+ Buat Purchase Order", "frappe.new_doc('Purchase Order')")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Valuasi Persediaan", idr(d.inventory_valuation || 0), `Total Qty: ${Number(d.total_inventory_qty || 0).toFixed(1)} di 5 gudang`)}
                ${kpiCard("Low Stock Alerts", `${d.low_stock_count || 0} Bahan Kritis`, "Menyentuh batas reorder / lead time", (d.low_stock_count || 0) > 0 ? "danger" : "success")}
                ${kpiCard("Purchase Order Aktif", `${d.open_po_count || 0} PO Berjalan`, "PO > Rp 5jt wajib approval Owner", "warning")}
                ${kpiCard("Avg Lead Time Daerah", `${d.avg_lead_time_days || 4.0} Hari`, "Target pengrajin Tarutung/Samosir: 3–5 hari")}
            </div>
            <div class="sabina-card innovation">
                <h4 class="sabina-card-title">INOVASI SCM — Dynamic Regional Ulos Buffer Alert & Lead-Time Estimator (3–5 Hari)</h4>
                <p class="sabina-card-sub">Dihitung otomatis dari saldo stok aktual terhadap batas minimum dan waktu pengiriman pemasok.</p>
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
                    <strong style="font-size:13px;">Penjahit: ${esc(p.penjahit)} (${esc(p.name)})</strong>
                    <span class="sabina-badge ${p.qc_verified_by ? "success" : "warning"}">${p.qc_verified_by ? "QC Verified: " + esc(p.qc_verified_by) : "Menunggu QC Lead Tailor"}</span>
                </div>
                <table class="sabina-table" style="margin-bottom:12px;">
                    <thead><tr><th>Work Order</th><th>Model Tas</th><th>Qty QC</th><th>Tarif/Unit</th><th>Total</th></tr></thead>
                    <tbody>
                        ${(p.items || []).map((it) => `<tr><td>${esc(it.work_order_ref)}</td><td>${esc(it.item_tas)}</td><td>${esc(it.qty_selesai)} pcs</td><td>${idr(it.tarif_upah_per_unit)}</td><td><strong>${idr(it.total_upah)}</strong></td></tr>`).join("")}
                    </tbody>
                </table>
                <div style="background:#FAF7F0;padding:14px;border-radius:8px;">
                    <div style="font-weight:700;color:#0D5550;font-size:14px;">TOTAL CAIR KAS TUNAI (${esc(p.total_qty_selesai)} UNIT): ${idr(p.total_nominal_upah)}</div>
                    <div style="font-size:11px;color:#5A5E5C;margin:4px 0 12px;">Journal Entry: ${esc(p.journal_entry_ref || "Otomatis dibuat saat Submit")}</div>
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
            ${headerBar("Dashboard Modul HRM, Penjadwalan & Upah Penjahit Borongan", "3 Karyawan Tetap + Penjahit Borongan Musiman • Kapasitas Normal 45 Unit/Minggu", "+ Buat Piecework Payout", "frappe.new_doc('Sabina Piecework Payout')")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Karyawan Tetap", `${d.permanent_employees || 0} Aktif`, "Admin QC • Master Cutting • Finishing", "success")}
                ${kpiCard("Penjahit Borongan", `${d.freelance_tailors || 0} Aktif`, "Skala fleksibel 300–500 unit/mgg")}
                ${kpiCard("Utilisasi Kapasitas", `${d.capacity_utilization_pct || 0}%`, `${load.overloaded_count || 0} penjahit berstatus OVERLOADED`, (load.overloaded_count || 0) > 0 ? "danger" : "accent")}
                ${kpiCard("Upah Borongan (MTD)", idr(d.piecework_expenses_mtd || 0), "Tercatat di Beban Upah Borongan")}
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card innovation">
                    <h4 class="sabina-card-title">INOVASI HRM — Tailor Piecework Allocation & Instant Cash Voucher</h4>
                    <p class="sabina-card-sub">Wajib verifikasi QC Lead Tailor sebelum pencairan kas tunai dan pencatatan jurnal otomatis.</p>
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
            barRow(`${c.channel} (${c.order_count} order)`, `${idr(c.revenue)} (${Math.round((Number(c.revenue || 0) / totalChRev) * 100)}%)`, (Number(c.revenue || 0) / totalChRev) * 100, idx === 1 ? "terracotta" : "")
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
            ${headerBar("Dashboard Marketing & Sales Multi-Kanal + ACC Portal", "12 Produk Katalog Standar + Pesanan Custom B2B • Lion Parcel & Kargo AWB", "+ Buat Sales Order", "frappe.new_doc('Sales Order')")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Penjualan", idr(d.total_sales || 0), `Invoice MTD: ${idr(d.monthly_revenue || 0)}`)}
                ${kpiCard("Best-Selling Product", topProd ? topProd.item_name : "-", topProd ? `${topProd.total_qty} pcs terjual (${idr(topProd.total_amount)})` : "Belum ada penjualan", "success")}
                ${kpiCard("Custom Order Aktif", `${d.custom_orders_active || 0} Proyek B2B`, "Wajib Sample ACC & DP 30%", "accent")}
                ${kpiCard("DP Terverifikasi", idr(d.dp_verified_total || 0), "Masuk Rekening Usaha Sabina")}
            </div>
            <div class="sabina-card innovation">
                <h4 class="sabina-card-title">INOVASI MARKETING & SALES — Interactive Make-to-Order Sample Approval Pipeline (ACC Portal)</h4>
                <p class="sabina-card-sub">Work Order produksi massal terkunci otomatis hingga Sample Approved (Owner ACC) dan DP 30% Verified.</p>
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
            ${headerBar("Dashboard Keuangan, Arus Kas & HPP", "Pemisahan Kas Usaha dari Kas Pribadi • Khusus Sabina Owner & Auditor", "", "")}
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Revenue", idr(d.total_revenue || 0), "Sales Invoice terealisasi")}
                ${kpiCard("Total HPP (COGM)", idr(d.total_hpp || 0), "Bahan Baku + Upah Borongan")}
                ${kpiCard("Gross Profit", idr(d.gross_profit || 0), `Gross Margin: ${d.gross_margin_pct || 0}%`, "success")}
                ${kpiCard("Net Profit", idr(d.net_profit || 0), `Net Margin: ${d.net_margin_pct || 0}%`, (d.net_profit || 0) >= 0 ? "success" : "danger")}
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Ringkasan Arus Kas & Piutang</h4>
                    <div class="sabina-list-row"><span>Arus Kas Masuk (Cash Inflow)</span><strong>${idr(d.cash_inflows || 0)}</strong></div>
                    <div class="sabina-list-row"><span>Arus Kas Keluar (Cash Outflow)</span><strong>${idr(d.cash_outflows || 0)}</strong></div>
                    <div class="sabina-list-row"><span>Net Cash Flow</span><strong style="color:#0D5550;">${idr(d.net_cash_flow || 0)}</strong></div>
                    <div class="sabina-list-row"><span>Piutang Belum Tertagih</span><strong style="color:#B9684D;">${idr(d.outstanding_receivables || 0)}</strong></div>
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

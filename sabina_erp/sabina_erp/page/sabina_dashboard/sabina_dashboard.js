/**
 * SABINA ERP — Executive Dashboard Page (Synced 1:1 with Bab IV Figma Designs)
 * Renders live MariaDB metrics for CRM (4.6), SCM (4.7), HRM (4.8),
 * Marketing & Sales (4.9), and Accounting & HPP (Owner/Auditor only).
 * WCAG 2.1 Level AA: ARIA tablist/tabpanel, keyboard arrow navigation, 44px mobile touch targets.
 */
frappe.pages["sabina-dashboard"].on_page_load = function (wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: __("SABINA ERP — Executive Dashboard"),
        single_column: true,
    });

    const esc = (v) => frappe.utils.escape_html(String(v == null ? "" : v));
    const idr = (n) => (window.sabina_erp && sabina_erp.format_idr ? sabina_erp.format_idr(n) : `Rp ${Number(n || 0).toLocaleString("id-ID")}`);

    const tabs = [
        { id: "crm", label: "4.6 CRM & Pelanggan", method: "sabina_erp.api.dashboards.get_crm_dashboard", render: renderCrm },
        { id: "scm", label: "4.7 SCM & Inventori", method: "sabina_erp.api.dashboards.get_scm_dashboard", render: renderScm },
        { id: "hrm", label: "4.8 HRM & Penjahit", method: "sabina_erp.api.dashboards.get_hrm_dashboard", render: renderHrm },
        { id: "sales", label: "4.9 Marketing & Sales", method: "sabina_erp.api.dashboards.get_sales_dashboard", render: renderSales },
        { id: "accounting", label: "Akuntansi & HPP", method: "sabina_erp.api.dashboards.get_accounting_dashboard", render: renderAccounting },
    ];

    const $root = $(`
        <div class="sabina-dash-wrap">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px;">
                <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
                    <a class="btn btn-sm sabina-btn-primary" href="/app/sabina-erp">&larr; Workspace SABINA ERP</a>
                    <a class="btn btn-sm btn-default" href="/app/home">ERPNext Home (All Modules)</a>
                    <a class="btn btn-sm btn-default" href="/app/sales-order">Sales Order</a>
                    <a class="btn btn-sm btn-default" href="/app/work-order">Work Order</a>
                    <a class="btn btn-sm btn-default" href="/app/purchase-order">Purchase Order</a>
                    <a class="btn btn-sm btn-default" href="/app/item">Katalog &amp; Ulos</a>
                </div>
            </div>
            <div role="tablist" aria-label="Modul SABINA ERP" class="sabina-tabs"></div>
            <div id="sabina-dash-panel" role="tabpanel" aria-live="polite"></div>
        </div>
    `).appendTo(page.body);

    const $tabList = $root.find(".sabina-tabs");
    const $panel = $root.find("#sabina-dash-panel");
    let activeIdx = 0;

    tabs.forEach((tab, idx) => {
        const $btn = $(`
            <button type="button" role="tab" id="tab-${tab.id}" aria-controls="sabina-dash-panel"
                    aria-selected="${idx === 0}" tabindex="${idx === 0 ? 0 : -1}" class="sabina-tab-btn">
                ${esc(tab.label)}
            </button>
        `);
        $btn.on("click", () => selectTab(idx));
        $btn.on("keydown", (e) => {
            if (e.key === "ArrowRight") {
                e.preventDefault();
                selectTab((idx + 1) % tabs.length, true);
            } else if (e.key === "ArrowLeft") {
                e.preventDefault();
                selectTab((idx - 1 + tabs.length) % tabs.length, true);
            }
        });
        $tabList.append($btn);
    });

    function selectTab(idx, focusBtn) {
        activeIdx = idx;
        $tabList.find("button").each(function (i) {
            $(this).attr("aria-selected", i === idx ? "true" : "false").attr("tabindex", i === idx ? 0 : -1);
            if (i === idx && focusBtn) this.focus();
        });
        loadTab(tabs[idx]);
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
        const safePct = Math.max(4, Math.min(100, Math.round(pct || 0)));
        return `
            <div style="margin-bottom:12px;">
                <div style="display:flex;justify-content:space-between;font-size:12px;">
                    <span style="font-weight:600;">${esc(label)}</span>
                    <span style="font-weight:700;color:var(--sabina-deep-teal);">${esc(rightText)}</span>
                </div>
                <div class="sabina-bar-track"><div class="sabina-bar-fill ${fillClass || ""}" style="width:${safePct}%;"></div></div>
            </div>`;
    }

    // 4.6 CRM RENDERER
    function renderCrm(d) {
        const total = Math.max(1, d.total_customers || 0);
        const segColors = { Retail: "", Reseller: "terracotta", Dropshipper: "", "Instansi B2B": "success" };
        const segHtml = (d.segments || []).length
            ? d.segments.map((s) => barRow(s.segment, `${s.count} (${Math.round((s.count / total) * 100)}%)`, (s.count / total) * 100, segColors[s.segment])).join("")
            : `<p class="text-muted">Belum ada data segmen pelanggan.</p>`;

        const radarHtml = (d.b2b_radar || []).length
            ? d.b2b_radar.map((c) => `
                <div class="sabina-list-row">
                    <div>
                        <a href="/app/customer/${encodeURIComponent(c.name)}" style="font-weight:700;color:var(--sabina-charcoal);">${esc(c.customer_name)}</a>
                        <div style="font-size:11px;color:var(--sabina-muted);">Motif Favorit: ${esc(c.custom_preferred_ulos || "-")} • Siklus: ${esc(c.custom_b2b_seminar_month || "Tahunan")}</div>
                    </div>
                    <span class="sabina-badge warning">Radar: ${esc(c.custom_b2b_seminar_month || "B2B")}</span>
                </div>`).join("")
            : `<p class="text-muted">Belum ada pelanggan Instansi B2B dengan bulan radar seminar.</p>`;

        const dirRows = (d.customers_directory || []).map((c) => `
            <tr>
                <td><a href="/app/customer/${encodeURIComponent(c.name)}" style="font-weight:600;">${esc(c.customer_name)}</a></td>
                <td><span class="sabina-badge info">${esc(c.custom_tipe_kemitraan || "Retail")}</span></td>
                <td>${esc(c.mobile_no || "-")}</td>
                <td>${esc(c.custom_preferred_ulos || "-")}</td>
                <td>${c.custom_plafon_kredit ? idr(c.custom_plafon_kredit) : esc(c.default_price_list || "-")}</td>
            </tr>`).join("");

        return `
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:16px;">
                <div>
                    <h3 style="margin:0;font-weight:700;">4.6 Dashboard Modul CRM & Segmentasi Pelanggan</h3>
                    <small class="text-muted">Data Live MariaDB • Normalisasi +62 & Pemetaan Price List Otomatis</small>
                </div>
                <button class="btn sabina-btn-primary" onclick="frappe.new_doc('Customer')">+ Tambah Pelanggan</button>
            </div>
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Customers", d.total_customers || 0, "Retail, Reseller, Dropshipper & B2B")}
                ${kpiCard("New Customers (30d)", `+${d.new_customers_30d || 0}`, "Akuisisi pelanggan baru", "success")}
                ${kpiCard("Repeat Retention", `${d.retention_pct || 0}%`, "Pelanggan dengan > 1 Sales Order")}
                ${kpiCard("Piutang Reseller Aktif", idr(d.reseller_receivables || 0), "Total tagihan tempo reseller", "accent")}
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Segmentasi Pelanggan & Auto Price List</h4>
                    <p class="sabina-card-sub">Tipe kemitraan otomatis menetapkan daftar harga saat membuat Sales Order.</p>
                    ${segHtml}
                </div>
                <div class="sabina-card innovation">
                    <h4 class="sabina-card-title">INOVASI CRM — Ulos Heritage Profiler & B2B Seminar Radar</h4>
                    <p class="sabina-card-sub">Pengingat siklus tahunan klien instansi B2B beserta preferensi motif kain Ulos.</p>
                    ${radarHtml}
                </div>
            </div>
            <div class="sabina-card">
                <h4 class="sabina-card-title">Direktori Pelanggan (Anti-Duplikat +62)</h4>
                <div style="overflow-x:auto;">
                    <table class="sabina-table">
                        <thead><tr><th>Pelanggan</th><th>Tipe Kemitraan</th><th>HP (+62)</th><th>Motif Ulos</th><th>Plafon / Price List</th></tr></thead>
                        <tbody>${dirRows || '<tr><td colspan="5" class="text-muted">Belum ada pelanggan.</td></tr>'}</tbody>
                    </table>
                </div>
            </div>`;
    }

    // 4.7 SCM RENDERER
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
            const badgeCls = needsOwner ? "warning" : "success";
            const badgeLbl = needsOwner ? "Pending Owner Approval" : (po.status || "Draft");
            return `
                <div class="sabina-list-row">
                    <div>
                        <a href="/app/purchase-order/${encodeURIComponent(po.name)}" style="font-weight:700;color:var(--sabina-charcoal);">${esc(po.name)} — ${esc(po.supplier)}</a>
                        <div style="font-size:12px;font-weight:600;color:var(--sabina-deep-teal);">Nilai: ${idr(po.grand_total)}</div>
                    </div>
                    <span class="sabina-badge ${badgeCls}">${esc(badgeLbl)}</span>
                </div>`;
        }).join("");

        const maxMoved = Math.max(1, ...((d.top_moving || []).map((m) => Number(m.moved_qty || 0))));
        const topHtml = (d.top_moving || []).map((m) =>
            barRow(m.item_name || m.item_code, `${Number(m.moved_qty || 0).toFixed(1)} ${m.uom || ""}`, (Number(m.moved_qty || 0) / maxMoved) * 100)
        ).join("");

        return `
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:16px;">
                <div>
                    <h3 style="margin:0;font-weight:700;">4.7 Dashboard Modul SCM, Inventori Ulos & Pengadaan</h3>
                    <small class="text-muted">Data Live Bin & Stock Ledger • Lead Time Daerah 3–5 Hari & Over-Receipt Guard 105%</small>
                </div>
                <button class="btn sabina-btn-primary" onclick="frappe.new_doc('Purchase Order')">+ Buat Purchase Order</button>
            </div>
            <div class="sabina-kpi-grid">
                ${kpiCard("Valuasi Persediaan", idr(d.inventory_valuation || 0), `Total Qty: ${Number(d.total_inventory_qty || 0).toFixed(1)} di gudang`)}
                ${kpiCard("Low Stock Alerts", `${d.low_stock_count || 0} Bahan Kritis`, "Menyentuh reorder / lead time", (d.low_stock_count || 0) > 0 ? "danger" : "success")}
                ${kpiCard("Purchase Order Aktif", `${d.open_po_count || 0} PO Berjalan`, "PO > Rp5jt wajib approval Owner", "warning")}
                ${kpiCard("Avg Lead Time Daerah", `${d.avg_lead_time_days || 4.0} Hari`, "Target pengrajin Tarutung/Samosir: 3–5 hari")}
            </div>
            <div class="sabina-card innovation">
                <h4 class="sabina-card-title">INOVASI SCM — Dynamic Regional Ulos Buffer Alert & Lead-Time Estimator (3–5 Hari)</h4>
                <p class="sabina-card-sub">Dihitung otomatis dari saldo Bin aktual terhadap batas reorder dan waktu tunggu pengrajin daerah.</p>
                <div style="overflow-x:auto;">
                    <table class="sabina-table">
                        <thead><tr><th>Kode & Nama Bahan</th><th>Stok Saat Ini</th><th>Reorder Level</th><th>Lead Time</th><th>Rekomendasi Order</th><th>Severity</th></tr></thead>
                        <tbody>${alertRows || '<tr><td colspan="6" class="text-muted">Semua stok bahan baku dalam kondisi aman (HEALTHY).</td></tr>'}</tbody>
                    </table>
                </div>
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Status Pembelian & Kontrol Approval PO (> Rp 5.000.000)</h4>
                    ${poHtml || '<p class="text-muted">Belum ada Purchase Order.</p>'}
                </div>
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Top-Moving Raw Materials (30 Hari Terakhir)</h4>
                    ${topHtml || '<p class="text-muted">Belum ada mutasi keluar bahan baku 30 hari terakhir.</p>'}
                </div>
            </div>`;
    }

    // 4.8 HRM RENDERER
    function renderHrm(d) {
        const load = d.tailor_load || { tailors: [], overloaded_count: 0, total_backlog_units: 0 };
        const p = d.latest_payout;
        const voucherHtml = p
            ? `
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:8px;">
                    <strong>Penjahit: ${esc(p.penjahit)} (${esc(p.name)})</strong>
                    <span class="sabina-badge ${p.qc_verified_by ? "success" : "warning"}">${p.qc_verified_by ? "QC Verified: " + esc(p.qc_verified_by) : "Menunggu QC Lead Tailor"}</span>
                </div>
                <table class="sabina-table" style="margin-bottom:12px;">
                    <thead><tr><th>Work Order</th><th>Model Tas</th><th>Qty QC</th><th>Tarif/Unit</th><th>Total</th></tr></thead>
                    <tbody>
                        ${(p.items || []).map((it) => `<tr><td>${esc(it.work_order_ref)}</td><td>${esc(it.item_tas)}</td><td>${esc(it.qty_selesai)} pcs</td><td>${idr(it.tarif_upah_per_unit)}</td><td><strong>${idr(it.total_upah)}</strong></td></tr>`).join("")}
                    </tbody>
                </table>
                <div style="background:var(--sabina-warm-cream);padding:12px;border-radius:8px;">
                    <div style="font-weight:700;color:var(--sabina-deep-teal);font-size:14px;">TOTAL CAIR KAS TUNAI (${esc(p.total_qty_selesai)} UNIT): ${idr(p.total_nominal_upah)}</div>
                    <div style="font-size:11px;color:var(--sabina-muted);margin:4px 0 10px;">Journal Entry: ${esc(p.journal_entry_ref || "Otomatis dibuat saat Submit")}</div>
                    <a class="btn sabina-btn-primary" style="width:100%;" href="/app/sabina-piecework-payout/${encodeURIComponent(p.name)}">Buka & Print Cash Voucher</a>
                </div>`
            : `<p class="text-muted">Belum ada dokumen Sabina Piecework Payout. Klik tombol di kanan atas untuk membuat voucher upah borongan.</p>`;

        const empRows = (d.employees || []).map((e) => {
            const isPerm = e.custom_worker_category === "Permanent";
            const tLoad = (load.tailors || []).find((t) => t.tailor === e.name || t.tailor === e.employee_name);
            const badgeCls = isPerm ? "success" : (tLoad && tLoad.status === "OVERLOADED" ? "danger" : "info");
            const badgeTxt = isPerm ? "Karyawan Tetap" : (tLoad ? `${tLoad.status} (${tLoad.utilization_pct}%)` : "Borongan Siap");
            return `
                <div class="sabina-list-row">
                    <div>
                        <a href="/app/employee/${encodeURIComponent(e.name)}" style="font-weight:700;color:var(--sabina-charcoal);">${esc(e.employee_name)}</a>
                        <div style="font-size:11px;color:var(--sabina-muted);">${esc(e.custom_worker_category || "")} • ${esc(e.custom_tailor_specialty || "-")}</div>
                    </div>
                    <span class="sabina-badge ${badgeCls}">${esc(badgeTxt)}</span>
                </div>`;
        }).join("");

        return `
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:16px;">
                <div>
                    <h3 style="margin:0;font-weight:700;">4.8 Dashboard Modul HRM, Penjadwalan & Upah Borongan</h3>
                    <small class="text-muted">3 Karyawan Tetap + Penjahit Borongan Musiman • Kapasitas Optimal 45 Unit/Minggu</small>
                </div>
                <button class="btn sabina-btn-primary" onclick="frappe.new_doc('Sabina Piecework Payout')">+ Buat Piecework Payout</button>
            </div>
            <div class="sabina-kpi-grid">
                ${kpiCard("Karyawan Tetap", `${d.permanent_employees || 0} Aktif`, "Workshop, Cutting, QC & Finishing", "success")}
                ${kpiCard("Penjahit Borongan", `${d.freelance_tailors || 0} Aktif`, "Skala fleksibel 300–500 unit/mgg")}
                ${kpiCard("Utilisasi Kapasitas", `${d.capacity_utilization_pct || 0}%`, `${load.overloaded_count || 0} penjahit berstatus OVERLOADED`, (load.overloaded_count || 0) > 0 ? "danger" : "accent")}
                ${kpiCard("Upah Borongan (MTD)", idr(d.piecework_expenses_mtd || 0), "Tercatat otomatis di Beban Upah")}
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card innovation">
                    <h4 class="sabina-card-title">INOVASI HRM — Tailor Piecework Allocation & Instant Cash Voucher</h4>
                    <p class="sabina-card-sub">Rekap unit lolos QC menjadi slip kas tunai & otomatis menjurnal beban upah borongan.</p>
                    ${voucherHtml}
                </div>
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Tenaga Kerja Tetap & Monitor Beban Kapasitas Penjahit</h4>
                    <p class="sabina-card-sub">Deteksi otomatis overload di atas 45 unit/minggu untuk rekrutmen borongan tambahan.</p>
                    ${empRows || '<p class="text-muted">Belum ada data karyawan.</p>'}
                </div>
            </div>`;
    }

    // 4.9 MARKETING & SALES RENDERER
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
                    <a href="/app/sales-order/${encodeURIComponent(o.name)}" style="font-weight:700;font-size:12px;color:var(--sabina-charcoal);">${esc(o.name)} • ${esc(o.customer)}</a>
                    <div style="font-size:11px;color:var(--sabina-muted);margin:4px 0 8px;">${esc((o.custom_customer_specifications || "").slice(0, 80))} • ${idr(o.grand_total)}</div>
                    <span class="sabina-badge ${st.badge}">${esc(o.custom_status_sampel || "Pending")} • DP: ${esc(o.custom_dp_status || "Unpaid")}</span>
                </div>`).join("");
            return `<div class="sabina-kanban-col"><div class="sabina-kanban-hdr">${esc(st.title)} (${matched.length})</div>${cards || '<div style="font-size:11px;color:var(--sabina-muted);">Tidak ada pesanan di tahap ini.</div>'}</div>`;
        }).join("");

        const totalChRev = Math.max(1, ...[(d.channel_sales || []).reduce((acc, x) => acc + Number(x.revenue || 0), 0)]);
        const chHtml = (d.channel_sales || []).map((c, idx) =>
            barRow(`${c.channel} (${c.order_count} order)`, `${idr(c.revenue)} (${Math.round((Number(c.revenue || 0) / totalChRev) * 100)}%)`, (Number(c.revenue || 0) / totalChRev) * 100, idx === 1 ? "terracotta" : "")
        ).join("");

        const dnHtml = (d.recent_deliveries || []).map((dn) => `
            <div class="sabina-list-row">
                <div>
                    <a href="/app/delivery-note/${encodeURIComponent(dn.name)}" style="font-weight:700;color:var(--sabina-charcoal);">${esc(dn.name)} — ${esc(dn.customer)}</a>
                    <div style="font-size:11px;color:var(--sabina-muted);">Resi: ${esc(dn.custom_nomor_resi || "-")} (${esc(dn.custom_ekspedisi || "-")}) • Ongkir: ${idr(dn.custom_ongkos_kirim_riil || 0)}</div>
                </div>
                <span class="sabina-badge success">${esc(dn.status || "Draft")}</span>
            </div>`).join("");

        return `
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:16px;">
                <div>
                    <h3 style="margin:0;font-weight:700;">4.9 Dashboard Marketing & Sales Multi-Kanal + ACC Portal</h3>
                    <small class="text-muted">12 Produk Katalog Standar + Pesanan Custom B2B • Lion Parcel & Kargo AWB</small>
                </div>
                <button class="btn sabina-btn-primary" onclick="frappe.new_doc('Sales Order')">+ Buat Sales Order</button>
            </div>
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Penjualan", idr(d.total_sales || 0), `Invoice MTD: ${idr(d.monthly_revenue || 0)}`)}
                ${kpiCard("Best-Selling Product", topProd ? topProd.item_name : "-", topProd ? `${topProd.total_qty} pcs terjual (${idr(topProd.total_amount)})` : "Belum ada penjualan", "success")}
                ${kpiCard("Custom Order Aktif", `${d.custom_orders_active || 0} Proyek B2B`, "Wajib Sample ACC & DP 30%", "accent")}
                ${kpiCard("DP Terverifikasi", idr(d.dp_verified_total || 0), "Masuk ke Rekening Usaha Sabina")}
            </div>
            <div class="sabina-card innovation">
                <h4 class="sabina-card-title">INOVASI MARKETING & SALES — Interactive Make-to-Order Sample Approval Pipeline (ACC Portal)</h4>
                <p class="sabina-card-sub">Work Order produksi massal otomatis diblokir hingga Sample Approved oleh Sabina Owner dan DP 30% Verified.</p>
                <div class="sabina-kanban">${kanbanHtml}</div>
            </div>
            <div class="sabina-two-col">
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Performa Penjualan Multi-Kanal</h4>
                    ${chHtml || '<p class="text-muted">Belum ada transaksi multi-kanal.</p>'}
                </div>
                <div class="sabina-card">
                    <h4 class="sabina-card-title">Pengiriman Ekspedisi Lion Parcel & Kargo (Wajib AWB Unik)</h4>
                    ${dnHtml || '<p class="text-muted">Belum ada Delivery Note.</p>'}
                </div>
            </div>`;
    }

    // ACCOUNTING & HPP RENDERER (Owner / Auditor Only)
    function renderAccounting(d) {
        return `
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:16px;">
                <div>
                    <h3 style="margin:0;font-weight:700;">Dashboard Keuangan, Arus Kas & HPP (Khusus Owner & Auditor)</h3>
                    <small class="text-muted">Pemisahan Kas Usaha dari Kas Pribadi • Double-Entry Real-Time</small>
                </div>
                <div style="display:flex;gap:8px;flex-wrap:wrap;">
                    <a class="btn sabina-btn-primary" href="/app/query-report/Sabina%20HPP%20Per%20Order">Laporan HPP Per Order</a>
                    <a class="btn sabina-btn-terracotta" href="/app/query-report/Sabina%20Reseller%20Receivables">Laporan Piutang Reseller</a>
                </div>
            </div>
            <div class="sabina-kpi-grid">
                ${kpiCard("Total Revenue", idr(d.total_revenue || 0), "Penjualan terealisasi (Sales Invoice)")}
                ${kpiCard("Total HPP (COGM)", idr(d.total_hpp || 0), "Bahan Baku + Upah Borongan")}
                ${kpiCard("Gross Profit", idr(d.gross_profit || 0), `Gross Margin: ${d.gross_margin_pct || 0}%`, "success")}
                ${kpiCard("Net Profit", idr(d.net_profit || 0), `Net Margin: ${d.net_margin_pct || 0}%`, (d.net_profit || 0) >= 0 ? "success" : "danger")}
                ${kpiCard("Net Cash Flow", idr(d.net_cash_flow || 0), `Masuk: ${idr(d.cash_inflows || 0)} • Keluar: ${idr(d.cash_outflows || 0)}`)}
                ${kpiCard("Outstanding Receivables", idr(d.outstanding_receivables || 0), "Piutang belum tertagih", "accent")}
            </div>`;
    }

    function loadTab(tab) {
        $panel.html(`<div class="sabina-card"><p class="text-muted" style="margin:0;">Memuat data live ERPNext untuk ${esc(tab.label)}...</p></div>`);
        frappe.call({
            method: tab.method,
            callback(r) {
                $panel.html(tab.render(r.message || {}));
            },
            error() {
                $panel.html(`
                    <div class="sabina-card innovation">
                        <h4 class="sabina-card-title">Akses Terbatas (Segregation of Duties)</h4>
                        <p style="margin:0;">Anda tidak memiliki izin untuk membuka tab ini. Dashboard Keuangan & Laba Rugi hanya dapat diakses oleh <strong>Sabina Owner</strong> atau <strong>Sabina Auditor</strong>.</p>
                    </div>`);
            },
        });
    }

    selectTab(0, false);
};

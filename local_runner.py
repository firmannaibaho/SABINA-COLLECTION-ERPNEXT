"""
SABINA ERP — Local Standalone Preview Server (FastAPI + SQLite)
Runs directly on Windows without Docker/WSL by wiring the REAL `sabina_erp`
Python controllers, master data, RBAC/SoD rules, HPP calculator, and live
dashboard metrics to a persistent local SQLite database.

For full Frappe/ERPNext deployment, use `docker/docker-compose.yml`.
"""

from __future__ import annotations

import pathlib
import sqlite3
import types
from contextlib import contextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from sabina_erp.controllers.accounting import summarize_financials, validate_payment_entry
from sabina_erp.controllers.crm import SabinaValidationError, validate_customer
from sabina_erp.controllers.hrm import calculate_weekly_tailor_load
from sabina_erp.controllers.manufacturing import calculate_hpp, validate_work_order
from sabina_erp.controllers.sales import sync_dp_status, validate_delivery_note, validate_sales_order
from sabina_erp.controllers.scm import evaluate_reorder_alerts, validate_purchase_order
from sabina_erp.setup.master_data import CATALOG_PRODUCTS, RAW_MATERIALS, SUPPLIERS, WORKFORCE
from sabina_erp.sabina_erp.doctype.sabina_piecework_payout.sabina_piecework_payout import (
    compute_piecework_totals,
    validate_qc_before_payout,
)
from sabina_erp.sabina_erp.doctype.sabina_sample_approval.sabina_sample_approval import (
    validate_sample_approval_doc,
)
from sabina_erp.utils.security import sanitize_error_response

APP_DIR = pathlib.Path(__file__).resolve().parent
DB_PATH = APP_DIR / "sabina_local.db"

app = FastAPI(title="SABINA ERP — Local Runtime", version="0.1.0")
app.mount("/assets/sabina_erp", StaticFiles(directory=str(APP_DIR / "sabina_erp" / "public")), name="sabina_assets")


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS items (
                item_code TEXT PRIMARY KEY,
                item_name TEXT NOT NULL,
                item_group TEXT NOT NULL,
                ulos_type TEXT,
                retail_price REAL DEFAULT 0,
                reseller_price REAL DEFAULT 0,
                dropship_price REAL DEFAULT 0,
                piecework_rate REAL DEFAULT 0,
                actual_qty REAL DEFAULT 0,
                reorder_level REAL DEFAULT 0,
                reorder_qty REAL DEFAULT 0,
                lead_time_days INTEGER DEFAULT 4,
                valuation_rate REAL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                tipe_kemitraan TEXT NOT NULL,
                mobile_no TEXT UNIQUE,
                preferred_ulos TEXT,
                default_price_list TEXT,
                credit_limit REAL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS sales_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_no TEXT UNIQUE,
                customer_name TEXT NOT NULL,
                channel TEXT NOT NULL,
                item_code TEXT NOT NULL,
                qty INTEGER NOT NULL,
                rate REAL NOT NULL,
                discount_pct REAL DEFAULT 0,
                grand_total REAL NOT NULL,
                is_custom_order INTEGER DEFAULT 0,
                specs TEXT DEFAULT '',
                sample_status TEXT DEFAULT 'Not Required',
                target_dp REAL DEFAULT 0,
                dp_paid REAL DEFAULT 0,
                dp_status TEXT DEFAULT 'Unpaid',
                wo_released INTEGER DEFAULT 0,
                awb_no TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS piecework_payouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tailor_name TEXT NOT NULL,
                item_code TEXT NOT NULL,
                qty_done INTEGER NOT NULL,
                rate REAL NOT NULL,
                total_wage REAL NOT NULL,
                qc_verified_by TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        # Seed 12 catalog products if empty
        if conn.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0:
            for p in CATALOG_PRODUCTS:
                conn.execute(
                    """INSERT INTO items (item_code, item_name, item_group, ulos_type, retail_price, reseller_price, dropship_price, piecework_rate, actual_qty, valuation_rate)
                       VALUES (?, ?, 'Tas Katalog Ritel', ?, ?, ?, ?, ?, 10, ?)""",
                    (p["item_code"], p["item_name"], p["ulos"], p["retail"], p["reseller"], p["dropship"], p["piecework"], p["retail"] * 0.55),
                )
            for idx, rm in enumerate(RAW_MATERIALS):
                # Make 2 Ulos fabrics intentionally low-stock so Reorder Alerts are live!
                qty = 3 if idx in (0, 2) else rm["reorder_level"] * 2
                conn.execute(
                    """INSERT INTO items (item_code, item_name, item_group, ulos_type, actual_qty, reorder_level, reorder_qty, lead_time_days, valuation_rate)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (rm["item_code"], rm["item_name"], rm["group"], rm["ulos"], qty, rm["reorder_level"], rm["reorder_qty"], rm["lead_time"], rm["valuation"]),
                )

        if conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
            seed_customers = [
                ("Bank Sumut Medan", "Instansi B2B", "+6281260001122", "Ulos Sadum", "B2B Instansi Price List", 0),
                ("Butik Etnik Medan (Reseller)", "Reseller", "+6281370002233", "Ulos Ragihidup", "Reseller Price List", 2000000),
                ("Rina Siahaan", "Retail", "+6281161003344", "Ulos Mangiring", "Standard Selling (Retail)", 0),
                ("Medan Craft Dropship", "Dropshipper", "+6285272004455", "Ulos Mandailing", "Dropshipper Price List", 0),
            ]
            conn.executemany(
                "INSERT INTO customers (customer_name, tipe_kemitraan, mobile_no, preferred_ulos, default_price_list, credit_limit) VALUES (?, ?, ?, ?, ?, ?)",
                seed_customers,
            )


init_db()


def _role_list(request: Request) -> list[str]:
    role = request.headers.get("X-Sabina-Role", "Sabina Owner")
    return [role]


@app.get("/api/dashboard/summary")
def api_dashboard_summary(request: Request):
    roles = _role_list(request)
    with get_db() as conn:
        cust_count = conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
        segments = [dict(r) for r in conn.execute("SELECT tipe_kemitraan AS segment, COUNT(*) AS count FROM customers GROUP BY tipe_kemitraan")]
        orders = [dict(r) for r in conn.execute("SELECT * FROM sales_orders ORDER BY id DESC")]
        raw_items = [dict(r) for r in conn.execute("SELECT * FROM items WHERE reorder_level > 0")]
        inv_val = conn.execute("SELECT COALESCE(SUM(actual_qty * valuation_rate), 0) FROM items").fetchone()[0]
        total_wages = conn.execute("SELECT COALESCE(SUM(total_wage), 0) FROM piecework_payouts").fetchone()[0]

    snapshots = [
        {
            "item_code": r["item_code"],
            "item_name": r["item_name"],
            "warehouse": "Gudang Bahan Baku Ulos - SC",
            "actual_qty": r["actual_qty"],
            "reorder_level": r["reorder_level"],
            "reorder_qty": r["reorder_qty"],
            "lead_time_days": r["lead_time_days"],
            "avg_daily_consumption": 1.5,
        }
        for r in raw_items
    ]
    alerts = evaluate_reorder_alerts(snapshots)
    total_sales = sum(o["grand_total"] for o in orders)
    cash_in = sum(o["dp_paid"] for o in orders)
    receivables = max(0.0, total_sales - cash_in)
    est_material = total_sales * 0.42

    accounting = None
    if "Sabina Owner" in roles or "Sabina Auditor" in roles:
        accounting = summarize_financials(
            sales_revenue=total_sales,
            cogs_material=est_material,
            piecework_wages=total_wages,
            operating_expenses=total_sales * 0.05,
            cash_inflows=cash_in,
            cash_outflows=est_material + total_wages,
            outstanding_receivables=receivables,
        )

    tailor_load = calculate_weekly_tailor_load(
        [{"tailor": w["employee_name"], "qty": 30, "produced_qty": 10} for w in WORKFORCE if w["category"] == "Freelance Tailor"]
    )

    return {
        "active_role": roles[0],
        "crm": {"total_customers": cust_count, "segments": segments},
        "scm": {"inventory_valuation": inv_val, "low_stock_count": len(alerts), "reorder_alerts": alerts},
        "hrm": {
            "permanent_employees": len([w for w in WORKFORCE if w["category"] == "Permanent"]),
            "freelance_tailors": len([w for w in WORKFORCE if w["category"] == "Freelance Tailor"]),
            "piecework_expenses": total_wages,
            "tailor_load": tailor_load,
        },
        "sales": {"total_orders": len(orders), "total_sales": total_sales, "orders": orders[:10]},
        "accounting": accounting,
        "catalog_count": len(CATALOG_PRODUCTS),
        "supplier_count": len(SUPPLIERS),
    }


@app.post("/api/sales-orders")
async def create_sales_order(request: Request):
    body = await request.json()
    roles = _role_list(request)
    try:
        with get_db() as conn:
            item = conn.execute("SELECT * FROM items WHERE item_code = ?", (body["item_code"],)).fetchone()
            if not item:
                raise SabinaValidationError("Produk katalog tidak ditemukan.")
            cust = conn.execute("SELECT * FROM customers WHERE customer_name = ?", (body["customer_name"],)).fetchone()
            if not cust:
                raise SabinaValidationError("Pelanggan tidak ditemukan.")

            qty = int(body.get("qty", 1))
            rate = float(body.get("rate") or (item["reseller_price"] if cust["tipe_kemitraan"] == "Reseller" else item["retail_price"]))
            discount_pct = float(body.get("discount_pct", 0))
            grand_total = round(qty * rate * (1 - discount_pct / 100.0), 2)

            doc = types.SimpleNamespace(
                custom_channel_penjualan=body.get("channel", "WhatsApp"),
                items=[types.SimpleNamespace(item_code=item["item_code"], qty=qty, rate=rate)],
                grand_total=grand_total,
                additional_discount_percentage=discount_pct,
                custom_owner_approved=1 if body.get("owner_approved") else 0,
                custom_is_custom_order=1 if body.get("is_custom_order") else 0,
                custom_customer_specifications=body.get("specs", ""),
                custom_status_sampel="Not Required",
                custom_nominal_dp=0,
                custom_dp_paid_amount=float(body.get("dp_paid", 0)),
                custom_dp_status="Unpaid",
            )
            validate_sales_order(
                doc,
                user_roles=roles,
                customer_tipe=cust["tipe_kemitraan"],
                customer_credit_limit=cust["credit_limit"],
                outstanding_receivable=0,
            )

            next_id = (conn.execute("SELECT COALESCE(MAX(id), 0) FROM sales_orders").fetchone()[0] or 0) + 1
            order_no = f"SO-SABINA-2026-{next_id:04d}"
            conn.execute(
                """INSERT INTO sales_orders
                   (order_no, customer_name, channel, item_code, qty, rate, discount_pct, grand_total,
                    is_custom_order, specs, sample_status, target_dp, dp_paid, dp_status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    order_no, cust["customer_name"], doc.custom_channel_penjualan, item["item_code"], qty, rate,
                    discount_pct, grand_total, doc.custom_is_custom_order, doc.custom_customer_specifications,
                    doc.custom_status_sampel, doc.custom_nominal_dp, doc.custom_dp_paid_amount, doc.custom_dp_status,
                ),
            )
        return {"status": "ok", "order_no": order_no, "sample_status": doc.custom_status_sampel, "dp_status": doc.custom_dp_status}
    except Exception as exc:
        return JSONResponse(status_code=400, content=sanitize_error_response(exc))


@app.post("/api/sales-orders/{order_no}/approve-sample")
async def approve_sample(order_no: str, request: Request):
    roles = _role_list(request)
    try:
        doc = types.SimpleNamespace(sales_order_ref=order_no, status_persetujuan="Sample Approved", ekspedisi_sampel="Lion Parcel")
        validate_sample_approval_doc(doc, user_roles=roles)
        with get_db() as conn:
            conn.execute("UPDATE sales_orders SET sample_status = 'Sample Approved' WHERE order_no = ?", (order_no,))
        return {"status": "ok", "order_no": order_no, "sample_status": "Sample Approved"}
    except Exception as exc:
        return JSONResponse(status_code=403, content=sanitize_error_response(exc))


@app.post("/api/sales-orders/{order_no}/release-wo")
async def release_work_order(order_no: str, request: Request):
    try:
        with get_db() as conn:
            row = conn.execute("SELECT * FROM sales_orders WHERE order_no = ?", (order_no,)).fetchone()
            if not row:
                raise SabinaValidationError("Sales Order tidak ditemukan.")
            wo = types.SimpleNamespace(qty=row["qty"], custom_is_sample_wo=0, sales_order=order_no, custom_sample_approval_ref=None)
            validate_work_order(
                wo,
                sales_order_info={
                    "custom_is_custom_order": row["is_custom_order"],
                    "custom_status_sampel": row["sample_status"],
                    "custom_dp_status": row["dp_status"],
                },
            )
            conn.execute("UPDATE sales_orders SET wo_released = 1 WHERE order_no = ?", (order_no,))
        return {"status": "ok", "order_no": order_no, "wo_released": True}
    except Exception as exc:
        return JSONResponse(status_code=400, content=sanitize_error_response(exc))


@app.get("/", response_class=HTMLResponse)
def index():
    return """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SABINA ERP — Sabina Collection Medan</title>
  <link rel="stylesheet" href="/assets/sabina_erp/css/sabina_erp.css" />
  <style>
    body { margin:0; font-family: Inter, system-ui, sans-serif; background:#FAF7F0; color:#292B2A; }
    header { background:#0D5550; color:#FAF7F0; padding:14px 24px; border-bottom:4px solid #B9684D; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; }
    main { max-width:1200px; margin:24px auto; padding:0 16px; }
    .grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:16px; margin-bottom:24px; }
    .card { background:#fff; border:1px solid #EAE8E2; border-radius:10px; padding:16px; box-shadow:0 1px 3px rgba(41,43,42,.06); }
    .kpi-label { font-size:12px; text-transform:uppercase; color:#5A5E5C; font-weight:600; }
    .kpi-val { font-size:24px; font-weight:700; color:#0D5550; margin-top:6px; font-variant-numeric:tabular-nums; }
    .badge { display:inline-block; padding:3px 8px; border-radius:6px; font-size:12px; font-weight:600; }
    .badge-warn { background:#FEF3C7; color:#9A5500; }
    .badge-ok { background:#DCFCE7; color:#156B45; }
    .badge-err { background:#FEE2E2; color:#A61C1C; }
    table { width:100%; border-collapse:collapse; font-size:14px; }
    th, td { text-align:left; padding:10px; border-bottom:1px solid #EAE8E2; }
    th { background:#FAF7F0; color:#292B2A; }
    label { display:block; font-size:13px; font-weight:600; margin-top:10px; }
    input, select, textarea { width:100%; padding:10px; margin-top:4px; border:1px solid #D5D2C8; border-radius:6px; box-sizing:border-box; }
    button { background:#0D5550; color:#fff; border:none; padding:10px 16px; border-radius:6px; cursor:pointer; font-weight:600; min-height:44px; }
    button.sec { background:#B9684D; }
    #msg { margin-top:12px; padding:10px; border-radius:6px; display:none; }
  </style>
</head>
<body>
  <header>
    <div style="display:flex;align-items:center;gap:12px;">
      <img src="/assets/sabina_erp/images/sabina_logo.svg" alt="SABINA ERP" height="36" />
      <span style="font-size:13px;opacity:.9;">Medan Batak Ulos Craftsmanship ERP</span>
    </div>
    <div style="display:flex;align-items:center;gap:8px;">
      <label for="roleSel" style="margin:0;color:#FAF7F0;">Active Role (SoD Test):</label>
      <select id="roleSel" style="width:auto;margin:0;min-height:38px;" onchange="loadDashboard()">
        <option value="Sabina Owner">Sabina Owner</option>
        <option value="Sabina Admin">Sabina Admin</option>
        <option value="Sabina Auditor">Sabina Auditor</option>
      </select>
    </div>
  </header>
  <main>
    <div class="grid" id="kpis"></div>
    <div style="display:grid;grid-template-columns:1fr 1.4fr;gap:20px;align-items:start;">
      <section class="card">
        <h2 style="margin-top:0;color:#0D5550;">Input Sales Order (Live Validation)</h2>
        <label>Customer</label>
        <select id="customer_name">
          <option>Bank Sumut Medan</option>
          <option>Butik Etnik Medan (Reseller)</option>
          <option>Rina Siahaan</option>
          <option>Medan Craft Dropship</option>
        </select>
        <label>Channel Penjualan</label>
        <select id="channel">
          <option>WhatsApp</option><option>Instagram</option><option>Offline Workshop</option><option>Marketplace</option>
        </select>
        <label>Produk Katalog (12 Model)</label>
        <select id="item_code">
          <option value="CAT-001">CAT-001 — Totebag Simanis (Rp 135.000)</option>
          <option value="CAT-003">CAT-003 — Tas Gemoy Ragihidup (Rp 225.000)</option>
          <option value="CAT-005">CAT-005 — Maha Bag Etnik (Rp 375.000)</option>
          <option value="CAT-012">CAT-012 — Tas Seminar Drill Ulos (Rp 150.000)</option>
        </select>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
          <div><label>Qty</label><input id="qty" type="number" value="10" min="1" /></div>
          <div><label>Diskon (%) [Admin Max 5%]</label><input id="discount_pct" type="number" value="0" min="0" max="50" /></div>
        </div>
        <label><input id="is_custom" type="checkbox" style="width:auto;" /> Pesanan Custom / B2B (Wajib Sample ACC & DP 30%)</label>
        <label>Spesifikasi Custom</label>
        <textarea id="specs" rows="2" placeholder="Contoh: Bordir Logo + Ulos Sadum"></textarea>
        <label>DP Dibayar (IDR)</label>
        <input id="dp_paid" type="number" value="0" />
        <button style="margin-top:14px;width:100%;" onclick="submitOrder()">Buat Sales Order</button>
        <div id="msg"></div>
      </section>

      <section class="card">
        <h2 style="margin-top:0;color:#0D5550;">SCM Reorder Alerts (Lead Time 3–5 Hari)</h2>
        <table><thead><tr><th>Bahan Baku</th><th>Stok</th><th>Reorder</th><th>Lead Time</th><th>Status</th></tr></thead><tbody id="alertsBody"></tbody></table>
        <h2 style="margin-top:24px;color:#0D5550;">Sales Orders & Custom Production Gate</h2>
        <table><thead><tr><th>Order</th><th>Customer</th><th>Total</th><th>Sample / DP</th><th>Aksi</th></tr></thead><tbody id="ordersBody"></tbody></table>
      </section>
    </div>
  </main>
  <script>
    const fmt = (n) => new Intl.NumberFormat("id-ID", {style:"currency", currency:"IDR", maximumFractionDigits:0}).format(n || 0);
    const hdr = () => ({ "Content-Type": "application/json", "X-Sabina-Role": document.getElementById("roleSel").value });
    function showMsg(text, ok) {
      const el = document.getElementById("msg");
      el.style.display = "block";
      el.style.background = ok ? "#DCFCE7" : "#FEE2E2";
      el.style.color = ok ? "#156B45" : "#A61C1C";
      el.textContent = text;
    }
    async function loadDashboard() {
      const r = await fetch("/api/dashboard/summary", { headers: hdr() });
      const d = await r.json();
      const accCard = d.accounting
        ? `<div class="card"><div class="kpi-label">Net Profit (Owner/Auditor)</div><div class="kpi-val">${fmt(d.accounting.net_profit)}</div></div>`
        : `<div class="card"><div class="kpi-label">Financial P&L (SoD Restricted)</div><div class="kpi-val" style="font-size:15px;color:#A61C1C;">Owner / Auditor Only</div></div>`;
      document.getElementById("kpis").innerHTML = `
        <div class="card"><div class="kpi-label">Total Customers (CRM)</div><div class="kpi-val">${d.crm.total_customers}</div></div>
        <div class="card"><div class="kpi-label">Total Sales (Multi-Channel)</div><div class="kpi-val">${fmt(d.sales.total_sales)}</div></div>
        <div class="card"><div class="kpi-label">Inventory Valuation (SCM)</div><div class="kpi-val">${fmt(d.scm.inventory_valuation)}</div></div>
        <div class="card"><div class="kpi-label">Low Stock Alerts</div><div class="kpi-val" style="color:#B9684D;">${d.scm.low_stock_count} Items</div></div>
        ${accCard}
      `;
      document.getElementById("alertsBody").innerHTML = d.scm.reorder_alerts.map(a => `
        <tr><td>${a.item_name}</td><td>${a.actual_qty}</td><td>${a.reorder_level}</td><td>${a.lead_time_days} hari</td>
        <td><span class="badge badge-warn">${a.severity} (Order ${a.recommended_order_qty})</span></td></tr>`).join("");
      document.getElementById("ordersBody").innerHTML = d.sales.orders.map(o => `
        <tr>
          <td><strong>${o.order_no}</strong><br/><small>${o.channel}</small></td>
          <td>${o.customer_name}</td>
          <td>${fmt(o.grand_total)}</td>
          <td><span class="badge ${o.sample_status==='Sample Approved'?'badge-ok':'badge-warn'}">${o.sample_status}</span><br/><small>DP: ${o.dp_status}</small></td>
          <td>
            ${o.is_custom_order && o.sample_status!=='Sample Approved' ? `<button class="sec" style="padding:4px 8px;min-height:32px;font-size:12px;" onclick="accSample('${o.order_no}')">ACC Sample</button>` : ''}
            ${!o.wo_released ? `<button style="padding:4px 8px;min-height:32px;font-size:12px;margin-top:4px;" onclick="releaseWo('${o.order_no}')">Release WO</button>` : '<span class="badge badge-ok">WO Released</span>'}
          </td>
        </tr>`).join("") || "<tr><td colspan='5'>Belum ada pesanan. Buat Sales Order di sebelah kiri.</td></tr>";
    }
    async function submitOrder() {
      const res = await fetch("/api/sales-orders", {
        method: "POST", headers: hdr(),
        body: JSON.stringify({
          customer_name: document.getElementById("customer_name").value,
          channel: document.getElementById("channel").value,
          item_code: document.getElementById("item_code").value,
          qty: Number(document.getElementById("qty").value),
          discount_pct: Number(document.getElementById("discount_pct").value),
          is_custom_order: document.getElementById("is_custom").checked,
          specs: document.getElementById("specs").value,
          dp_paid: Number(document.getElementById("dp_paid").value),
        }),
      });
      const data = await res.json();
      if (res.ok) { showMsg("Berhasil membuat " + data.order_no, true); loadDashboard(); }
      else { showMsg("Validasi Ditolak: " + data.message, false); }
    }
    async function accSample(no) {
      const res = await fetch(`/api/sales-orders/${no}/approve-sample`, { method: "POST", headers: hdr() });
      const data = await res.json();
      if (res.ok) { showMsg("Sample ACC disetujui oleh Owner untuk " + no, true); loadDashboard(); }
      else { showMsg("Ditolak SoD: " + data.message, false); }
    }
    async function releaseWo(no) {
      const res = await fetch(`/api/sales-orders/${no}/release-wo`, { method: "POST", headers: hdr() });
      const data = await res.json();
      if (res.ok) { showMsg("Work Order produksi massal dirilis untuk " + no, true); loadDashboard(); }
      else { showMsg("Production Gate Blocked: " + data.message, false); }
    }
    loadDashboard();
  </script>
</body>
</html>"""


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)

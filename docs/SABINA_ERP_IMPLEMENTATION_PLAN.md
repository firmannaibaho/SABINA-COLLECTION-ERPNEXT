# SABINA ERP — SYSTEM ANALYSIS & IMPLEMENTATION PLAN

**Document Version:** 1.0.0-DRAFT  
**Date:** 2026-11-29  
**Target Enterprise:** Sabina Collection (Medan, Sumatera Utara)  
**Core Framework:** Frappe Framework & ERPNext (Custom App: `sabina_erp`)  
**Status:** PENDING APPROVAL (NO CORE SOURCE CODE MODIFIED)

---

## DAFTAR ISI
1. [Ringkasan Eksekutif & Baseline Proyek](#1-ringkasan-eksekutif--baseline-proyek)
2. [Task 1 — Repository & Technical Environment Audit](#2-task-1--repository--technical-environment-audit)
3. [Task 2 — Pemetaan Kebutuhan Bisnis ke Modul ERPNext](#3-task-2--pemetaan-kebutuhan-bisnis-ke-modul-erpnext)
4. [Task 3 — Analisis & Desain Antarmuka (Bab IV)](#4-task-3--analisis--desain-antarmuka-bab-iv)
5. [Task 4 — Jaminan Keamanan & Kendali Internal (Bab V)](#5-task-4--jaminan-keamanan--kendali-internal-bab-v)
6. [Task 5 — Arsitektur Teknis Sistem (Frappe Custom App)](#6-task-5--arsitektur-teknis-sistem-frappe-custom-app)
7. [Task 6 — Roadmap Implementasi 10 Iterasi](#7-task-6--roadmap-implementasi-10-iterasi)
8. [Matriks Manajemen Risiko & Kompatibilitas](#8-matriks-manajemen-risiko--kompatibilitas)
9. [Identifikasi Gap Kebutuhan & Rekomendasi Keputusan Bisnis](#9-identifikasi-gap-kebutuhan--rekomendasi-keputusan-bisnis)

---

## 1. RINGKASAN EKSEKUTIF & BASELINE PROYEK

### 1.1 Latar Belakang Bisnis Sabina Collection
Sabina Collection adalah unit usaha kriya kerajinan tangan (handicraft) dan manufaktur tas etnik modern yang didirikan pada tahun 2017, berlokasi di **Jl. Pelajar No. 52, Teladan Timur, Kec. Medan Kota, Kota Medan, Sumatera Utara**.

Nilai keunggulan (value proposition) Sabina Collection bertumpu pada perpaduan warisan budaya adiluhung Sumatera Utara berupa **kain tenun Ulos tradisional Batak** (*Ulos Ragihidup, Ulos Mangiring, Ulos Sadum Lama, Ulos Mandailing, Ulos Hande-hande, dan Ulos Tarutung*) dengan berbagai material industri pendukung modern, mencakup:
- Kulit sapi asli (genuine cow leather).
- Kulit sintetis premium.
- Kain kanvas berkualitas tinggi.
- Kain drill.
- Karung laminating unik.
- Aksesori logam, resleting YKK/standar, dan kain inner furing.

### 1.2 Model Operasional & Skala Bisnis
Sabina Collection beroperasi dengan 2 model bisnis utama:
1. **Produk Katalog Ritel & Reseller (12 Model Tas Standar)**:
   - Terdiri dari 12 varian model tas budaya modern dengan rentang harga jual Rp135.000 hingga Rp375.000 (antara lain: *Totebag Simanis, Amena Bag, Tas Gemoy Ragihidup, Layla Bag, Maha Bag Etnik*).
   - Lini produk eksklusif tas kulit sapi asli premium dengan kapasitas produksi terbatas (1–2 unit per hari).
2. **Produk Pesanan Custom & Instansi (B2B Make-to-Order)**:
   - Pengadaan tas seminar, workshop, suvenir dinas pemerintahan, perbankan, perhotelan, dan korporat swasta.
   - Pola fluktuasi produksi musiman (*seasonal demand*):
     - *Low Season* (Januari–Agustus): Rata-rata 100 tas per bulan.
     - *High Season* (September–Desember): Melonjak signifikan mencapai 300–500 tas per minggu.
3. **Struktur Tenaga Kerja**:
   - 3 orang karyawan tetap (manajemen workshop, pemotongan pola utama, kontrol operasional).
   - Jaringan penjahit lepas (borongan) yang dikontrak secara fleksibel mengikuti kurva lonjakan pesanan instansi.
4. **Kanal Pemasaran & Logistik**:
   - Pemasaran multi-kanal luring (workshop langsung) dan daring (WhatsApp Business, Instagram, Facebook, dan Marketplace).
   - Pengiriman kurir lokal, ekspedisi ritel (Lion Parcel), dan kargo darat/udara.

### 1.3 Permasalahan Bisnis Utama Mitra
Berdasarkan investigasi pada dokumen *Week 11 ESD (1).pdf*:
1. **Pencatatan Operasional 100% Manual**: Seluruh transaksi pesanan katalog/custom, master pelanggan, status pengerjaan, dan pencatatan kas belum menggunakan aplikasi terkomputerisasi maupun spreadsheet, memicu risiko tinggi kehilangan data (*data loss*) dan miskomunikasi status pesanan.
2. **Risiko Kehabisan Bahan Baku Kritis (Stockout)**: Variasi kain Ulos daerah didatangkan langsung dari pengrajin daerah (Tarutung, Samosir, Tapanuli) dengan harga sangat bervariasi (Rp25.000 s.d. Rp3.500.000 per lembar). Ketiadaan pencatatan saldo stok real-time sering memicu kehabisan stok mendadak, sementara lead time pengadaan bahan baku memakan waktu **3 hingga 5 hari kerja**.
3. **Pencampuran Kas Usaha dan Kas Pribadi**: Keuangan operasional masih tercampur dengan rekening pribadi pemilik. Usaha belum memiliki Laporan Laba Rugi terstandar, Laporan Arus Kas (*Cash Flow*), maupun rekapitulasi pajak.
4. **Ketiadaan Otomasi HPP & Dokumentasi Limbah**: Perhitungan Harga Pokok Produksi (HPP) masih dihitung kasar manual; sisa potongan limbah kain Ulos dan kulit berharga terbuang tanpa pencatatan kuantitas sisa untuk pemanfaatan ulang (*secondary handicraft*).

### 1.4 Sasaran Proyek SABINA ERP
Mengembangkan dan mengkustomisasi sistem ERP terintegrasi berbasis **Frappe Framework & ERPNext** bernama **SABINA ERP** untuk mendigitalkan seluruh proses bisnis inti (CRM, SCM, HRM, Marketing & Sales, Manufacturing, dan Accounting) secara terisolasi melalui custom Frappe application tanpa merusak integritas core ERPNext.

## 2. TASK 1 — REPOSITORY & TECHNICAL ENVIRONMENT AUDIT

### 2.1 Audit Repositori Fisik
Investigasi langsung pada workspace `c:\Users\firman\Documents\KULIAH\Semester 7\esd\Sabina ERP\erpnext` menunjukkan hasil sebagai berikut:
- **Git Metadata**:
  - Remote URL: `https://github.com/frappe/erpnext.git`
  - Current Branch: `develop`
  - Current Commit: `7499f98092ffea36de5e58a3b2e74fb712640672` (Merge PR #67700)
  - Working Tree: Bersih (Clean); tidak ada modifikasi pada file inti ERPNext.
- **Versi Terdeteksi**:
  - `erpnext/__init__.py`: `__version__ = "17.0.0-dev"`
  - Status rilis: Merupakan branch hulu (*upstream bleeding-edge development*) yang sedang aktif dikembangkan untuk versi ERPNext 17.
- **Struktur Repositori**:
  - Hanya berisi source code modul ERPNext (`erpnext/accounts`, `erpnext/selling`, `erpnext/stock`, dsb.).
  - Tidak terdapat direktori bench (`frappe-bench`), tidak ada framework `frappe`, dan tidak ada direktori `sites/`.

### 2.2 Audit Lingkungan Sistem Host (Windows 11)
- **Sistem Operasi**: Windows 11 Enterprise/Pro (NT 10.0).
- **Python**: Python 3.12 terpasang secara lokal di sistem host.
- **Frappe Dependencies**:
  - CLI `bench` tidak terinstal pada PATH Windows.
  - Runtime `docker` tidak terinstal / tidak terdeteksi pada PATH Windows.
  - Subsystem `WSL` mengembalikan proteksi hak akses pengguna (`Wsl/E_ACCESSDENIED`).
  - Basis data `MariaDB` dan in-memory broker `Redis` tidak berjalan sebagai service di host.

### 2.3 Analisis Kesenjangan Teknis & Risiko Kompatibilitas

| Aspek Penilaian | Kondisi Saat Ini | Potensi Masalah / Dampak | Solusi & Strategi Arsitektur |
| :--- | :--- | :--- | :--- |
| **Branch Develop (v17-dev)** | Repositori berada pada branch `develop` | Branch `develop` mengalami perubahan harian (*nightly breaking changes*), perombakan skema tabel, dan bug sementara yang dapat menggagalkan migrasi database. | Pinning commit saat ini untuk dev offline, atau mengganti referensi target deployment ke versi stabil (**ERPNext v15 LTS** atau **v16 Stable**). Seluruh kustomisasi dikembangkan strictly kompatibel dengan API DocType v15/v16/v17. |
| **Sistem Operasi Windows** | Windows 11 native | Frappe Framework dirancang berbasis arsitektur POSIX (membutuhkan fork process Gunicorn, symlink bench, cron daemon, socket Redis). Tidak dapat berjalan stabil langsung di cmd/powershell Windows. | Menggunakan lingkungan terisolasi: **Docker Container (frappe_docker)** atau **WSL2 Linux (Ubuntu 22.04 LTS)** pada tahap deployment, sementara penyusunan kode aplikasi kustom dilakukan di workspace ini. |
| **Ketiadaan Frappe Core** | Hanya folder `erpnext/` | ERPNext adalah aplikasi turunan (*plugin application*) yang tidak dapat berjalan mandiri tanpa framework `frappe`. | Mengonfigurasi arsitektur Frappe Bench standar: bench mengelola `apps/frappe`, `apps/erpnext`, dan custom app `apps/sabina_erp`. |
| **Prinsip Non-Invasif** | Folder core berada di root workspace | Risiko pengembang pemula memodifikasi langsung file controller di `erpnext/stock` atau `erpnext/selling`, yang akan tertimpa saat update. | **Aturan Ketat (Zero Core Modification)**: Seluruh Custom DocType, Custom Field, Client Script, Server Script, dan Print Format diisolasi 100% pada custom app Frappe baru: `sabina_erp`. |

## 3. TASK 2 — PEMETAAN KEBUTUHAN BISNIS KE MODUL ERPNEXT

Berdasarkan dokumen *Week 11 ESD (1).pdf* (analisis DFD Level 0, 1, 2, Kamus Data, dan Deskripsi Entitas 3.3.1 s.d. 3.3.24), seluruh kebutuhan bisnis Sabina Collection dipetakan secara terstruktur ke modul standar ERPNext:

### 3.1 Matriks Pemetaan Entitas Bisnis ke ERPNext DocType

| Entitas Dokumen ESD | Modul ERPNext Terkait | DocType Standar ERPNext | Kustomisasi Tambahan (Custom Fields / DocType) |
| :--- | :--- | :--- | :--- |
| **PRODUK (12 Model Tas Standar)** | Stock / Selling | `Item` | Field kustom: `custom_model_katalog`, `custom_jenis_ulos`, `custom_dimensi_tas`, `custom_is_catalog_product` (Checkbox). |
| **VARIAN_ULOS** | Stock / Buying | `Item` & `Item Variant` / `Item Attribute` | Varian jenis Ulos: *Sadum, Ragihidup, Mangiring, Mandailing, Hande-hande, Tarutung*. Field kustom: `custom_motif_ulos`, `custom_daerah_asal`. |
| **DAFTAR_HARGA** | Selling | `Price List` & `Item Price` | Skema Price List terpisah: *Standar Ritel*, *Reseller*, *Dropshipper*, dan *Pesanan B2B Instansi*. |
| **BAHAN_BAKU** | Stock | `Item` & `Bin` | Bahan baku utama & pendukung (*Kulit Sapi Asli, Kulit Sintetis, Kanvas, Drill, Karung Laminating, Aksesori, Resleting*). Pengaturan `Reorder Level` otomatis dengan safety stock buffer 3–5 hari. |
| **PEMASOK** | Buying | `Supplier` | Data pengrajin Ulos daerah (Tapanuli/Tarutung) dan toko bahan di Medan (*Sumber Makmur, King Jaya*). Default pembayaran: Tunai (Cash). |
| **PEMBELIAN & DETAIL** | Buying / Stock | `Purchase Order` & `Purchase Receipt` | Pencatatan pengadaan kain Ulos per lembar (Rp25rb–Rp3,5jt) dan bahan pendukung. Otomasi update saldo stok gudang (*Stock Ledger Entry*). |
| **PELANGGAN** | CRM / Selling | `Customer` | Pengelompokan `Customer Group`: *Ritel*, *Reseller*, *Dropshipper*, *Instansi/B2B*. Pengaturan batas kredit (*Credit Limit*) khusus reseller. |
| **PESANAN & DETAIL** | Selling | `Sales Order` & `Sales Order Item` | Field kustom: `custom_channel_penjualan` (*WhatsApp, Instagram, Facebook, Offline Workshop, Marketplace*), `custom_status_sampel`, `custom_nominal_dp`. |
| **ALUR SAMPEL B2B** | Selling / Manufacturing | *Custom DocType*: `Sabina Sample Approval` | Dokumen pelacakan pembuatan 1 unit tas prototipe, pengiriman ke instansi, verifikasi revisi, hingga persetujuan (ACC) pelanggan sebelum mass-cut. |
| **PENGIRIMAN** | Stock | `Delivery Note` | Field kustom ekspedisi: `custom_ekspedisi` (*Lion Parcel, Kargo Khusus*), `custom_nomor_resi` (AWB), `custom_ongkir_riil`. |
| **RETUR PENJUALAN** | Selling / Stock | `Sales Invoice` (is_return=1) / `Credit Note` | Penanganan retur pelanggan/cacat produksi secara kekeluargaan, penyesuaian stok masuk kembali, dan penerbitan nota kredit. |
| **PENJAHIT & SDM** | HR / Manufacturing | `Employee` & `Workstation` | Pembedaan 3 karyawan tetap (Bulanan) dan penjahit lepas (Borongan per proyek/unit). |
| **BOM & DETAIL_BOM** | Manufacturing | `BOM` & `BOM Item` | Formula bahan baku tas (lembar ulos, meter kanvas/drill/furing, aksesoris) per model tas katalog maupun tas pesanan khusus. |
| **PRODUKSI & WORK ORDER**| Manufacturing | `Work Order` & `Job Card` | Perintah kerja produksi. Penjadwalan alokasi penjahit borongan harian/mingguan dan pelacakan progres per stasiun kerja. |
| **PEMAKAIAN BAHAN & LIMBAH**| Manufacturing / Stock | `Stock Entry` (Manufacture) | Field kustom & child table: `custom_sisa_limbah` (mencatat berat/panjang sisa potongan kain ulos & perca kulit untuk daur ulang). |
| **BIAYA & HPP** | Manufacturing / Accounts | `Stock Entry` & `Stock Ledger` | Kalkulasi otomatis HPP: Biaya Bahan Baku Langsung + Upah Tenaga Kerja Borongan + Biaya Overhead (listrik & penolong). |
| **UPAH BORONGAN** | HR / Accounts | *Custom DocType*: `Sabina Piecework Payout` | Rekapitulasi unit selesai penjahit borongan dari Job Card menjadi voucher kas tunai. |
| **PEMBAYARAN & KAS** | Accounts | `Payment Entry` & `Journal Entry` | Pemisahan rekening operasional Sabina Collection dari rekening pribadi. Pencatatan pembayaran tunai supplier, upah, dan pelunasan piutang reseller. |
| **PIUTANG RESELLER** | Accounts | `Sales Invoice` & `Accounts Receivable` | Pengelolaan jatuh tempo piutang reseller terpercaya dengan penalti pembekuan pesanan baru jika limit terlampaui. |
| **LAPORAN KEUANGAN** | Accounts | Standard Financial Reports | Laporan Laba Rugi (*Profit and Loss Statement*) dan Laporan Arus Kas (*Cash Flow Statement*) real-time. |

---

### 3.2 Analisis Kebutuhan 6 Area Fungsional Enterprise

#### A. Customer Relationship Management (CRM)
- **Struktur Pelanggan**: Mengklasifikasikan pelanggan ke dalam segmentasi Ritel Umum, Reseller, Dropshipper, dan Klien Korporat/Instansi (Bank, BUMN, Dinas Pemda, Hotel).
- **Pelacakan Lead & Interaksi Multi-Kanal**: Menangkap lead dari chat WhatsApp, direct message Instagram, inbox Facebook, maupun kunjungan langsung ke workshop Jl. Pelajar No. 52 Medan.
- **Histori Transaksi Terpadu**: Merekam riwayat belanja, preferensi motif Ulos favorit pelanggan, repeat-order interval, dan catatan khusus preferensi kemasan.

#### B. Supply Chain Management (SCM)
- **Pengadaan Dual-Sourcing**:
  - *Pengrajin Daerah (Batak Toba/Tarutung/Samosir)*: Pengadaan kain tenun tradisional per lembar. Karena motif dan kehalusan tenun unik, harga berkisar Rp25.000 s.d. Rp3.500.000 per lembar.
  - *Toko Bahan Lokal Medan (Sumber Makmur, King Jaya)*: Pengadaan kulit sapi, sintetis, kain drill, furing, karung laminating, busa ati, dan ritsleting.
- **Buffer Stock & Lead Time 3–5 Hari**: Pengadaan antarkota membutuhkan waktu pengiriman 3–5 hari. Sistem mengaktifkan *Automatic Reorder Level* pada modul Stock saat kuantitas bahan mendekati titik kritis minimum buffer.
- **Logistik Ekspedisi Terintegrasi**: Pengiriman pesanan melalui Lion Parcel dan kargo dicatat nomor AWB/Resi dan ongkos kirim aktualnya langsung pada dokumen `Delivery Note`.

#### C. Human Resource Management (HRM)
- **Struktur Ketenagakerjaan Hibrida**:
  - *3 Karyawan Tetap*: Bertanggung jawab atas administrasi sistem, pemotongan bahan baku utama (*cutting*), kontrol kualitas akhir (*finishing & QC*), dan pengemasan.
  - *Penjahit Borongan (Freelance Tailors)*: Tenaga kerja fleksibel yang diberdayakan saat pesanan melonjak drastis (khususnya musim suvenir instansi akhir tahun 300–500 pcs/minggu).
- **Alokasi Tugas & Pelacakan Upah Borongan**: Sistem membagikan tugas kerja penjahitan melalui `Job Card` dan menghitung akumulasi unit selesai untuk pembayaran upah tunai mingguan/per proyek secara transparan.

#### D. Marketing & Sales
- **Katalog 12 Model Standar**: Penyajian data produk katalog tetap dengan variasi Ulos dan bahan kulit/kanvas (Totebag Simanis, Amena Bag, dsb.).
- **Tingkatan Harga (Multi-Tier Pricing)**: Mengotomatiskan selisih harga katalog antara pembeli eceran (ritel), reseller (diskon khusus kuantitas), dan dropshipper.
- **Make-to-Order & Gerbang Validasi Sampel**: Untuk pesanan custom B2B, sistem menerapkan *Approval Gate*: produksi massal dilarang berjalan sebelum pembuatan 1 unit sampel selesai, dikirim, dan disetujui resmi (ACC) oleh pemesan.
- **Pengelolaan Down Payment (DP)**: Penerimaan DP minimal 30%–50% sebelum bahan baku dialokasikan ke lantai produksi.

#### E. Manufacturing & Production
- **Multi-BOM & Resep Produksi**: Menstandarkan komposisi bahan per tas katalog standar dan memungkinkan pembuatan BOM ad-hoc untuk pesanan instansi custom.
- **Pencatatan Limbah Kain & Kulit**: Mendokumentasikan sisa potongan Ulos dan perca kulit (*scrap*) pada saat penyelesaian Work Order guna mencegah kebocoran material dan membuka peluang utilisasi produk turunan (*souvenir gantungan kunci, dompet koin etnik*).
- **Perhitungan Otomatis HPP (Harga Pokok Produksi)**:
  $$\text{HPP Total} = \text{Biaya Bahan Baku Riil} + \text{Biaya Upah Borongan} + \text{Alokasi Overhead Usaha}$$

#### F. Accounting & Finance
- **Pemisahan Entitas Finansial**: Memastikan 100% arus dana bisnis Sabina Collection terisolasi dari rekening pribadi pemilik melalui bagan akun (*Chart of Accounts*) terstruktur.
- **Manajemen Kas Tunai (Petty Cash)**: Mengingat pengrajin Ulos daerah dan penjahit borongan dibayar tunai (*cash*), sistem mengelola buku kas kecil dengan rekonsiliasi voucher pembayaran.
- **Pelaporan Finansial Real-Time**: Menyajikan Laporan Laba Rugi (*Income Statement*), Laporan Arus Kas (*Cash Flow*), dan Neraca Saldo secara instan tanpa menunggu rekap bulanan manual.

## 4. TASK 3 — ANALISIS & DESAIN ANTARMUKA (BAB IV)

Merujuk pada dokumen akademik *Final Project Bab_IV_V_ERP.docx*, bab ini merumuskan perancangan antarmuka pengguna yang ergonomis, kontekstual dengan industri kriya Batak, dan mematuhi standar aksesibilitas universal.

### 4.1 Ruang Lingkup Kebutuhan Antarmuka
Antarmuka Sabina ERP dirancang di atas antarmuka **Frappe Desk Workspace** yang disederhanakan dan disesuaikan untuk 2 pengguna utama:
1. **Pemilik Usaha (Owner / Executive Desk)**: Fokus pada ringkasan KPI eksekutif, profitabilitas harian, monitoring saldo kas terpisah, persetujuan over-budget/kredit, dan approval sampel B2B.
2. **Admin Operasional (Operational Desk)**: Fokus pada kecepatan input pesanan multi-kanal, tracking sampel, pemantauan stok bahan baku di bawah batas aman, penugasan penjahit, dan penginputan nomor resi pengiriman.

### 4.2 Sistem Desain dan Standar Visual

#### A. Tipografi & Hierarki Data
- **Font Utama**: *Inter* (bawaan Frappe UI) dengan fallback *system-ui, -apple-system, Segoe UI, Roboto*.
- **Hierarki Data**:
  - *Display / Page Title*: 20px / Semi-Bold (Weight: 600).
  - *Card Header / Section Heading*: 16px / Medium (Weight: 500).
  - *Data Field Label*: 12px / Regular (Weight: 400), Muted Gray (`#6B7280`).
  - *Data Value / Input Text*: 14px / Regular (Weight: 400), Neutral Dark (`#1F2937`).
  - *Monospace Numbering*: *JetBrains Mono* / *Roboto Mono* untuk Nomor Resi AWB, Nomor Dokumen SO/PO/WO, dan Nilai Finansial (Rupiah).
- **Format Finansial**: Seluruh nilai moneter diformat dengan standar Rupiah Indonesia: `Rp #.##0` (contoh: `Rp 250.000`).

#### B. Palet Warna Etnik Modern (Batak Heritage & Leather)
Menghadirkan identitas kultural Sabina Collection namun tetap profesional dan memenuhi kontras aksesibilitas WCAG:
- **Primary Color — Maroon Ulos**: `#8B1E24` (Warna dominan tenun Sadum/Ragihidup; digunakan untuk Navbar Brand, Primary Action Buttons, Active Tabs).
- **Secondary Accent — Emas Songket / Ochre**: `#C68A14` (Aksen kultural benang emas Ulos; digunakan untuk Badge Status 'Sampel ACC', Icon Peringatan, Highlight).
- **Neutral Dark — Hitam Kulit Sapi**: `#1F2937` (Teks utama dan card outlines; kontras tinggi di atas latar terang).
- **Neutral Light — Kanvas / Furing Alami**: `#F9FAFB` (Latar belakang workspace dan container tabel).
- **Semantic Colors**:
  - *Success (Approved / Lunas / Selesai)*: `#15803D` (Forest Green).
  - *Warning (Stok Menipis / Sampel Direvisi / Lead Time)*: `#B45309` (Warm Amber).
  - *Danger (Stockout / Pesanan Ditolak / Piutang Macet)*: `#B91C1C` (Deep Crimson Red).
  - *Info (Dalam Proses / Pengiriman Ekspedisi)*: `#1D4ED8` (Royal Blue).

### 4.3 User Flow Proses Bisnis Terpadu
Sistem mengotomatisasi 5 aliran kerja utama:
1. **Alur Pesanan Katalog Ritel/Reseller**:  
   Lead Chat $\rightarrow$ Sales Order $\rightarrow$ Verifikasi Pembayaran (Kas/Bank) $\rightarrow$ Cek Stok Jadi $\rightarrow$ Delivery Note (Input Resi Lion Parcel) $\rightarrow$ Sales Invoice $\rightarrow$ Selesai.
2. **Alur Pesanan Custom B2B & Validasi Sampel (Make-to-Order)**:  
   Permintaan Instansi $\rightarrow$ Penawaran Harga (Quotation) $\rightarrow$ Sales Order $\rightarrow$ Dokumen `Sabina Sample Approval` diterbitkan $\rightarrow$ Work Order Pembuatan 1 Sampel $\rightarrow$ Pengiriman Sampel ke Klien $\rightarrow$ Gerbang Konfirmasi (ACC atau Revisi) $\rightarrow$ Jika ACC $\rightarrow$ Penerimaan DP (30%–50%) $\rightarrow$ Rilis Work Order Produksi Massal $\rightarrow$ Pengiriman & Pelunasan.
3. **Alur Pengadaan Bahan Baku & Mitigasi Lead Time**:  
   Peringatan Buffer Stok Tercapai $\rightarrow$ Purchase Order ke Pengrajin Ulos / Toko Medan $\rightarrow$ Status Dalam Perjalanan (Lead time 3–5 hari) $\rightarrow$ Penerimaan Fisik di Workshop (`Purchase Receipt`) $\rightarrow$ Verifikasi Kualitas $\rightarrow$ Pengeluaran Kas Tunai / Transfer Bank $\rightarrow$ Saldo Stok Otomatis Terbarui.
4. **Alur Produksi, Penjahit Borongan & Limbah**:  
   Work Order Aktif $\rightarrow$ Alokasi `Job Card` ke Karyawan Tetap (Cutting) & Penjahit Borongan (Sewing) $\rightarrow$ Monitoring Progres $\rightarrow$ Penyelesaian Penjahitan $\rightarrow$ Pencatatan Pemakaian Aktual & Sisa Limbah (`custom_sisa_limbah`) $\rightarrow$ QC Finishing $\rightarrow$ Pembuatan Voucher Upah Borongan (`Sabina Piecework Payout`).
5. **Alur Piutang Reseller & Pelunasan**:  
   Penerbitan Faktur Tempo Reseller $\rightarrow$ Pemantauan Dashboard Piutang $\rightarrow$ Peringatan Jatuh Tempo $\rightarrow$ Penerimaan Pembayaran $\rightarrow$ Alokasi ke Sales Invoice $\rightarrow$ Pemulihan Plafon Kredit.

### 4.4 Kepatuhan Standar Aksesibilitas (WCAG 2.1 Level AA)
Sabina ERP memastikan inklusivitas dan kemudahan operasional harian:
- **Rasio Kontras Warna (Contrast Ratio)**:
  - Teks normal memiliki rasio kontras minimal **4.5:1** terhadap latar belakang (Maroon `#8B1E24` pada latar putih `#FFFFFF` mencapai rasio **8.2:1**; Neutral Dark `#1F2937` mencapai **13.5:1**).
  - Teks berukuran besar dan elemen grafis antarmuka memenuhi rasio minimal **3.0:1**.
- **Navigasi Keyboard Penuh**:
  - Seluruh field form, tombol aksi, filter tabel, dan dialog pop-up dapat diakses menggunakan tombol `Tab`, `Shift+Tab`, `Enter`, dan `Escape` tanpa jebakan fokus (*keyboard trap*).
  - Indikator fokus visual (*focus outline*) tampil tegas dengan warna biru kontras tinggi 2px.
- **Screen Reader & Semantik ARIA**:
  - Pemanfaatan tag HTML5 semantik (`<nav>`, `<main>`, `<header>`, `<section>`, `<table>`).
  - Pemberian atribut `aria-label`, `aria-required="true"`, dan `aria-invalid` pada field mandatory dan pesan error validasi input.
- **Ukuran Area Sentuh (Touch Target Size)**:
  - Seluruh tombol dan ikon interaktif memiliki luas sentuh minimal **44x44 CSS pixels** guna memudahkan pengoperasian via tablet atau smartphone pemilik saat belanja bahan baku di daerah.

### 4.5 Komponen Antarmuka yang Digunakan
1. **Sabina Desk Workspace**: Halaman dashboard utama dengan pengelompokan shortcut cepat, kartu metrik ringkasan (*Number Cards*), dan grafik tren bisnis.
2. **Interactive Data Tables (Frappe List View)**: Dilengkapi filter kustom (*Customer Group, Status Sampel, Level Stok Kritis*), penandaan warna status (*Pills Indicator*), dan aksi massal (*Batch Actions*).
3. **Responsive Forms**: Form pendaftaran pesanan dengan tab terpisah (Rincian Produk, Alur Sampel B2B, Logistik & Resi, Rekap Pembayaran).
4. **Kanban Board**: Papan visual alur pengerjaan pesanan custom (*Draft -> Pembuatan Sampel -> Dikirim ke Klien -> ACC/Revisi -> Produksi Massal -> Siap Kirim*).

---

### 4.6 Desain Antarmuka & Dashboard Modul CRM
- **Metrik Dashboard Utama (Number Cards)**:
  - Total Pelanggan Aktif (Terurai: Ritel, Reseller, Dropshipper, Instansi B2B).
  - Jumlah Lead Penjualan Baru Bulan Ini (Filter per kanal: WA, IG, FB, Offline).
  - Rasio Konversi Prospek ke Pesanan Riil (%).
  - Piutang Reseller Belum Tertagih (Rp).
- **Laporan CRM Terpasang**:
  - *Laporan Histori Transaksi Pelanggan*: Total omzet dan frekuensi belanja per pelanggan.
  - *Laporan Aging Piutang Reseller*: Daftar reseller mendekati atau melampaui tanggal jatuh tempo pembayaran.
- **Inovasi CRM (Menjawab Inovasi: ?? pada Bab IV Dokumen)**:
  > **INOVASI CRM: "Ulos Heritage Customer Profiler & B2B Seminar Radar"**  
  > Fitur cerdas pada form Customer yang secara otomatis mengelompokkan preferensi budaya pelanggan berdasarkan motif kain Ulos yang pernah dipesan (misal: peminat Ulos Sadum untuk suvenir pernikahan vs Ulos Ragihidup untuk acara adat sakral Batak), serta radar otomatis pengingat tahunan siklus pesanan suvenir instansi (misal: mengingatkan admin pada bulan September untuk menghubungi kembali klien B2B bank/dinas yang rutin memesan tas seminar di akhir tahun).

### 4.7 Desain Antarmuka & Dashboard Modul SCM
- **Metrik Dashboard Utama**:
  - Item Bahan Baku di Bawah Titik Reorder (Kritis Merah).
  - Status Pesanan Pembelian Aktif (*Draft, Menunggu Pengiriman Pengrajin, Tiba*).
  - Fast-Moving Raw Materials (Kain Ulos & Kulit paling sering terpakai).
  - Antrean Pengiriman Siap Kirim via Lion Parcel & Kargo.
- **Laporan SCM Terpasang**:
  - *Laporan Saldo Stok Bahan Baku Real-Time*: Sisa stok fisik dan valuasi persediaan di workshop.
  - *Laporan Performa Ketepatan Waktu Pemasok*: Evaluasi lead time pengrajin Ulos daerah vs target 3–5 hari.
- **Inovasi SCM (Menjawab Inovasi: ?? pada Bab IV Dokumen)**:
  > **INOVASI SCM: "Dynamic Regional Ulos Buffer Alert & Lead-Time Estimator"**  
  > Sistem peringatan dini cerdas pada dashboard persediaan yang menghitung estimasi kebutuhan kain tenun Ulos spesifik secara dinamis berdasarkan antrean pesanan di depan. Sistem memperhitungkan jeda pengiriman 3–5 hari dari Tapanuli/Tarutung dan langsung menghasilkan draft otomatis Purchase Order saat stok menyentuh batas aman, lengkap dengan kontak pengrajin daerah dan histori harga beli terakhir.

### 4.8 Desain Antarmuka & Dashboard Modul HRM
- **Metrik Dashboard Utama**:
  - Status Presensi Karyawan Tetap (Hadir, Izin, Lembur).
  - Jumlah Penjahit Borongan Aktif Minggu Ini.
  - Akumulasi Unit Jahit Selesai (Output Produksi Harian/Mingguan).
  - Estimasi Total Akrual Upah Borongan yang Siap Dicairkan (Rp).
- **Laporan HRM Terpasang**:
  - *Laporan Produktivitas Penjahit*: Total unit tas yang diselesaikan per penjahit beserta rasio cacat/revisi pengerjaan.
  - *Laporan Rekapitulasi Pembayaran Upah Borongan*: Dokumen bukti pembayaran kas tunai upah per proyek.
- **Inovasi HRM (Menjawab Inovasi: ?? pada Bab IV Dokumen)**:
  > **INOVASI HRM: "Tailor Piecework Allocation & Instant Cash Voucher Generator"**  
  > Modul ringkas khusus lantai workshop yang memungkinkan admin memilih nama penjahit borongan, menetapkan alokasi pengerjaan model tas tertentu, dan setelah QC tas selesai disetujui, sistem langsung mengompilasi dan mencetak *Slip Kas Bukti Pembayaran Upah Borongan* berformat ringkas (thermal receipt/A5) dengan nomor voucher unik untuk pencairan kas tunai seketika oleh kasir/pemilik.

### 4.9 Desain Antarmuka & Dashboard Modul Marketing & Sales
- **Metrik Dashboard Utama**:
  - Total Omzet Penjualan Riil Bulan Berjalan (Rp).
  - Komposisi Penjualan Multi-Kanal (Grafik Donat: WhatsApp vs Instagram vs Offline Store vs Marketplace).
  - Peringkat 5 Model Tas Katalog Terlaris (dari 12 model standar).
  - Funnel Pesanan Custom B2B (Sampel Diproses -> Sampel ACC -> Produksi Massal).
- **Laporan Sales Terpasang**:
  - *Laporan Penjualan Bulanan & Analisis Margin Laba*.
  - *Laporan Efektivitas Promo & Diskon Reseller*.
  - *Laporan Logistik Ekspedisi*: Rekap nomor resi Lion Parcel dan biaya kirim riil vs tagihan ke pelanggan.
- **Inovasi Marketing & Sales (Menjawab Inovasi: ?? pada Bab IV Dokumen)**:
  > **INOVASI SALES: "Interactive Make-to-Order Sample Approval Pipeline (ACC Portal)"**  
  > Papan visual interaktif pelacakan status sampel custom B2B yang mendokumentasikan foto prototipe tas tampak depan, samping, dan dalam secara komparatif. Dilengkapi fitur pencatatan tanggal kirim sampel, nomor resi ekspedisi sampel ke dinas/perusahaan pemesan, log catatan revisi dari klien, tombol verifikasi ACC bertanda tangan digital admin/owner, yang menjadi kunci pembuka otomatis untuk pelepasan Surat Perintah Kerja (Work Order) produksi massal.

## 5. TASK 4 — JAMINAN KEAMANAN & KENDALI INTERNAL (BAB V)

Merujuk pada dokumen akademik *Final Project Bab_IV_V_ERP.docx*, bab ini merumuskan perancangan pengendalian internal, manajemen hak akses, dan tata kelola keamanan informasi enterprise.

### 5.1 Penerapan Segregation of Duties (SoD) Berdasarkan User Role
Penerapan SoD bertujuan meminimalkan risiko kecurangan (*fraud*), penyalahgunaan wewenang, dan kesalahan manusiawi dengan memastikan aktivitas transaksional krusial tidak dikendalikan oleh satu orang dari awal hingga akhir.

#### A. Definisi Peran Pengguna (User Roles)
1. **Sabina Owner (Pemilik Usaha / System Manager)**:
   - Akses kontrol absolut pada seluruh modul.
   - Otoritas tunggal untuk melihat Laporan Laba Rugi, Neraca Keuangan, dan Analisis HPP detail.
   - Otoritas persetujuan pembatalan dokumen (*Cancel*), penyesuaian harga jual di bawah batas minimal, write-off limbah/stok rusak, dan persetujuan PO di atas Rp5.000.000.
2. **Sabina Admin (Sales, SCM & Kas Operasional)**:
   - Pencatatan transaksi harian: input Sales Order, registrasi Customer, pembuatan Surat Jalan (*Delivery Note*), penginputan Purchase Receipt dari pengrajin, dan pencatatan kas keluar rutin harian.
   - Dilarang mengubah master BOM tanpa persetujuan Owner.
   - Dilarang mengakses laporan laba usaha komprehensif.
3. **Sabina Lead Tailor / Kepala Produksi**:
   - Memantau Work Order dan Job Card di area penjahitan.
   - Menginput kuantitas tas yang selesai dijahit dan mencatat sisa limbah kain/kulit.
   - Tidak memiliki akses ke data finansial harga beli bahan, harga jual produk, maupun kas.
4. **Auditor Eksternal / Dosen Penguji (Read-Only)**:
   - Hak akses melihat laporan dan riwayat audit trail tanpa wewenang mengubah data (*Read Only*).

#### B. Matriks Pemisahan Tugas (Segregation of Duties Matrix)

| Aktivitas Bisnis Berisiko | Pelaksana Awal (Maker) | Pemeriksa / Penyetuju (Checker / Approver) | Alasan Pengendalian Internal |
| :--- | :--- | :--- | :--- |
| **Penerimaan Pesanan Custom B2B** | Sabina Admin | Sabina Owner (Persetujuan Harga & Syarat Pembayaran) | Menghindari komitmen harga jual custom yang berada di bawah estimasi HPP riil. |
| **Persetujuan Sampel Tas (ACC)** | Sabina Admin (Upload bukti revisi/ACC klien) | Sabina Owner (Verifikasi & Rilis Produksi) | Mencegah pemotongan massal bahan Ulos mahal sebelum kepastian legal dari klien. |
| **Pengadaan Bahan Baku > Rp5 Juta** | Sabina Admin (Draft Purchase Order) | Sabina Owner (Persetujuan & Pengeluaran Kas) | Mengontrol likuiditas kas usaha agar tidak terjadi defisit akibat over-purchasing bahan Ulos. |
| **Pembayaran Upah Penjahit Borongan**| Sabina Lead Tailor (Validasi fisik tas selesai) | Sabina Admin / Owner (Cairkan Kas Tunai) | Menghindari klaim upah fiktif untuk unit yang belum selesai atau tidak lolos QC. |
| **Pemberian Plafon Kredit Reseller** | Sabina Admin (Pengajuan permohonan reseller) | Sabina Owner (Approval Limit Piutang) | Mencegah penumpukan piutang tak tertagih (*bad debts*) pada mitra reseller. |
| **Penghapusan / Retur Barang Cacat** | Sabina Admin (Input Pengajuan Retur) | Sabina Owner (Validasi Penerimaan & Kredit Nota)| Mencegah penggelapan stok barang jadi berkedok retur palsu. |

---

### 5.2 Mekanisme Mitigasi Kesalahan Input dan Validasi Data
Sistem mengimplementasikan validasi berlapis (*multi-layer validation*) pada sisi klien (JavaScript) dan sisi server (Python controller):
1. **Validasi Kuantitas & Nilai Finansial**:
   - Kuantitas pesanan, stok bahan, dan upah borongan tidak boleh bernilai nol atau negatif ($Qty > 0$).
   - Validasi batas wajar harga kain Ulos per lembar ($Rp 25.000 \le Harga \le Rp 3.500.000$). Jika di luar rentang, sistem memunculkan peringatan konfirmasi ganda (*Double Confirmation Prompt*).
2. **Validasi Integritasi Relasional Antar-Dokumen**:
   - `Delivery Note` dilarang disubmit apabila field `custom_nomor_resi` (No. AWB Lion Parcel/Kargo) masih kosong pada pesanan daring.
   - `Work Order` untuk pesanan custom berstatus 'Custom B2B' dilarang disubmit jika `custom_status_sampel` belum berstatus `Disetujui (ACC)`.
   - `Payment Entry` DP pesanan custom wajib diverifikasi minimal 30% dari total nilai Sales Order sebelum status produksi diizinkan berubah menjadi 'Siap Produksi'.
3. **Pencegahan Data Ganda (Anti-Duplication)**:
   - Pengecekan otomatis nomor telepon/WhatsApp dan alamat email pelanggan saat pendaftaran `Customer` baru untuk mencegah fragmentasi histori belanja.
   - Validasi keunikan Nomor Resi Pengiriman (*Unique Tracking Number Enforcement*) guna mencegah satu resi diklaim pada dua pengiriman berbeda.

---

### 5.3 Aturan Override dan Prosedur Persetujuan (Approval Workflow)
Aktivitas strategis yang menyimpang dari aturan standar operasional memerlukan mekanisme eskalasi dan approval workflow formal:
1. **Workflow Persetujuan Sampel Custom (`Sabina Sample Approval Workflow`)**:
   - State: `Draft` $\rightarrow$ `Sampel Dibuat` $\rightarrow$ `Sampel Dikirim ke Klien` $\rightarrow$ `Revisi Pelanggan` $\rightarrow$ `ACC Disetujui (Approved)` $\rightarrow$ `Ditolak (Rejected)`.
   - Transisi ke status `ACC Disetujui` hanya dapat dieksekusi oleh user dengan Role `Sabina Owner`.
2. **Workflow Override Diskon & Kredit**:
   - Diskon penjualan standar admin maksimal 5%. Pemberian diskon promo khusus reseller di atas 5% (hingga maksimal 15%) mewajibkan eskalasi *Authorization Pin / Approval Submission* ke Sabina Owner.
   - Reseller yang memiliki faktur jatuh tempo tertunggak otomatis terkunci (*Sales Hold*); pembukaan kunci hanya bisa dilakukan melalui override oleh Owner.

---

### 5.4 Perancangan Pengamanan API dan Error Handling
Sabina ERP memastikan proteksi antarmuka pemrograman aplikasi (API) dan ketahanan terhadap ancaman siber:
1. **Autentikasi Berbasis Token (Token-Based Authentication)**:
   - Seluruh integrasi API eksternal (misal: penarikan data pesanan marketplace atau integrasi payment gateway masa depan) wajib menggunakan pasangan kredensial `api_key` dan `api_secret` terenkripsi dengan header `Authorization: token api_key:api_secret`.
   - Sesi pengguna web menggunakan cookie sesi aman bertanda `HttpOnly`, `SameSite=Lax`, dan `Secure` (pada protokol HTTPS).
2. **Rate Limiting & Perlindungan Brute-Force**:
   - Pembatasan frekuensi request API maksimal 60 request per menit per alamat IP untuk mencegah serangan *Denial of Service (DoS)*.
   - Mekanisme penguncian akun sementara (*account lockout*) selama 15 menit setelah 5 kali kegagalan login berturut-turut pada akun yang sama.
3. **Error Handling & Sanitasi Pesan Sistem**:
   - Sistem menangkap seluruh exception backend dan menyajikan pesan kesalahan yang ramah pengguna dalam Bahasa Indonesia (*user-friendly message*), seperti: *"Terjadi kesalahan validasi: Saldo stok kain Ulos tidak mencukupi untuk pesanan ini"*.
   - **Dilarang keras mengekspos stack trace mentah, skema tabel basis data, maupun kredensial MariaDB** kepada pengguna antarmuka guna mencegah teknik eksploitasi *Information Disclosure*.
4. **Audit Trail Lengkap (Dokumentasi Jejak Audit)**:
   - Mengaktifkan fitur Frappe `Track Changes` (*Document Versioning*) pada seluruh DocType krusial (`Sales Order`, `Item Price`, `Purchase Order`, `BOM`, `Payment Entry`).
   - Setiap perubahan nilai field dicatat otomatis: *Siapa yang mengubah (User ID)*, *Kapan dilakukan (Timestamp)*, *Nilai Sebelum (Old Value)*, dan *Nilai Sesudah (New Value)*.

---

### 5.5 Kendali Internal Modul CRM
- **Proteksi Kerahasiaan Basis Data Klien**: Nomor kontak dan riwayat belanja klien instansi B2B dilindungi; staf penjahit tidak memiliki akses ke database pelanggan.
- **Pencegahan Duplikasi Kontak**: Normalisasi format nomor ponsel (+62 / 08) secara otomatis pada controller sebelum disimpan.
- **Audit Riwayat Interaksi**: Seluruh komunikasi kesepakatan harga dan perubahan permintaan dicatat pada *Timeline Activity* dokumen.

### 5.6 Kendali Internal Modul SCM
- **Pencocokan Tiga Arah (3-Way Matching)**: Pembayaran faktur pembelian bahan baku hanya dapat diproses apabila terdapat kecocokan data antara: `Purchase Order` (pesanan awal), `Purchase Receipt` (barang fisik yang benar-benar diterima di workshop), dan `Purchase Invoice` (tagihan dari toko/pengrajin).
- **Physical Count & Stock Reconciliation**: Rekonsiliasi berkala antara catatan sistem dan stok fisik kain Ulos di rak workshop untuk mendeteksi penyusutan atau kehilangan bahan.
- **Pencegahan Penerimaan Berlebih (Over-Receipt Guard)**: Sistem menolak penerimaan barang yang kuantitasnya melebihi 105% dari toleransi kuantitas PO.

### 5.7 Kendali Internal Modul HRM
- **Verifikasi Fisik Hasil Kerja Borongan**: Upah borongan hanya dapat diajukan setelah kuantitas fisik tas yang selesai dijahit diverifikasi lolos uji kualitas (QC) oleh Lead Tailor.
- **Payroll Lock**: Rekapitulasi upah mingguan yang telah dicairkan otomatis berstatus terkunci (*Read-Only/Submitted*) dan tidak dapat dimodifikasi ulang secara retrospektif.
- **Pemisahan Daftar Upah Tetap vs Borongan**: Rekening biaya operasional gaji karyawan tetap (`5110 - Beban Gaji Karyawan`) dipisahkan secara tegas dari upah borongan penjahit (`5120 - Beban Upah Borongan`).

### 5.8 Kendali Internal Modul Marketing & Sales
- **Penguncian Harga Jual Minimum (Price Floor Enforcement)**: Sistem secara otomatis menolak transaksi penjualan yang harga satuannya di bawah harga dasar yang ditetapkan Owner pada Price List.
- **Wajib Verifikasi Uang Muka (DP Enforcement)**: Pemotongan bahan baku untuk pesanan custom terkunci hingga status DP dinyatakan `Lunas/Diterima` oleh bagian kas.
- **Otorisasi Retur Terpusat**: Pengembalian barang retur wajib melalui persetujuan Owner sebelum sistem menerbitkan penyesuaian stok masuk dan nota kredit.

## 6. TASK 5 — ARSITEKTUR TEKNIS SISTEM (FRAPPE CUSTOM APP)

Untuk menjaga kepatuhan mutlak terhadap prinsip **Zero Core Modification**, seluruh kustomisasi dikembangkan dalam aplikasi Frappe mandiri bernama **`sabina_erp`**.

### 6.1 Struktur Direktori Custom App `sabina_erp`

```text
frappe-bench/
└── apps/
    ├── frappe/                      # Core Framework (Untouched)
    ├── erpnext/                     # Core Business Logic (Untouched)
    └── sabina_erp/                  # ISOLATED CUSTOM APPLICATION
        ├── sabina_erp/
        │   ├── __init__.py
        │   ├── hooks.py             # Event triggers, DocType extensions, UI assets
        │   ├── modules.txt          # Sabina ERP custom module registry
        │   ├── patches/             # Database migration & schema patches
        │   ├── sabina_core/         # Custom DocType domain
        │   │   ├── doctype/
        │   │   │   ├── sabina_sample_approval/
        │   │   │   ├── sabina_piecework_payout/
        │   │   │   ├── sabina_production_waste_entry/
        │   │   │   └── sabina_expedition_tracker/
        │   ├── public/              # Custom CSS, JS, Branding Assets
        │   │   ├── css/
        │   │   │   └── sabina_theme.css   # Maroon & Heritage styling
        │   │   └── js/
        │   │       ├── sales_order_custom.js
        │   │       ├── delivery_note_custom.js
        │   │       └── stock_entry_custom.js
        │   ├── templates/           # Custom print formats (Slip Upah, Faktur Sabina)
        │   └── api/
        │       └── v1/              # Secured REST API controllers
        └── pyproject.toml
```

---

### 6.2 Spesifikasi Custom DocTypes Baru

#### 1. Custom DocType: `Sabina Sample Approval`
- **Tujuan**: Mengelola alur pengesahan 1 unit prototipe tas pesanan custom B2B sebelum produksi massal.
- **Tipe Dokumen**: Submittable Document (Is Submittable = 1).
- **Field Kunci**:
  - `naming_series`: `SMP-.YYYY.-.#####` (Contoh: `SMP-2026-00001`).
  - `sales_order_ref`: Link ke `Sales Order` (Mandatory).
  - `customer`: Link ke `Customer` (Read Only, auto-fetch dari SO).
  - `model_tas_custom`: Data (Nama/deskripsi model tas pesanan).
  - `varian_ulos`: Link ke `Item` (Varian Ulos yang disepakati).
  - `foto_prototipe_depan`: Attach Image (Foto fisik tampak depan).
  - `foto_prototipe_dalam`: Attach Image (Foto furing & kompartemen).
  - `ekspedisi_sampel`: Select (`Lion Parcel`, `Kargo`, `Diambil Langsung`).
  - `nomor_resi_sampel`: Data (No. Resi pengiriman sampel ke pemesan).
  - `tanggal_kirim_sampel`: Date.
  - `catatan_revisi_klien`: Small Text (Masukan revisi dari pemesan).
  - `status_persetujuan`: Select (`Draft`, `Sampel Dibuat`, `Dikirim ke Klien`, `Revisi`, `Disetujui/ACC`, `Ditolak`). Default: `Draft`.
  - `disetujui_oleh`: Link ke `User` (Hanya role Sabina Owner).
  - `tanggal_disetujui`: Datetime.

#### 2. Custom DocType: `Sabina Piecework Payout`
- **Tujuan**: Merekap unit kerja penjahit borongan dan menerbitkan voucher kas tunai untuk pembayaran upah.
- **Tipe Dokumen**: Submittable Document (Is Submittable = 1).
- **Field Kunci**:
  - `naming_series`: `PWV-.YYYY.-.#####` (Piecework Voucher).
  - `penjahit`: Link ke `Employee` (Filter: `employment_type = 'Piecework' / 'Borongan'`).
  - `tanggal_pembayaran`: Date (Default: Today).
  - `periode_mulai`: Date & `periode_selesai`: Date.
  - `rincian_pengerjaan`: Table (Child Table: `Sabina Piecework Payout Item`).
    - *Child fields*: `work_order_ref`, `item_tas`, `qty_selesai`, `tarif_upah_per_unit`, `total_upah`.
  - `total_nominal_upah`: Currency (Read Only, evaluasi sum child table).
  - `metode_pembayaran`: Select (`Kas Tunai Sabina`, `Transfer Bank`). Default: `Kas Tunai Sabina`.
  - `status_pembayaran`: Select (`Draft`, `Menunggu Pembayaran`, `Dibayar`, `Dibatalkan`).
  - `journal_entry_ref`: Link ke `Journal Entry` (Auto-generated saat submit untuk menjurnal kas keluar).

#### 3. Custom DocType: `Sabina Production Waste Entry`
- **Tujuan**: Mencatat sisa potongan kain Ulos berharga dan perca kulit dari hasil pemotongan (*cutting*).
- **Tipe Dokumen**: Standard DocType (Linked to Work Order).
- **Field Kunci**:
  - `work_order_ref`: Link ke `Work Order` (Mandatory).
  - `jenis_limbah`: Select (`Potongan Kain Ulos`, `Perca Kulit Asli`, `Perca Kulit Sintetis`, `Perca Kanvas/Drill`).
  - `varian_ulos_terkait`: Link ke `Item` (Optional, jika limbah Ulos).
  - `kuantitas_limbah`: Float (Kuantitas sisa).
  - `satuan`: Select (`Lembar Kecil`, `Kilogram`, `Meter Persegi`).
  - `kondisi_limbah`: Select (`Layak Pakai untuk Aksesori/Dompet`, `Afval/Hancur`).
  - `tindakan_lanjut`: Select (`Disimpan di Gudang Sisa`, `Dibuang`).

#### 4. Custom DocType: `Sabina Expedition Tracker`
- **Tujuan**: Pelacakan logistik terpusat untuk kurir Lion Parcel dan layanan kargo.
- **Tipe Dokumen**: Standard Child Table (Embedded on Delivery Note).
- **Field Kunci**:
  - `ekspedisi`: Select (`Lion Parcel - REGPACK`, `Lion Parcel - ONEPACK`, `Kargo Darat`, `Kargo Udara`, `Kurir Instan Workshop`).
  - `nomor_resi_awb`: Data (Mandatory, no spasi, uppercase).
  - `ongkir_standar_sistem`: Currency (Tagihan ongkir ke pelanggan).
  - `ongkir_riil_ekspedisi`: Currency (Biaya riil yang dibayarkan ke gerai Lion Parcel).
  - `selisih_ongkir`: Currency (Formula: `ongkir_standar_sistem - ongkir_riil_ekspedisi`).
  - `status_pengiriman`: Select (`Dalam Perjalanan`, `Terkirim`, `Retur/Bermasalah`).

---

### 6.3 Spesifikasi Custom Fields pada DocType Standar ERPNext

| DocType Target | Nama Field Kustom | Tipe Data | Properti & Opsi | Keterangan Fungsional |
| :--- | :--- | :--- | :--- | :--- |
| **`Item`** | `custom_is_catalog_product` | Check | Default: 0 | Menandai 12 model produk tas katalog resmi. |
| **`Item`** | `custom_jenis_ulos` | Select | Sadum, Ragihidup, Mangiring, Mandailing, Hande-hande, Tarutung, Non-Ulos | Klasifikasi varian kultural kain Batak. |
| **`Item`** | `custom_panjang_lebar` | Data | - | Dimensi fisik kain per lembar atau tas jadi. |
| **`Item`** | `custom_buffer_lead_time_days`| Int | Default: 5 | Hari pengadaan dari daerah untuk kalkulasi stockout. |
| **`Customer`** | `custom_tipe_kemitraan` | Select | Ritel, Reseller, Dropshipper, Instansi B2B | Segmentasi bisnis dan alokasi Price List otomatis. |
| **`Customer`** | `custom_plafon_kredit` | Currency | Default: 0 | Batas maksimal piutang reseller belum lunas. |
| **`Sales Order`**| `custom_channel_penjualan` | Select | WhatsApp, Instagram, Facebook, Offline Workshop, Marketplace | Identifikasi kanal masuk pesanan multi-kanal. |
| **`Sales Order`**| `custom_is_custom_order` | Check | Default: 0 | Pembeda pesanan katalog vs pesanan custom instansi. |
| **`Sales Order`**| `custom_sample_approval` | Link | Options: `Sabina Sample Approval` | Tautan dokumen validasi sampel tas. |
| **`Sales Order`**| `custom_status_sampel` | Read Only | Auto-fetch dari Sample Approval | Memblokir rilis produksi sebelum berstatus ACC. |
| **`Sales Order`**| `custom_nominal_dp` | Currency | Default: 0 | Nilai uang muka yang telah disetor pelanggan. |
| **`Delivery Note`**| `custom_nomor_resi` | Data | Mandatory jika status Dispatched | Nomor resi ekspedisi Lion Parcel / Kargo. |
| **`Delivery Note`**| `custom_ekspedisi` | Select | Lion Parcel, Kargo Khusus, Kurir Lokal | Pilihan armada logistik. |
| **`Work Order`** | `custom_penjahit_utama` | Link | Options: `Employee` | Alokasi penjahit borongan yang bertanggung jawab. |
| **`Work Order`** | `custom_sample_approval_ref` | Link | Options: `Sabina Sample Approval` | Referensi persetujuan sampel. |
| **`Stock Entry`**| `custom_total_limbah_kg` | Float | Read Only | Rekap berat limbah sisa produksi. |

## 7. TASK 6 — ROADMAP IMPLEMENTASI 10 ITERASI

Pengembangan SABINA ERP dibagi ke dalam 10 iterasi terstruktur dengan fokus deliverables yang terukur dan memitigasi risiko:

```mermaid
flowchart TD
    I1["Iterasi 1: Infrastruktur & Bench Setup"] --> I2["Iterasi 2: Master Data & Otorisasi RBAC"]
    I2 --> I3["Iterasi 3: CRM & Marketing/Sales"]
    I3 --> I4["Iterasi 4: SCM & Inventory Buffer"]
    I4 --> I5["Iterasi 5: HRM & Alokasi Penjahit"]
    I5 --> I6["Iterasi 6: Manufaktur, Sampel ACC & HPP"]
    I6 --> I7["Iterasi 7: Akuntansi, Kas Terpisah & Laporan"]
    I7 --> I8["Iterasi 8: UI/UX Desk & Aksesibilitas WCAG"]
    I8 --> I9["Iterasi 9: Security Hardening & SoD"]
    I9 --> I10["Iterasi 10: Pengujian UAT & Dokumentasi"]
```

---

### Iterasi 1: Infrastruktur, Lingkungan Bench & App Scaffolding
- **Sasaran**: Menyiapkan fondasi eksekusi Frappe yang stabil tanpa mengotori sistem host Windows.
- **Rincian Tugas**:
  1. Konfigurasi runtime Linux container via Docker (`frappe_docker`) atau WSL2 Ubuntu 22.04 LTS.
  2. Setup Frappe Bench dengan Python 3.12, MariaDB 10.6+, dan Redis service.
  3. Menginisialisasi custom application baru: `bench new-app sabina_erp`.
  4. Menautkan aplikasi `sabina_erp` ke site pengujian lokal Sabina.
- **Deliverables**: Site lokal berjalan (`http://localhost:8000`), app `sabina_erp` terpasang aktif di database.
- **Kriteria Penerimaan**: `bench list-apps` menampilkan `frappe`, `erpnext`, dan `sabina_erp`.

### Iterasi 2: Master Data & Manajemen Hak Akses Pengguna
- **Sasaran**: Memasukkan seluruh master data operasional Sabina Collection dan membatasi wewenang awal.
- **Rincian Tugas**:
  1. Setup Master `Company`: "Sabina Collection" dengan mata uang default IDR (Rp).
  2. Pembuatan User Roles: `Sabina Owner`, `Sabina Admin`, `Sabina Lead Tailor`.
  3. Input Master Data Bahan Baku: Kain Ulos (*Sadum, Ragihidup, Mangiring, dll.*), kulit sapi asli, kulit sintetis, kanvas, drill, furing, karung laminating, aksesoris.
  4. Input Master Data Pemasok: Pengrajin daerah Tapanuli/Tarutung, Toko Sumber Makmur, Toko King Jaya.
  5. Input Master Data 12 Produk Tas Katalog Standar.
- **Deliverables**: Master item, supplier, dan akun pengguna terkonfigurasi lengkap.
- **Kriteria Penerimaan**: Seluruh 12 produk tas katalog dapat dicari pada sistem dengan atribut Ulos yang valid.

### Iterasi 3: Modul CRM & Penjualan Multi-Kanal
- **Sasaran**: Mengotomatisasi siklus penerimaan pesanan ritel, reseller, dan dropshipper.
- **Rincian Tugas**:
  1. Konfigurasi 4 Price List: *Standar Ritel*, *Reseller*, *Dropshipper*, *B2B Instansi*.
  2. Penambahan Custom Fields pada `Sales Order` (`custom_channel_penjualan`, `custom_nominal_dp`).
  3. Implementasi script otomatisasi penetapan Price List berdasarkan `custom_tipe_kemitraan` pada Customer.
  4. Penyusunan Dashboard CRM (Lead pipeline, konversi kanal penjualan).
- **Deliverables**: Alur input pesanan multi-kanal aktif dengan harga otomatis sesuai segmen pelanggan.
- **Kriteria Penerimaan**: Pemilihan customer tipe 'Reseller' secara otomatis menerapkan harga reseller dan memvalidasi sisa limit kredit.

### Iterasi 4: Modul SCM, Inventori & Logistik Ekspedisi
- **Sasaran**: Mencegah kehabisan stok bahan baku dengan sistem reorder level dan pelacakan ekspedisi.
- **Rincian Tugas**:
  1. Konfigurasi *Item Reorder* otomatis pada bahan baku kritis dengan buffer lead time 3–5 hari.
  2. Kustomisasi dokumen `Delivery Note` dengan penambahan field ekspedisi Lion Parcel / Kargo dan Nomor Resi.
  3. Client script validasi wajib mengisi Nomor Resi saat status pengiriman diset ke *Dispatched*.
  4. Pembuatan laporan real-time saldo bahan baku di workshop.
- **Deliverables**: Dashboard SCM dengan indikator stok kritis dan sistem pencatatan resi pengiriman.
- **Kriteria Penerimaan**: Sistem otomatis memunculkan notifikasi peringatan saat stok Ulos mendekati reorder level.

### Iterasi 5: Modul HRM & Penjadwalan Penjahit Borongan
- **Sasaran**: Menata pembagian kerja penjahit dan transparansi kalkulasi upah borongan.
- **Rincian Tugas**:
  1. Registrasi data 3 karyawan tetap dan daftar mitra penjahit lepas borongan.
  2. Pembuatan Custom DocType `Sabina Piecework Payout` dan child table rincian unit selesai.
  3. Pembuatan format cetak (Print Format) *Slip Kas Bukti Pembayaran Upah Borongan*.
  4. Script rekapitulasi unit selesai dari `Job Card` ke voucher kas tunai.
- **Deliverables**: Alur kerja penugasan penjahit dan pencetakan voucher upah borongan tunai.
- **Kriteria Penerimaan**: Admin dapat menerbitkan slip upah borongan berdasarkan kuantitas fisik tas yang telah lolos QC.

### Iterasi 6: Modul Manufaktur, Gerbang Sampel B2B & Otomasi HPP
- **Sasaran**: Standardisasi BOM, penegakan gerbang validasi sampel custom, dan kalkulasi HPP otomatis.
- **Rincian Tugas**:
  1. Pembuatan BOM standar untuk 12 model tas katalog.
  2. Pengembangan Custom DocType `Sabina Sample Approval` lengkap dengan form lampiran foto prototipe.
  3. Server hook controller pada `Work Order`: Memblokir rilis produksi massal jika pesanan berstatus custom B2B dan sampel belum berstatus `Disetujui/ACC`.
  4. Implementasi pencatatan limbah potongan Ulos/kulit (`custom_sisa_limbah`) pada `Stock Entry` (Manufacture).
  5. Pengujian formula kalkulasi otomatis HPP (Bahan + Upah Borongan + Overhead).
- **Deliverables**: Alur produksi Make-to-Order dengan gerbang sampel ACC dan pencatatan limbah aktif.
- **Kriteria Penerimaan**: Work Order pesanan custom gagal disubmit apabila status persetujuan sampel masih 'Draft' atau 'Revisi'.

### Iterasi 7: Akuntansi, Pemisahan Kas & Laporan Finansial
- **Sasaran**: Memisahkan 100% kas usaha dari kas pribadi dan menyajikan Laporan Keuangan instan.
- **Rincian Tugas**:
  1. Penataan Bagan Akun (*Chart of Accounts*) Sabina Collection: Kas Usaha Tunai, Bank Operasional, Uang Muka Penjualan, Piutang Reseller, Beban Upah Borongan, Beban Bahan Baku.
  2. Konfigurasi perlakuan Down Payment (DP) sebagai kewajiban (*Customer Advance Liability*) hingga faktur terbit.
  3. Otomasi penjurnalan kas keluar tunai saat voucher upah borongan disubmit.
  4. Penyiapan visualisasi Laporan Laba Rugi dan Laporan Arus Kas pada Dashboard Owner.
- **Deliverables**: Laporan Laba Rugi dan Arus Kas real-time yang bersih dari transaksi pribadi pemilik.
- **Kriteria Penerimaan**: Pembayaran kas tunai ke pengrajin atau penjahit otomatis memotong saldo akun Kas Usaha Sabina secara balance (debit/kredit).

### Iterasi 8: Penyempurnaan UI/UX & Aksesibilitas WCAG 2.1 AA
- **Sasaran**: Menghadirkan antarmuka bertema etnik Batak modern yang responsif dan aksesibel.
- **Rincian Tugas**:
  1. Penerapan stylesheet kustom `sabina_theme.css` (Aksen Maroon Ulos `#8B1E24` dan Emas `#C68A14`).
  2. Kustomisasi Workspace Frappe Desk dengan Number Cards dan Shortcut ramah pengguna pemula.
  3. Audit aksesibilitas WCAG 2.1 AA: Verifikasi rasio kontras warna (> 4.5:1), navigasi keyboard penuh, dan touch target > 44px.
  4. Pengujian tata letak responsif pada resolusi laptop admin dan smartphone pemilik.
- **Deliverables**: Antarmuka Sabina Desk elegan, mudah digunakan oleh staf non-teknis, dan lolos uji kontras WCAG AA.
- **Kriteria Penerimaan**: Seluruh form input dapat dioperasikan tanpa mouse (keyboard navigation) dan teks terbaca jelas di bawah terik matahari workshop.

### Iterasi 9: Security Hardening & Pengendalian Internal (SoD)
- **Sasaran**: Mengunci celah keamanan, menerapkan Segregation of Duties, dan mengamankan API.
- **Rincian Tugas**:
  1. Konfigurasi Role Permission Manager: Mengunci akses laporan laba rugi hanya untuk Sabina Owner.
  2. Penerapan Dual-Control (Maker-Checker): Persetujuan PO > Rp5.000.000 dan override diskon > 5% mewajibkan eskalasi ke Owner.
  3. Konfigurasi Rate Limiting API dan sanitasi seluruh pesan error sistem.
  4. Pengujian jejak audit (*Audit Trail / Document Versioning*) pada dokumen krusial.
- **Deliverables**: Sistem terlindungi dengan pembatasan peran ketat dan jejak audit aktif.
- **Kriteria Penerimaan**: Akun Sabina Admin tidak dapat menyetujui PO bernilai di atas Rp5.000.000 atau menghapus transaksi yang telah tersimpan.

### Iterasi 10: Pengujian Terpadu (UAT), Dokumentasi & Go-Live
- **Sasaran**: Memastikan kesiapan operasional mitra melalui simulasi skenario bisnis nyata.
- **Rincian Tugas**:
  1. Eksekusi skenario uji menyeluruh (*End-to-End Test*): Dari penerimaan pesanan custom B2B, pembuatan sampel, ACC, belanja bahan Ulos, pengerjaan penjahit borongan, pencatatan limbah, pengiriman Lion Parcel, hingga pelunasan dan pelaporan laba rugi.
  2. Penyusunan Buku Petunjuk Operasional (SOP) bergambar untuk Sabina Admin dan Sabina Owner.
  3. Sesi pelatihan pengguna (User Training) bagi staf workshop Sabina Collection.
  4. Backup basis data awal (*Day-0 Clean Backup*) dan peluncuran resmi (*Go-Live*).
- **Deliverables**: Sistem teruji 100%, dokumen SOP operasional, dan database siap pakai.
- **Kriteria Penerimaan**: Pengguna (Admin dan Pemilik) mampu menginput pesanan dan membaca laporan keuangan tanpa asistensi pengembang.

## 8. MATRIKS MANAJEMEN RISIKO & KOMPATIBILITAS

### 8.1 Analisis Risiko Teknis & Mitigasi

| Risiko Teknis | Tingkat Risiko | Dampak pada Sistem | Rencana Kontinjensi / Mitigasi |
| :--- | :--- | :--- | :--- |
| **Volatilitas Branch Develop (v17-dev)** | Tinggi | Potensi kegagalan migrasi skema database akibat update upstream hulu yang belum teruji. | **Kunci (Pin) commit saat ini** untuk pengembangan lokal. Pada lingkungan produksi, deploy menggunakan rilis **ERPNext v15 LTS** atau **v16 Stable**. Seluruh kode app `sabina_erp` ditulis netral versi (*cross-version compatible*). |
| **Keterbatasan OS Host Windows** | Tinggi | Ketidakmampuan menjalankan background workers (Redis/RQ) dan Gunicorn secara native di Windows. | Gunakan **Docker Desktop / Docker Engine** atau **WSL2 Linux**. Jangan pernah mencoba memaksa menjalankan Frappe production server di Windows PowerShell langsung. |
| **Integritas Modul Inti (Core Breakage)** | Kritis | Kerusakan sistem permanen jika file di dalam `erpnext/` dimodifikasi langsung. | Terapkan isolasi total: **Zero Core Modification**. Gunakan hooks Frappe (`doctype_js`, `doc_events`, `override_doctype_class`) di dalam aplikasi terpisah `sabina_erp`. |
| **Performa pada Musim Puncak (High Season)** | Sedang | Lonjakan 300–500 unit pesanan/minggu pada akhir tahun dapat memperlambat respon database. | Konfigurasi MariaDB buffer pool minimal 2GB, optimasi query index pada field `sales_order_ref` dan `custom_nomor_resi`, serta aktifkan Redis caching untuk desk rendering. |

---

### 8.2 Analisis Risiko Operasional & Adaptasi Pengguna

| Risiko Operasional | Tingkat Risiko | Dampak pada Bisnis | Rencana Mitigasi Human-Factor |
| :--- | :--- | :--- | :--- |
| **Inersia Kebiasaan Manual Staf** | Tinggi | Admin enggan menginput ke sistem dan kembali mencatat pesanan di buku nota kertas atau chat WA saja. | Sederhanakan formulir input di Frappe Desk (sembunyikan field yang tidak relevan). Buat Shortcut tombol cepat di halaman depan. Berikan insentif kemudahan cetak resi otomatis. |
| **Fluktuasi Harga Bahan Ulos Daerah** | Sedang | Selisih harga Ulos antara Rp25.000 s.d. Rp3.500.000 dapat mengacaukan estimasi HPP jika tidak dicatat presisi. | Sediakan input harga per lembar riil saat penerimaan barang (`Purchase Receipt`) yang secara otomatis merevaluasi HPP batch produksi spesifik tersebut. |
| **Keterlambatan Ekspedisi Daerah (3–5 Hari)** | Sedang | Keterlambatan bahan baku tiba dari Tapanuli menyebabkan target penyelesaian suvenir instansi meleset. | Sistem memberikan peringatan dini (*Lead Time Buffer Alert*) 7 hari sebelum estimasi tanggal mulai produksi massal pesanan custom. |

## 9. IDENTIFIKASI GAP KEBUTUHAN & REKOMENDASI KEPUTUSAN BISNIS

Berdasarkan telaah mendalam terhadap *Week 11 ESD (1).pdf* dan *Final Project Bab_IV_V_ERP.docx*, teridentifikasi sejumlah ambiguitas dan kebutuhan rincian teknis yang memerlukan klarifikasi formal sebelum implementasi dimulai:

### 9.1 Poin Klarifikasi & Rekomendasi Keputusan

1. **Target Rilis Versi ERPNext Produksi**:
   - *Fakta*: Repositori saat ini berada pada `develop` (v17.0.0-dev).
   - *Rekomendasi Arsitek*: Sangat disarankan menetapkan **ERPNext v15 (LTS)** untuk kestabilan jangka panjang UMKM Sabina Collection, karena v15 memiliki dokumentasi paling matang, dukungan add-on stabil, dan tidak rentan breaking changes harian.
2. **Skema Valuasi Limbah Sisa Produksi**:
   - *Fakta*: Dokumen menyebutkan pencatatan sisa limbah potongan kain Ulos dan kulit, namun belum mendefinisikan perlakuan akuntansinya.
   - *Rekomendasi Arsitek*: Limbah potongan Ulos berukuran sedang diklasifikasikan sebagai *By-Product* dengan nilai valuasi nominal Rp0 atau nilai taksiran pasar, yang dapat ditransfer ke gudang bahan kerajinan mikro untuk dijadikan suvenir gantungan kunci (*Zero-Waste Upcycling*).
3. **Mekanisme Pembayaran Upah Penjahit Borongan**:
   - *Fakta*: Dokumen menyatakan penjahit borongan dibayar secara tunai (*cash*).
   - *Rekomendasi Arsitek*: Sistem menerbitkan `Sabina Piecework Payout` yang secara otomatis mengkredit akun Kas Tunai Workshop Sabina (`1110 - Kas Operasional Workshop`) dan mendebit Beban Upah Borongan (`5120`), serta menghasilkan print-out tanda terima bertanda tangan basah penjahit sebagai bukti fisik audit kas.
4. **Kebijakan Batas Kredit (Credit Limit) & Jatuh Tempo Reseller**:
   - *Fakta*: Reseller memiliki fasilitas tempo bayar, namun batas nominal kredit belum dibakukan.
   - *Rekomendasi Arsitek*: Menetapkan aturan standar: Batas kredit reseller baru maksimal Rp2.000.000 dengan tempo 14 hari kalender. Pelanggaran batas kredit mewajibkan override persetujuan langsung dari Sabina Owner.
5. **Kebijakan Pengembalian Barang (Sales Return / Retur)**:
   - *Fakta*: Penanganan komplain dilakukan secara kekeluargaan.
   - *Rekomendasi Arsitek*: Sistem mengakomodasi 2 opsi retur: (a) Penggantian unit baru (Return & Replacement via Delivery Note ulang), atau (b) Penerbitan Nota Kredit (*Credit Note*) yang memotong tagihan belanja reseller berikutnya tanpa pengembalian uang tunai jika produk custom telah diproduksi sesuai sampel yang telah di-ACC.

---

## 10. KESIMPULAN & LANGKAH SELANJUTNYA
Dokumen perencanaan ini telah mengintegrasikan secara komprehensif:
- Analisis audit repositori dan mitigasi isolasi custom app.
- Pemetaan 6 modul enterprise (CRM, SCM, HRM, Marketing/Sales, Manufacturing, Accounting) dari DFD dan Kamus Data ESD.
- Rancangan antarmuka, WCAG 2.1 AA, dan 4 inovasi modul (Bab IV).
- Rancangan keamanan, SoD, dan kendali internal berlapis (Bab V).
- Spesifikasi teknis custom DocTypes, fields, dan skrip Frappe.
- Rencana eksekusi 10 iterasi bertahap.

**STATUS SAAT INI: ANALISIS & PERENCANAAN LENGKAP. KODE SUMBER BELUM DIMODIFIKASI.**  
*Menunggu persetujuan eksplisit dari Pengguna/Pemilik sebelum melangkah ke Iterasi 1 (Pembangunan Custom App).*
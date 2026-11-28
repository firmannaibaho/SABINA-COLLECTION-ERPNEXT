# SABINA ERP — User Guide (SOP Operasional)

## 1. Peran Pengguna & Akses
- **Sabina Owner:** Akses penuh seluruh modul, persetujuan Sampel ACC, persetujuan PO > Rp 5.000.000, override diskon > 5% dan kredit reseller, Laporan HPP, Laba Rugi, dan Arus Kas.
- **Sabina Admin:** Operasional harian — pendaftaran pelanggan/pemasok, input Sales Order multi-kanal, pelacakan sampel, penerimaan bahan baku, penugasan penjahit, penginputan nomor resi Lion Parcel/Kargo, dan pencatatan pembayaran harian.
- **Sabina Lead Tailor:** Pemantauan Work Order di workshop, pencatatan limbah produksi (`Sabina Production Waste Entry`), dan verifikasi QC fisik sebelum pencairan upah borongan.

## 2. Alur Pesanan Custom / B2B (14 Langkah)
1. **Admin** membuka *SABINA ERP Workspace -> Sales Order -> New*.
2. Pilih *Customer*, isi *Channel Penjualan*, centang **Pesanan Custom / B2B**, dan isi **Spesifikasi Custom Pelanggan**.
3. Simpan Sales Order — sistem otomatis menghitung target DP 30% dan mengatur status sampel ke `Pending Sample`.
4. Buat **Work Order** 1 unit (centang `Is 1-Unit Sample Production`) untuk prototipe sampel.
5. Klik tombol **Sabina Actions -> Create Sample Approval**, unggah foto prototipe, dan kirim sampel ke klien (`Sample Sent`).
6. Jika klien meminta revisi, ubah ke `Sample Revision`. Jika disetujui, **Sabina Owner** mengubah status menjadi `Sample Approved` dan Submit.
7. Catat pembayaran DP 30% melalui **Payment Entry** (rekening operasional Sabina) — status DP pada Sales Order otomatis berubah menjadi `DP Verified`.
8. Rilis **Work Order** produksi massal (sistem otomatis membuka kunci produksi setelah Sampel ACC + DP terverifikasi).
9. Selama/setelah produksi, **Lead Tailor** mencatat sisa potongan kain/kulit pada **Sabina Production Waste Entry**.
10. Setelah QC lolos, **Admin** membuat **Sabina Piecework Payout**, **Lead Tailor** mengisi `QC Verified By`, lalu Submit untuk mencetak Voucher Kas Tunai dan menjurnal otomatis beban upah borongan.
11. Catat pelunasan sisa pembayaran melalui **Payment Entry**.
12. Buat **Delivery Note**, pilih Ekspedisi (`Lion Parcel` / `Kargo`), masukkan **Nomor Resi (AWB)** dan **Ongkos Kirim Riil**, lalu Submit.
13. **Owner** memantau profitabilitas pesanan pada **SABINA ERP Executive Dashboard** dan laporan **Sabina HPP Per Order**.

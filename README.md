# Porto FMCG — Sales & Profit Analysis 2023–2025

Analisis profitabilitas bisnis FMCG memakai **Excel native** (Pivot Table + Chart), dikerjakan mengikuti alur kerja 9 tahap data analyst.

**Pertanyaan bisnis:** *Region mana yang layak di-expand berdasarkan profitabilitasnya, dan jenis promo apa yang paling efektif meningkatkan profit di region tersebut?*

## Dashboard

![Dashboard profitabilitas FMCG 2023–2025](dashboard.png)

Satu halaman A4 landscape, semua angka formula ke sheet `Data`/`Analisis` (bukan angka tempel). Buka `Porto_FMCG_Analisis.xlsx` → sheet **Dashboard**.

## Dataset

| Item | Keterangan |
| :--- | :--- |
| File | `fmcg_sales_marketing_profitability_2023_2025.csv` |
| Baris | 18.240 order (1 baris = 1 order) |
| Kolom | 27 |
| Periode | 2023-01-01 s/d 2025-12-31 |
| Sifat | **Data sintetis** — bukan data perusahaan sungguhan |

Kolom kunci: `Region`, `Country`, `Promotion_Type`, `Product_Category`, `Year`, `Units_Sold`, `Discount_Pct`, `Net_Revenue_USD`, `Profit_USD`, `Profit_Margin_Pct`.

## Alur kerja

![Alur kerja data analyst](Data%20Analysis%20Workflow%20Diagram.png)

| # | Tahap | Status |
| :- | :--- | :--- |
| 1 | Tujuan bisnis | ✅ |
| 2 | Pahami data | ✅ |
| 3 | Cleaning | ✅ |
| 4 | Transformasi | ✅ |
| 5 | Analisis (Pivot Table) | ✅ 5 pivot |
| 6 | Visualisasi (Dashboard) | ✅ |
| 7 | Insight | ✅ |
| 8 | Rekomendasi | ✅ |
| 9 | README final | ✅ |

## Laporan PDF

`Laporan_FMCG_2023-2025.pdf` — 8 halaman 16:9 bergaya deck konsultasi (narasi Situasi → Masalah → Pertanyaan → Solusi → Dampak, lalu Analysis, Solution, Implementation, Appendix).

| Halaman | Isi |
| :--- | :--- |
| 1 | Ringkasan naratif + tesis |
| 2 | Ringkasan eksekutif (KPI, tren 3 tahun, 3 temuan) |
| 3 | Papan skor ekspansi per region |
| 4 | Efektivitas jenis promo (profit, margin, profit/order) |
| 5 | Europe per negara + ekonomi kanal |
| 6 | Tiga tuas solusi + dampak terukur |
| 7 | Roadmap 12 bulan, KPI, risiko |
| 8 | Metode, keterbatasan, file |

Angka di laporan dihitung ulang dari CSV oleh `build_laporan.py` (tulis `laporan_fmcg.html`), lalu dicetak `render_laporan.py` (Chromium/Playwright). Kedua skrip ini hanya ada di mesin lokal, tidak disertakan di repo.

```bash
python build_laporan.py && python render_laporan.py
```

## Hasil sementara (terverifikasi)

**Ringkasan:** Net Revenue **14.449.920** · Profit **3.308.965** · Margin **22,9%**

**Profit per region**

| Region | Total Profit | Tren 2023→2025 |
| :--- | ---: | ---: |
| Europe | **1.135.420** | +13,5% ↑ |
| North America | 780.169 | +19,5% ↑ |
| Asia | 670.320 | +5,1% (turun 2025) |
| South America | 404.227 | +8,2% (turun 2025) |
| Oceania | 318.829 | +11,7% ↑ |

**Profit & margin per jenis promo**

| Promo | Total Profit | Margin |
| :--- | ---: | ---: |
| No Promo | 1.432.412 | **22,73%** |
| Bundle Offer | 487.231 | 19,15% |
| Seasonal Campaign | 477.539 | 18,71% |
| Flash Discount | 306.546 | 16,15% |
| Loyalty Cashback | 281.315 | 22,27% |
| Festival Campaign | 218.696 | 15,70% |
| Introductory Offer | 105.226 | 15,99% |

**Pembacaan awal:** Europe layak ekspansi (profit terbesar, margin sehat, tumbuh konsisten). Semua jenis promo menurunkan margin; yang paling ringan **Loyalty Cashback**.

## Isi repo

| File | Isi |
| :--- | :--- |
| `Porto_FMCG_Analisis.xlsx` | Workbook: sheet **Data** (18.240 baris), **Analisis** (ringkasan + 5 pivot), **Dashboard** |
| `Laporan_FMCG_2023-2025.pdf` | Laporan deck 8 halaman (16:9) |
| `dashboard.png` | Tangkapan sheet **Dashboard** untuk tampilan di README |
| `laporan_fmcg.html` | Sumber tampilan laporan (skrip pembuat tidak disertakan di repo) |
| `catatan_proyek.md` | Catatan kerja: tujuan, pemahaman data, cleaning log, hasil pivot |
| `workflow_data_analyst.md` | Diagram & penjelasan alur kerja 9 tahap |
| `fmcg_sales_marketing_profitability_2023_2025.csv` | Dataset mentah |

## Cara membuka

1. Unduh `Porto_FMCG_Analisis.xlsx`.
2. Buka di Excel (2016+).
3. Sheet **Analisis** berisi pivot table — klik salah satu sel pivot, lalu **PivotTable Analyze → Refresh** bila angka ingin dihitung ulang.

## Catatan kehati-hatian

- Data **sintetis**: pola yang ditemukan adalah pola dataset, bukan kondisi pasar nyata.
- Tidak ada data biaya ekspansi, jadi "layak ekspansi" diukur dari **profitabilitas, margin, dan tren**, bukan ROI aktual.
- Tidak ada pembanding eksperimen: hubungan promo–profit bersifat **asosiasi**, bukan sebab-akibat.
- Total profit per promo dipengaruhi jumlah order tiap promo (No Promo 6.741 order vs Introductory Offer 751 order).

## 1. Tujuan bisnis

**Problem utama:**
> *"Region mana yang layak di-expand berdasarkan profitabilitasnya, dan jenis promo apa yang paling efektif meningkatkan profit di region tersebut?"*

**Mengapa penting (tujuan bisnis):**
Perusahaan perlu tahu **ke mana mengalokasikan sumber daya ekspansi** (buka pasar/gudang baru) dan **promo jenis apa yang dipakai** di tiap region agar budget promo tidak sekadar memotong margin. Salah ekspansi = biaya besar tanpa hasil; salah promo = profit tergerus.

**Definisi "layak ekspansi" (kriteria terukur):**
Sebuah region disebut **layak ekspansi** jika memenuhi 3 kriteria berikut:
1. **Ukuran profit** — Total `Profit_USD` besar (kontribusi absolut ke laba).
2. **Margin** — `Profit_Margin_Pct` sehat. *Catatan: dari cek awal, margin antar region kemungkinan mirip, jadi ini jadi syarat "sehat", bukan pembeda utama.*
3. **Tren pertumbuhan profit 2023→2025** — profit **naik** dari tahun ke tahun. **Ini pembeda utama** karena margin mirip antar region.

Karena keputusan buka gudang biasanya **per negara**, region terpilih akan **diturunkan ke level negara** untuk lihat negara mana di dalamnya yang paling menjanjikan.

**Pertanyaan turunan yang dijawab analisis:**
1. Bagaimana **profit, margin, dan tren 2023–2025 tiap region**?
2. **Jenis promo** apa yang **paling menguntungkan**? Metrik utama = **Total Profit per promo**; pendukung = **Profit Margin %**. Dibandingkan juga dengan **"No Promo"** sebagai patokan.
3. Di region yang layak ekspansi, **negara mana yang paling menjanjikan**, dan **promo apa yang paling menguntungkan** di sana?

**Batasan (scope):** Data FMCG 2023–2025, **18.240 order** (1 baris = 1 order), 27 kolom. **Data sintetis** (bukan data perusahaan sungguhan). Tidak ada data biaya ekspansi, jadi "layak ekspansi" diukur dari **profitabilitas, margin, & tren pertumbuhan**, bukan ROI ekspansi aktual. Data **tidak punya pembanding eksperimen**, jadi hubungan promo–profit bersifat **asosiasi (pola)**, bukan bukti sebab-akibat.

## 2. Tentang data

**Ringkasan:** 18.240 order, 27 kolom, periode **2023–2025**. Data **sintetis** (1 baris = 1 order).

**Tipe data:** teks (rata kiri), angka/tanggal (rata kanan).

**3 kelompok kolom:**
- **ID unik** (penanda, tidak dianalisis): `Order_ID`, `SKU`
- **Dimensi/kategori** (buat pivot): `Order_Date`, `Year`, `Quarter`, `Month`, `Month_Name`, `Region`, `Country`, `City`, `Sales_Person`, `Customer_Type`, `Sales_Channel`, `Promotion_Type`, `Product_Category`, `Brand`, `Product_Name`
- **Ukuran/angka** (dihitung): `Units_Sold`, `Unit_Price_USD`, `Discount_Pct`, `Gross_Sales_USD`, `Marketing_Spend_USD`, `COGS_USD`, `Logistics_Cost_USD`, `Net_Revenue_USD`, `Profit_USD`, `Profit_Margin_Pct`

**Catatan penting:** ada baris dengan `Profit_USD` / `Profit_Margin_Pct` **minus** (rugi) → dipakai di cleaning (outlier) & analisis.

## 3. Cleaning log

**Hasil pengecekan awal (data cukup bersih):**
1. **Duplikat** — `Order_ID` unik, **0 duplikat**.
2. **Nilai kosong** — **0 sel kosong** di semua kolom.
3. **Angka tidak wajar** — `Units_Sold` semua **> 0** (tidak ada minus/nol).
4. **Baris rugi** — ada **784 baris** dengan `Profit_USD` **minus** (rugi). **Tetap dipakai**, tidak dihapus, karena ini transaksi rugi nyata dan penting untuk analisis.

**Tindakan cleaning:**
1. Tambah **1 kolom baru `Status`** di sheet **Data** (kolom AB).
2. Rumus: `=IF(Z2<0,"Rugi","Untung")` → di-drag sampai baris 18.240.
3. Hasil: **17.456 `Untung`**, **784 `Rugi`** (total 18.240 baris, sesuai jumlah order).

**Kesimpulan:** data **tidak perlu dibuang** — hanya ditambah kolom `Status` untuk memudah segmentasi untung/rugi.

## 4. Kolom bantu (transformasi)

**Keputusan: tidak menambah kolom bantu baru.** Kolom yang ada (`Region`, `Country`, `Promotion_Type`, `Year`, `Profit_USD`, `Profit_Margin_Pct`, `Status`) sudah cukup untuk semua pivot & grafik. Menambah kolom yang tak dipakai hanya memperberat file tanpa manfaat.

## 5. Temuan sementara

**Ringkasan sheet Analisis (dihitung ulang dari sheet Data):**

| Metrik | Nilai |
| --- | ---: |
| Total Net Revenue | **14.449.920** |
| Total Profit | **3.308.965** |
| Profit Margin | **22,9%** |

**Pivot A — profit & margin per region (sel A6):**

| Region | Total Profit | Margin |
| --- | ---: | ---: |
| Europe | **1.135.420** | ~20% |
| North America | 780.169 | ~20% |
| Asia | 670.320 | ~20% |
| South America | 404.227 | ~20% |
| Oceania | 318.829 | **16,6%** |

**Pivot B — tren profit per region (sel A14):**

| Region | 2023 | 2024 | 2025 | 23→25 |
| --- | ---: | ---: | ---: | ---: |
| Europe | 349.635 | 388.896 | 396.889 | **+13,5%** ↑ |
| North America | 241.497 | 249.986 | 288.686 | **+19,5%** ↑ |
| Asia | 214.161 | 231.074 | 225.085 | +5,1% (turun 2025) |
| South America | 127.292 | 139.149 | 137.786 | +8,3% (turun 2025) |
| Oceania | 100.898 | 105.248 | 112.682 | +11,7% ↑ |

**Pivot C — profit & margin per promo, semua region (sel A23):**

| Promo | Total Profit | Margin |
| --- | ---: | ---: |
| No Promo | **1.432.412** | **22,73%** |
| Bundle Offer | 487.231 | 19,15% |
| Seasonal Campaign | 477.539 | 18,71% |
| Flash Discount | 306.546 | 16,15% |
| Loyalty Cashback | 281.315 | **22,27%** |
| Festival Campaign | 218.696 | 15,70% |
| Introductory Offer | 105.226 | 15,99% |

**Pivot D — profit per negara di Europe (sel A36, filter Europe):**

| Country | Profit |
| --- | ---: |
| UK | **278.117** |
| Germany | 272.568 |
| France | 236.759 |
| Italy | 185.716 |
| Spain | 162.259 |
| **Total** | **1.135.420** |

**Pivot E — profit per promo di Europe (sel A44, filter Europe):**

| Promo | Profit (Europe) |
| --- | ---: |
| No Promo | **483.701** |
| Bundle Offer | 173.215 |
| Seasonal Campaign | 162.994 |
| Flash Discount | 104.024 |
| Loyalty Cashback | 103.739 |
| Festival Campaign | 70.829 |
| Introductory Offer | 36.919 |
| **Total** | **1.135.420** |

**Bacaan sementara:**
1. **Europe layak ekspansi** — profit terbesar (1.135.420 = 34% total), margin sehat ~20%, dan naik konsisten 3 tahun (+13,5%). North America tumbuh lebih cepat (+19,5%) tapi profit 31% lebih kecil.
2. **Semua jenis promo menurunkan margin** (22,7% → 15–19%). Yang paling sedikit merusak: **Loyalty Cashback** (22,27%, hampir setara No Promo). Yang paling mahal: **Festival Campaign** & **Flash Discount** (~15–16%).
3. Di Europe, pola sama: **No Promo** paling untung, disusul **Bundle Offer**; **Introductory Offer** & **Festival Campaign** paling kecil.
4. **Margin hampir seragam (~20%)** antar region — kecuali Oceania (16,6%). Jadi pembeda utama memang **tren pertumbuhan**, bukan margin.

**Catatan kehati-hatian:** total profit per promo dipengaruhi **jumlah order** tiap promo (No Promo 6.741 order vs Introductory Offer 751). Hubungan promo–profit = **asosiasi**, bukan sebab-akibat.

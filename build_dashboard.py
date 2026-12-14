"""Bangun sheet Dashboard di Porto_FMCG_Analisis.xlsx.

Jalankan: python build_dashboard.py [file.xlsx]
Semua angka dashboard = formula ke sheet Data/Analisis, jadi ikut berubah
setelah Ctrl+Alt+F5 / F9. Pengecualian: teks growth & callout (statis).
"""
import datetime
import shutil
import sys

import pandas as pd
from openpyxl import load_workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.data_source import NumFmt
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.layout import Layout, ManualLayout
from openpyxl.chart.marker import DataPoint, Marker
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.text import RichText
from openpyxl.drawing.text import CharacterProperties, Paragraph, ParagraphProperties
from openpyxl.formatting.formatting import ConditionalFormattingList
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.properties import PageSetupProperties

SRC = sys.argv[1] if len(sys.argv) > 1 else "Porto_FMCG_Analisis.xlsx"
CSV = "fmcg_sales_marketing_profitability_2023_2025.csv"

GREEN, BEIGE = "0F5132", "D6CEBE"
CARD, LINE_C = "F5F5F6", "E3E1DA"
INK, GRAY, PALE = "1B2B22", "6B7078", "E8F1E9"

thin = Side(style="thin", color=LINE_C)
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

df = pd.read_csv(CSV)

# ---------- self-check angka (gagal = stop, jangan tulis file rusak) ----------
assert abs(df.Profit_USD.sum() - 3308965.31) < 0.01
assert abs(df.Net_Revenue_USD.sum() - 14449920.00) < 0.01

regions = ["Europe", "North America", "Asia", "South America", "Oceania"]
exp_reg = {"Europe": 1135420.40, "North America": 780169.10, "Asia": 670320.46,
           "South America": 404226.59, "Oceania": 318828.76}
for r, v in exp_reg.items():
    assert abs(df[df.Region == r].Profit_USD.sum() - v) < 0.01, r

promos = ["No Promo", "Bundle Offer", "Seasonal Campaign", "Flash Discount",
          "Loyalty Cashback", "Festival Campaign", "Introductory Offer"]
exp_promo = {"No Promo": (1432411.66, 22.7303), "Bundle Offer": (487231.45, 19.1453),
             "Seasonal Campaign": (477538.93, 18.7134), "Flash Discount": (306545.88, 16.1524),
             "Loyalty Cashback": (281314.87, 22.2668), "Festival Campaign": (218696.37, 15.7017),
             "Introductory Offer": (105226.15, 15.9892)}
for p, (prof, marg) in exp_promo.items():
    got = df[df.Promotion_Type == p]
    assert abs(got.Profit_USD.sum() - prof) < 0.01, p
    assert abs(got.Profit_Margin_Pct.mean() - marg) < 0.01, p

eu = df[df.Region == "Europe"]
countries = ["UK", "Germany", "France", "Italy", "Spain"]
exp_ctr = {"UK": 278117.08, "Germany": 272568.17, "France": 236759.47,
           "Italy": 185716.41, "Spain": 162259.27}
for c, v in exp_ctr.items():
    assert abs(eu[eu.Country == c].Profit_USD.sum() - v) < 0.01, c

growth = {r: 100 * (df[(df.Region == r) & (df.Year == 2025)].Profit_USD.sum()
                    / df[(df.Region == r) & (df.Year == 2023)].Profit_USD.sum() - 1)
          for r in regions}
assert abs(growth["Europe"] - 13.5) < 0.1

promo_n = df[df.Promotion_Type != "No Promo"].shape[0]
promo_share_n = 100 * promo_n / len(df)
promo_profit = df[df.Promotion_Type != "No Promo"].Profit_USD.sum()
promo_share_p = 100 * promo_profit / df.Profit_USD.sum()
eu_top3 = eu[eu.Country.isin(["UK", "Germany", "France"])].Profit_USD.sum()
eu_top3_share = 100 * eu_top3 / eu.Profit_USD.sum()

# ---------- backup ----------
stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
if SRC == "Porto_FMCG_Analisis.xlsx":
    shutil.copy(SRC, SRC.replace(".xlsx", f"_backup_{stamp}.xlsx"))

wb = load_workbook(SRC)
ds = wb["Dashboard"]

# reset supaya skrip bisa dijalankan ulang
for rng in list(ds.merged_cells.ranges):
    ds.unmerge_cells(str(rng))
ds._charts = []
ds.conditional_formatting = ConditionalFormattingList()  # hapus data bar sisa
for row in ds.iter_rows(min_row=1, max_row=60, min_col=1, max_col=24):
    for c in row:
        c.value = None
        c.fill = PatternFill()
        c.border = Border()
        c.font = Font()

for col in "BCDEFGHIJKLMNOP":
    ds.column_dimensions[col].width = 11
ds.column_dimensions["A"].width = 2

heights = {1: 16, 2: 30, 3: 18, 4: 6, 5: 14, 6: 30, 7: 14, 8: 8, 9: 20,
           28: 8, 29: 20, 46: 14, 47: 6, 48: 26, 49: 6, 50: 18}
for r in list(range(10, 28)) + list(range(30, 46)):
    heights[r] = 14
for r, h in heights.items():
    ds.row_dimensions[r].height = h


def box(r1, c1, r2, c2, fill=None):
    for row in ds.iter_rows(min_row=r1, max_row=r2, min_col=c1, max_col=c2):
        for c in row:
            c.border = BOX
            if fill:
                c.fill = PatternFill("solid", fgColor=fill)


def put(rng, value, size=10, bold=False, color=INK, align="left", fmt=None,
        fill=None, wrap=False):
    c = ds[rng.split(":")[0]]
    c.value = value
    c.font = Font(name="Segoe UI", size=size, bold=bold, color=color)
    c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=wrap)
    if fmt:
        c.number_format = fmt
    if ":" in rng:
        ds.merge_cells(rng)
    if fill:
        a, b = rng.split(":")
        box(ds[a].row, ds[a].column, ds[b].row, ds[b].column, fill)


def chart_card(ch):
    ch.graphical_properties = GraphicalProperties(solidFill="FFFFFF")
    ch.graphical_properties.line.solidFill = LINE_C
    ch.graphical_properties.line.width = 9525


def small_text():
    props = CharacterProperties(sz=800)
    return RichText(bodyPr=None, p=[Paragraph(pPr=ParagraphProperties(defRPr=props),
                                              endParaRPr=props)])


# ---------- judul ----------
put("B2:P2", "Profitabilitas FMCG 2023–2025", size=22, bold=True, color=GREEN)
put("B3:P3", "Rekomendasi ekspansi: Europe region paling menguntungkan, dengan Loyalty Cashback "
             "sebagai promo paling efektif menjaga margin profit.", size=11, color=GRAY)
put("N1:P1", "18.240 order · 5 region · data sintetis", size=8, color=GREEN,
    align="center", fill=PALE)

# ---------- KPI ----------
cards = [("B5:F7", "TOTAL PROFIT", "=Analisis!B3", '"US$ "#,##0', "2023–2025, 18.240 order"),
         ("G5:K7", "NET REVENUE", "=Analisis!B2", '"US$ "#,##0', "18.240 order"),
         ("L5:P7", "PROFIT MARGIN", "=Analisis!B4", "0.0%", "profit ÷ net revenue")]
for rng, label, formula, fmt, note in cards:
    a, b = rng.split(":")
    ra, ca, rb, cb = ds[a].row, ds[a].column, ds[b].row, ds[b].column
    box(ra, ca, rb, cb, CARD)
    for col in range(ca, cb + 1):  # aksen atas hijau
        cell = ds.cell(row=ra, column=col)
        cell.border = Border(left=thin, right=thin, top=Side(style="medium", color=GREEN),
                             bottom=thin)
    if rng != cards[-1][0]:  # pemisah putih antar kartu
        for row in range(ra, rb + 1):
            cell = ds.cell(row=row, column=cb)
            cell.border = Border(left=cell.border.left, top=cell.border.top,
                                 bottom=cell.border.bottom,
                                 right=Side(style="thick", color="FFFFFF"))
    la = ds.cell(row=ra, column=ca).column_letter
    lb = ds.cell(row=ra, column=cb).column_letter
    put(f"{la}{ra}:{lb}{ra}", label, size=8, bold=True, color=GRAY)
    put(f"{la}{ra+1}:{lb}{ra+1}", formula, size=18, bold=True, color=GREEN, fmt=fmt)
    put(f"{la}{ra+2}:{lb}{ra+2}", note, size=8, color=GRAY)

# ---------- data bantu di sheet tersembunyi ----------
for col in "QRSTUVW":
    ds.column_dimensions[col].hidden = False
if "_bantu" in wb.sheetnames:
    del wb["_bantu"]
hs = wb.create_sheet("_bantu")
hs.sheet_state = "hidden"

hs["R19"], hs["S19"] = "Region", "Profit"
for i, r in enumerate(reversed(regions)):  # dibalik: Europe tampil paling atas di bar chart
    hs[f"R{20+i}"] = r
    hs[f"S{20+i}"] = f'=SUMIF(Data!$G:$G,$R{20+i},Data!$Z:$Z)'
    hs[f"S{20+i}"].number_format = '"US$ "#,##0'
hs["R25"], hs["S25"] = "Total", "=SUM(S20:S24)"

hs["S14"], hs["T14"], hs["U14"], hs["V14"], hs["W14"] = regions
hs["R15"], hs["R16"], hs["R17"] = 2023, 2024, 2025
for col in "STUVW":
    for ri, year in zip((15, 16, 17), (2023, 2024, 2025)):
        hs[f"{col}{ri}"] = f'=SUMIFS(Data!$Z:$Z,Data!$G:$G,{col}$14,Data!$C:$C,$R{ri})'

# ---------- panel 1 kiri: profit per region ----------
put("B9:H9", "PROFIT PER REGION (2023–2025)", size=10, bold=True, color="FFFFFF", fill=GREEN)

bar = BarChart()
bar.type, bar.style, bar.gapWidth = "bar", 10, 45
bar.legend = None
bar.add_data(Reference(hs, min_col=19, min_row=19, max_row=24), titles_from_data=True)
bar.set_categories(Reference(hs, min_col=18, min_row=20, max_row=24))
s = bar.series[0]
s.graphicalProperties = GraphicalProperties(solidFill=BEIGE)
s.graphicalProperties.line.noFill = True
s.dPt = [DataPoint(idx=4, spPr=GraphicalProperties(solidFill=GREEN))]
s.dLbls = DataLabelList()
s.dLbls.showVal, s.dLbls.position = True, "outEnd"
s.dLbls.showSerName, s.dLbls.showCatName = False, False
s.dLbls.showLegendKey, s.dLbls.showPercent = False, False
s.dLbls.txPr = small_text()
bar.x_axis.delete = False
bar.y_axis.delete = True
bar.y_axis.majorGridlines = None
bar.layout = Layout(manualLayout=ManualLayout(xMode="edge", yMode="edge",
                                              x=0.18, y=0.05, w=0.52, h=0.90))
bar.width, bar.height = 15.4, 8.7
chart_card(bar)
ds.add_chart(bar, "B10")

# ---------- panel 1 kanan: tabel promo ----------
put("J9:P9", "JENIS PROMO: PROFIT & MARGIN", size=10, bold=True, color="FFFFFF", fill=GREEN)
put("J10:L10", "Jenis Promo", size=8, bold=True, color=GRAY)
put("M10:N10", "Total Profit (US$)", size=8, bold=True, color=GRAY, align="right")
put("O10:P10", "Margin (%)", size=8, bold=True, color=GRAY, align="right")
for i, p in enumerate(promos):
    r = 11 + i
    put(f"J{r}:L{r}", p, size=9, bold=(p == "No Promo"))
    put(f"M{r}:N{r}", f'=SUMIF(Data!$M:$M,$J{r},Data!$Z:$Z)', size=9,
        align="right", fmt='"US$ "#,##0')
    put(f"O{r}:P{r}", f'=AVERAGEIF(Data!$M:$M,$J{r},Data!$AA:$AA)', size=9,
        align="right", fmt='0.00"%"')
    box(r, 10, r, 16)
    if p in ("No Promo", "Loyalty Cashback"):
        for c in range(10, 17):
            ds.cell(row=r, column=c).fill = PatternFill("solid", fgColor=PALE)
put("J18:L18", "Total", size=9, bold=True, color=GREEN)
put("M18:N18", "=SUM(M11:M17)", size=9, bold=True, color=GREEN, align="right",
    fmt='"US$ "#,##0')
put("O18:P18", "=AVERAGE(Data!$AA:$AA)", size=9, bold=True, color=GREEN, align="right",
    fmt='0.00"%"')
box(18, 10, 18, 16, PALE)
put("J19:P19", "*Margin = rata-rata Profit_Margin_Pct per order", size=8, color=GRAY)
box(21, 10, 26, 16, CARD)
put("J21:P21", "APA ARTINYA", size=8, bold=True, color=GREEN)
put("J22:P26", f"{promo_n:,} order ({promo_share_n:.0f}%) memakai promo dan menghasilkan "
               f"US$ {promo_profit:,.0f} profit ({promo_share_p:.0f}%). Loyalty Cashback "
               f"paling dekat ke No Promo: 22,27% vs 22,73%.".replace(",", "."),
    size=9, color=INK, wrap=True)

# ---------- panel 2 kiri: tren ----------
put("B29:H29", "TREN PROFIT PER REGION 2023–2025", size=10, bold=True, color="FFFFFF", fill=GREEN)

line = LineChart()
line.style = 12
line.add_data(Reference(hs, min_col=19, max_col=23, min_row=14, max_row=17), titles_from_data=True)
line.set_categories(Reference(hs, min_col=18, min_row=15, max_row=17))
for ser, color in zip(line.series, [GREEN, "5B6B79", "8C9A7B", "7C8B99", BEIGE]):
    ser.graphicalProperties = GraphicalProperties()
    ser.graphicalProperties.line.solidFill = color
    ser.graphicalProperties.line.width = 25000
    ser.marker = Marker(symbol="circle", size=5)
    ser.marker.graphicalProperties = GraphicalProperties(solidFill=color)
line.y_axis.numFmt = "#,##0"
line.y_axis.delete = False
line.y_axis.majorGridlines.spPr = GraphicalProperties()
line.y_axis.majorGridlines.spPr.line.solidFill = "EDEDF0"
line.x_axis.delete = False
line.legend.position = "b"
line.legend.overlay = False
line.width, line.height = 15.4, 7.8
chart_card(line)
ds.add_chart(line, "B30")

# ---------- panel 2 kanan: negara Europe ----------
put("J29:P29", "PROFIT PER NEGARA DI EUROPE", size=10, bold=True, color="FFFFFF", fill=GREEN)
put("J30:L30", "Negara", size=8, bold=True, color=GRAY)
put("M30:N30", "Profit (US$)", size=8, bold=True, color=GRAY, align="right")
put("O30:P30", "Porsi", size=8, bold=True, color=GRAY, align="right")
for i, ctry in enumerate(countries):
    r = 31 + i
    put(f"J{r}:L{r}", ctry, size=9)
    put(f"M{r}:N{r}", f'=SUMIFS(Data!$Z:$Z,Data!$G:$G,"Europe",Data!$H:$H,$J{r})',
        size=9, align="right", fmt='"US$ "#,##0')
    put(f"O{r}:P{r}", f"=M{r}/$M$36", size=9, align="right", fmt="0.0%")
    box(r, 10, r, 16)
put("J36:L36", "Total Europe", size=9, bold=True, color=GREEN)
put("M36:N36", "=SUM(M31:M35)", size=9, bold=True, color=GREEN, align="right",
    fmt='"US$ "#,##0')
put("O36:P36", "=SUM(O31:O35)", size=9, bold=True, color=GREEN, align="right", fmt="0.0%")
box(36, 10, 36, 16, PALE)
put("J37:P37", "Margin 5 negara nyaris sama (23,2–24,0%), prioritas ikut ukuran profit.",
    size=8, color=GRAY)
box(39, 10, 44, 16, CARD)
put("J39:P39", "APA ARTINYA", size=8, bold=True, color=GREEN)
put("J40:P44", f"UK + Germany + France = {eu_top3_share:.0f}% profit Europe "
               f"(US$ {eu_top3:,.0f}). Urutan ekspansi: UK → Germany → France.".replace(",", "."),
    size=9, color=INK, wrap=True)

# shortcut: teks growth statis (nama series Excel tak bisa menempel % dari sel),
# ganti manual bila data berubah drastis.
growth_txt = "Pertumbuhan 2023→2025: " + " · ".join(
    f"{r} {growth[r]:+.1f}".replace(".", ",") + "%" for r in regions)
put("B46:H46", growth_txt, size=8, color=GRAY)

# ---------- kesimpulan & footer ----------
put("B48:P48", "Kesimpulan: Europe layak ekspansi pertama; Loyalty Cashback promo paling ringan "
               "memotong margin.", size=10, bold=True, color=GREEN, fill=PALE)
put("B50:P50", "Sumber: Porto_FMCG_Analisis.xlsx (sheet Data & Analisis) · Data sintetis; "
               "hubungan promo–profit bersifat asosiasi, bukan sebab-akibat.", size=8, color=GRAY)

# ---------- halaman ----------
ds.sheet_view.showGridLines = False
ds.sheet_view.zoomScale = 90
ds.page_setup.orientation = "landscape"
ds.page_setup.paperSize = 9
ds.page_setup.fitToWidth = 1
ds.page_setup.fitToHeight = 1
ds.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
ds.page_margins = PageMargins(left=0.25, right=0.25, top=0.3, bottom=0.3,
                              header=0.15, footer=0.15)
ds.print_options.horizontalCentered = True
ds.print_area = "A1:P50"

wb.calculation.fullCalcOnLoad = True
wb.save(SRC)
print("ok", SRC)

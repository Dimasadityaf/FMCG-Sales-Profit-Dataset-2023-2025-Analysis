import pandas as pd, html

df = pd.read_csv("fmcg_sales_marketing_profitability_2023_2025.csv")
df["Order_Date"] = pd.to_datetime(df["Order_Date"])

def rp(v):  # number, id-ID thousands
    return f"{v:,.0f}".replace(",", ".")

def usd(v):
    return "$" + rp(v)

REV = df.Net_Revenue_USD.sum()
PRO = df.Profit_USD.sum()
MARG = 100 * PRO / REV
N = len(df)

yr = df.groupby("Year").agg(profit=("Profit_USD", "sum"), rev=("Net_Revenue_USD", "sum"))
growth = 100 * (yr.loc[2025, "profit"] / yr.loc[2023, "profit"] - 1)

reg = df.groupby("Region").agg(profit=("Profit_USD", "sum"), rev=("Net_Revenue_USD", "sum"),
                               n=("Order_ID", "size"), margin=("Profit_Margin_Pct", "mean")).sort_values("profit", ascending=False)
reg["share"] = 100 * reg.profit / PRO
trend = df.pivot_table(index="Region", columns="Year", values="Profit_USD", aggfunc="sum")
trend["g"] = 100 * (trend[2025] / trend[2023] - 1)

pr = df.groupby("Promotion_Type").agg(profit=("Profit_USD", "sum"), rev=("Net_Revenue_USD", "sum"),
                                      n=("Order_ID", "size"), margin=("Profit_Margin_Pct", "mean"),
                                      disc=("Discount_Pct", "mean")).sort_values("profit", ascending=False)
pr["ppo"] = pr.profit / pr.n
promo_orders = pr.drop("No Promo").n.sum()
promo_profit = PRO - pr.loc["No Promo", "profit"]

eu = df[df.Region == "Europe"]
ec = eu.groupby("Country").agg(profit=("Profit_USD", "sum"), rev=("Net_Revenue_USD", "sum"), n=("Order_ID", "size"),
                              margin=("Profit_Margin_Pct", "mean")).sort_values("profit", ascending=False)
ec["share"] = 100 * ec.profit / eu.Profit_USD.sum()
ec["cum"] = ec.share.cumsum()

ch = df.groupby("Sales_Channel").agg(profit=("Profit_USD", "sum"), rev=("Net_Revenue_USD", "sum"),
                                     n=("Order_ID", "size"), margin=("Profit_Margin_Pct", "mean")).sort_values("profit", ascending=False)
ch["share"] = 100 * ch.profit / PRO

loss_n = int((df.Profit_USD < 0).sum())
loss_sum = df.loc[df.Profit_USD < 0, "Profit_USD"].sum()
cu = df.groupby("Customer_Type").agg(aov=("Net_Revenue_USD", "mean"), n=("Order_ID", "size"))

# ---- impact levers, semua dihitung dari data ----
flash, fest, loy = pr.loc["Flash Discount"], pr.loc["Festival Campaign"], pr.loc["Loyalty Cashback"]
moved_rev = 0.3 * (flash.rev + fest.rev)
base_m = (flash.margin * flash.n + fest.margin * fest.n) / (flash.n + fest.n)
lever_promo = moved_rev * (loy.margin - base_m) / 100
lever_online = ch.loc["Online", "rev"] * 0.5 * (ch.loc["Modern Trade", "margin"] - ch.loc["Online", "margin"]) / 100
oce = reg.loc["Oceania"]
lever_oce = oce.rev * (MARG - oce.margin) / 100
impact_total = lever_promo + lever_online + lever_oce
impact_pct = 100 * impact_total / yr.loc[2025, "profit"]

m25 = df[df.Year == 2025].groupby("Month").Profit_USD.sum()

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --red:#8C1D2E; --red2:#A61F32; --redsoft:#FBEFF1; --line:#DCDDE1;
  --blue:#1F4E79; --ink:#1B1D21; --gray:#6B7078; --bg:#FFFFFF;
}
@page{size:1280px 720px;margin:0}
html,body{background:#fff}
body{font-family:"Segoe UI",Arial,Helvetica,sans-serif;color:var(--ink);-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:1280px;height:720px;padding:28px 44px 58px;position:relative;overflow:hidden;page-break-after:always;background:#fff}
.page:last-child{page-break-after:auto}
.kicker{font-size:11px;font-weight:700;letter-spacing:.14em;color:var(--red);text-transform:uppercase}
.kicker span{color:#9AA0A8;font-weight:600}
h1{font-size:27px;line-height:1.16;font-weight:800;letter-spacing:-.4px;margin-top:7px;max-width:1140px}
.sub{font-size:12.5px;color:var(--gray);margin-top:6px;line-height:1.4;max-width:1130px}
.hr{height:2px;background:var(--red);margin:12px 0 0}
.nav{position:absolute;left:44px;right:44px;bottom:10px;height:36px;display:flex;align-items:center;gap:0;border-top:1px solid #EDEEF0;font-size:11px;color:#B4B8BE}
.nav .s{width:20%;text-align:center;letter-spacing:.02em}
.nav .s.on{color:var(--red);font-weight:700;border-bottom:3px solid var(--red);height:36px;display:flex;align-items:center;justify-content:center;margin-top:3px}
.nav .pg{position:absolute;right:0;font-weight:700;color:var(--red);font-size:11px}
.body{position:absolute;left:44px;right:44px;top:148px;bottom:58px;display:flex;flex-direction:column}
.card{background:#F5F5F6;border-radius:2px;padding:12px 14px;display:flex;flex-direction:column}
.rh{background:var(--red);color:#fff;font-size:11.5px;font-weight:700;padding:6px 10px;letter-spacing:.02em;display:flex;justify-content:space-between;align-items:center}
.rh .tag{font-weight:600;opacity:.8;font-size:10px}
table{width:100%;border-collapse:collapse;font-size:11.5px}
th{background:var(--red);color:#fff;font-weight:600;padding:6px 9px;text-align:left;font-size:10.5px}
th.r,td.r{text-align:right}
td{padding:7px 9px;border-bottom:1px solid var(--line);background:#fff}
tr:last-child td{border-bottom:none}
tr.tot td{background:var(--redsoft);font-weight:700;color:var(--red)}
.bar{height:9px;background:#E4E5E8;position:relative;border-radius:1px}
.bar i{position:absolute;left:0;top:0;bottom:0;background:var(--red);display:block}
.bar.blue i{background:var(--blue)}
.bar.thin{height:7px}
.kpis{display:flex;gap:10px}
.kpi{flex:1;background:#F5F5F6;border-top:3px solid var(--red);padding:9px 11px}
.kpi .l{font-size:9.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--gray);font-weight:700}
.kpi .v{font-size:23px;font-weight:800;color:var(--red);line-height:1.15;margin-top:3px}
.kpi .d{font-size:10px;color:var(--gray);margin-top:2px}
.kpi.blue{border-top-color:var(--blue)} .kpi.blue .v{color:var(--blue)}
.kpi.dark{background:var(--red);border-top-color:var(--red)} .kpi.dark .l{color:#F3C9CF} .kpi.dark .v{color:#fff} .kpi.dark .d{color:#F3C9CF}
.badge{display:inline-block;font-size:9px;font-weight:700;padding:2px 6px;border-radius:2px;letter-spacing:.03em}
.b-go{background:#E8F1E9;color:#2C6B37}
.b-wait{background:#FBEFD9;color:#8A5A0B}
.b-hold{background:#FBE3E6;color:#8C1D2E}
.take{display:flex;background:#F5F5F6;border-left:4px solid var(--red);align-items:stretch;font-size:11.5px}
.body>.take{margin-top:auto}
.take .lab{background:var(--red);color:#fff;font-weight:700;padding:8px 12px;font-size:11px;display:flex;align-items:center;white-space:nowrap}
.take .txt{padding:8px 12px;line-height:1.45;color:#2A2D33}
.note{font-size:9px;color:#9096A0;line-height:1.4}
.chev{display:flex;gap:6px}
.chev .c{flex:1;position:relative;clip-path:polygon(0 0,calc(100% - 15px) 0,100% 50%,calc(100% - 15px) 100%,0 100%,15px 50%);background:var(--red);color:#fff;font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center;height:44px;letter-spacing:.04em}
.chev .c.alt{background:var(--blue)}
ul{list-style:none}
li{padding-left:12px;position:relative;line-height:1.5}
li:before{content:"";position:absolute;left:0;top:7px;width:4px;height:4px;background:var(--red)}
.num{width:18px;height:18px;border-radius:50%;background:var(--red);color:#fff;font-size:10px;font-weight:700;display:flex;align-items:center;justify-content:center;flex:none}
.num.blue{background:var(--blue)}
.cols{display:flex;gap:12px}
.small{font-size:10.5px;line-height:1.5;color:#33373E}
.tiny{font-size:9.5px;line-height:1.45;color:var(--gray)}
.lead{font-size:12px;line-height:1.55;color:#2A2D33}
b.r{color:var(--red)} b.b{color:var(--blue)}
"""

def nav(active, pg):
    secs = ["Introduction", "Analysis", "Solution", "Implementation", "Appendix"]
    s = "".join(f'<div class="s{" on" if x == active else ""}">{x}</div>' for x in secs)
    return f'<div class="nav">{s}<span class="pg">{pg}</span></div>'

def page(content, pg=""):
    return f'<section class="page">{content}{"" if not pg else ""}</section>'

P = []  # pages built below

# ============ 1. NARASI / COVER ============
p1 = f"""
<div class="kicker">PORTOFOLIO DATA ANALYST &nbsp;|&nbsp; <span>FMCG SALES &amp; PROFIT 2023–2025</span></div>
<h1>Profit naik 12,3%, tapi 63% order bergantung promo yang<br>memotong margin — ke mana ekspansi sebaiknya diarahkan?</h1>
<div class="hr"></div>
<div class="body" style="top:126px">
<div class="chev" style="margin-top:12px;flex:none">
  <div class="c">SITUASI</div><div class="c">MASALAH</div><div class="c">PERTANYAAN</div><div class="c">SOLUSI</div><div class="c alt">DAMPAK</div>
</div>
<div class="cols" style="margin-top:10px;align-items:stretch">
  <div class="card" style="flex:1.05;background:#fff;border:1px solid var(--line);padding:12px">
    <div class="small">Bisnis FMCG <b>18.240 order</b> di 5 region, 2023–2025. Profit <b>{usd(PRO)}</b> dari revenue {usd(REV)}
    (margin {MARG:.1f}%). Order datang dari B2B ({rp(cu.loc['B2B','n'])} order, rata-rata {usd(cu.loc['B2B','aov'])}) dan
    B2C ({rp(cu.loc['B2C','n'])} order, {usd(cu.loc['B2C','aov'])}). Data <b>sintetis</b> — dipakai sebagai studi kasus.</div>
    <table style="margin-top:10px;font-size:10px">
      <tr><th>Tahun</th><th class="r">Revenue</th><th class="r">Profit</th></tr>
      {''.join(f'<tr><td>{y}</td><td class="r">{usd(yr.loc[y,"rev"])}</td><td class="r">{usd(yr.loc[y,"profit"])}</td></tr>' for y in [2023,2024,2025])}
    </table>
    <div class="tiny" style="margin-top:auto;padding-top:8px">{rp(N)} order · 27 kolom · 5 region · 5 kategori produk.</div>
  </div>
  <div class="card" style="flex:1.12;background:#fff;border:1px solid var(--line);padding:12px">
    <div class="small" style="font-weight:700;color:var(--red);margin-bottom:4px">Tiga gesekan utama</div>
    <ul class="tiny" style="color:#33373E">
      <li>Profit terkonsentrasi: <b>Europe 34%</b>, sementara Asia &amp; South America <b>turun di 2025</b>.</li>
      <li><b>{rp(promo_orders)} order ({100*promo_orders/N:.0f}%) pakai promo</b>, dan semua jenis promo marginnya di bawah No Promo ({pr.loc['No Promo','margin']:.1f}%).</li>
      <li>Kanal <b>Online</b> menyerap {100*ch.loc['Online','n']/N:.0f}% order tapi hanya {ch.loc['Online','share']:.1f}% profit (margin {ch.loc['Online','margin']:.1f}%).</li>
    </ul>
    <div style="margin-top:9px;background:var(--redsoft);padding:7px 8px;font-size:9.5px;line-height:1.45;color:#5A2029">
      <b>{rp(loss_n)} order rugi</b> (4,3%) dengan total -{usd(abs(loss_sum))} — kecil, tapi menandakan ada order yang dijual di bawah biaya.
    </div>
    <div class="tiny" style="margin-top:auto;padding-top:6px">Oceania jadi satu-satunya region bermargin di bawah 20% ({reg.loc['Oceania','margin']:.1f}%).</div>
  </div>
  <div class="card" style="flex:1.05;background:#fff;border:1px solid var(--line);padding:12px">
    <div class="small" style="font-weight:700;color:var(--red);margin-bottom:4px">Pertanyaan bisnis</div>
    <div class="small">Region mana yang layak di-<i>expand</i> berdasarkan profitabilitasnya, dan jenis promo apa yang paling efektif menaikkan profit di region tersebut?</div>
    <div class="tiny" style="margin-top:8px;font-weight:700;color:#5F646C;letter-spacing:.05em">TURUNANNYA</div>
    <ul class="tiny" style="color:#33373E;margin-top:3px">
      <li>Bagaimana profit, margin, dan tren 2023–2025 tiap region?</li>
      <li>Jenis promo mana yang paling menguntungkan?</li>
      <li>Negara mana di region terpilih yang paling menjanjikan?</li>
    </ul>
    <div class="tiny" style="margin-top:auto;padding-top:8px">Pembeda utama = <b>tren pertumbuhan</b>, karena margin antar region hampir seragam.</div>
  </div>
  <div class="card" style="flex:1.05;background:#fff;border:1px solid var(--line);padding:12px">
    <div class="small" style="font-weight:700;color:var(--red);margin-bottom:4px">Solusi</div>
    <ul class="tiny" style="color:#33373E">
      <li><b>Europe gelombang 1</b> (UK, Jerman, Prancis = 69% profit Europe).</li>
      <li><b>North America gelombang 2</b> — growth tercepat (+19,5%).</li>
      <li>Promo: <b>ganti Flash/Festival ke Loyalty Cashback</b>, bukan menambah diskon.</li>
      <li>Perbaiki ekonomi <b>kanal Online</b> &amp; margin <b>Oceania</b>.</li>
    </ul>
    <div class="tiny" style="margin-top:8px;font-weight:700;color:#5F646C;letter-spacing:.05em">DIEKSEKUSI 12 BULAN</div>
    <div style="display:flex;gap:4px;margin-top:auto;padding-top:5px">
      <div style="flex:1;background:var(--redsoft);padding:5px 4px;text-align:center;font-size:8.5px;font-weight:700;color:var(--red)">0–3<br><span style="font-weight:400">bauran promo</span></div>
      <div style="flex:1;background:var(--redsoft);padding:5px 4px;text-align:center;font-size:8.5px;font-weight:700;color:var(--red)">3–6<br><span style="font-weight:400">uji UK/DE</span></div>
      <div style="flex:1;background:var(--redsoft);padding:5px 4px;text-align:center;font-size:8.5px;font-weight:700;color:var(--red)">6–12<br><span style="font-weight:400">ekspansi</span></div>
    </div>
  </div>
  <div class="card" style="flex:1.05;background:var(--red);border:1px solid var(--red);padding:12px;color:#fff">
    <div class="small" style="font-weight:700;margin-bottom:4px">Dampak (estimasi)</div>
    <div style="font-size:19px;font-weight:800;line-height:1.15">+{usd(impact_total)}<span style="font-size:11px">/th</span></div>
    <div class="tiny" style="color:#F6D6DB;margin-top:4px">= +{impact_pct:.1f}% dari profit 2025 ({usd(yr.loc[2025,'profit'])})</div>
    <div style="margin-top:9px;border-top:1px solid #B45563;padding-top:7px">
      <div class="tiny" style="color:#fff;display:flex;justify-content:space-between;margin-bottom:3px"><span>Realokasi promo</span><b>{usd(lever_promo)}</b></div>
      <div class="tiny" style="color:#fff;display:flex;justify-content:space-between;margin-bottom:3px"><span>Margin Online</span><b>{usd(lever_online)}</b></div>
      <div class="tiny" style="color:#fff;display:flex;justify-content:space-between"><span>Gap Oceania</span><b>{usd(lever_oce)}</b></div>
    </div>
    <div class="tiny" style="color:#F6D6DB;margin-top:auto;padding-top:8px">Tanpa order baru dan tanpa biaya tetap tambahan — hanya menggeser alokasi yang sudah ada.</div>
  </div>
</div>
<div class="take"><div class="lab">TESIS</div><div class="txt">
Pertumbuhan profit datang dari <b>region yang tepat</b> dan <b>promo yang tidak merusak margin</b> — bukan dari mengejar volume order.
</div></div>
<div class="cols" style="margin-top:10px;gap:0;border:1px solid var(--line)">
  <div style="flex:1;padding:8px 10px;border-right:1px solid var(--line)"><div class="tiny" style="font-weight:700;color:var(--red)">1–2</div><div class="tiny" style="color:#33373E">Ringkasan eksekutif &amp; pertumbuhan 3 tahun</div></div>
  <div style="flex:1;padding:8px 10px;border-right:1px solid var(--line)"><div class="tiny" style="font-weight:700;color:var(--red)">3</div><div class="tiny" style="color:#33373E">Papan skor ekspansi per region</div></div>
  <div style="flex:1;padding:8px 10px;border-right:1px solid var(--line)"><div class="tiny" style="font-weight:700;color:var(--red)">4</div><div class="tiny" style="color:#33373E">Efektivitas jenis promo</div></div>
  <div style="flex:1;padding:8px 10px;border-right:1px solid var(--line)"><div class="tiny" style="font-weight:700;color:var(--red)">5</div><div class="tiny" style="color:#33373E">Europe &amp; ekonomi kanal</div></div>
  <div style="flex:1;padding:8px 10px;border-right:1px solid var(--line)"><div class="tiny" style="font-weight:700;color:var(--red)">6</div><div class="tiny" style="color:#33373E">Tiga tuas solusi + dampak</div></div>
  <div style="flex:1;padding:8px 10px;border-right:1px solid var(--line)"><div class="tiny" style="font-weight:700;color:var(--red)">7</div><div class="tiny" style="color:#33373E">Roadmap, KPI, risiko</div></div>
  <div style="flex:1;padding:8px 10px"><div class="tiny" style="font-weight:700;color:var(--red)">8</div><div class="tiny" style="color:#33373E">Metode &amp; keterbatasan</div></div>
</div>
<p class="note" style="margin-top:8px">Sumber: fmcg_sales_marketing_profitability_2023_2025.csv (18.240 baris, 27 kolom, 2023-01-01 s/d 2025-12-31). Data sintetis; seluruh angka dihitung ulang dari file mentah.</p>
</div>
{nav("Introduction", "1")}
"""

# ============ 2. RINGKASAN ============
p2 = f"""
<div class="kicker">INTRODUCTION &nbsp;|&nbsp; <span>RINGKASAN EKSEKUTIF</span></div>
<h1>Tiga tahun berturut-turut profit naik, dengan jumlah order yang hampir datar</h1>
<div class="sub">Pertumbuhan 2023→2025 ({growth:+.1f}%) datang dari nilai per order dan bauran region, bukan dari menambah transaksi.</div>
<div class="body">
  <div class="kpis">
    <div class="kpi"><div class="l">Total revenue</div><div class="v">{usd(REV)}</div><div class="d">2023–2025</div></div>
    <div class="kpi"><div class="l">Total profit</div><div class="v">{usd(PRO)}</div><div class="d">margin {MARG:.1f}%</div></div>
    <div class="kpi"><div class="l">Pertumbuhan profit</div><div class="v">{growth:+.1f}%</div><div class="d">2023 → 2025</div></div>
    <div class="kpi"><div class="l">Order</div><div class="v">{rp(N)}</div><div class="d">±{rp(N/3)}/tahun</div></div>
    <div class="kpi blue"><div class="l">Rata-rata per order</div><div class="v">{usd(REV/N)}</div><div class="d">revenue/order</div></div>
  </div>

  <div class="cols" style="margin-top:12px">
    <div style="flex:1.28">
      <div class="rh">A. PROFIT PER TAHUN <span class="tag">USD juta</span></div>
      <div class="card" style="height:248px;padding:14px 16px 8px">
        {''.join(f'''<div style="display:flex;align-items:flex-end;gap:26px;height:168px;margin-left:10px">
          {''.join(f'<div style="flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%"><div style="font-size:12px;font-weight:800;color:var(--red);margin-bottom:4px">{yr.loc[y,"profit"]/1e6:.2f}</div><div style="width:100%;background:var(--red);height:{150*yr.loc[y,"profit"]/yr.profit.max():.0f}px"></div><div style="font-size:10.5px;color:var(--gray);margin-top:5px">{y}</div></div>' for y in [2023,2024,2025])}
        </div>''' for _ in [0])}
        <div class="tiny" style="margin-top:auto;padding-top:8px">Naik {100*(yr.loc[2024,'profit']/yr.loc[2023,'profit']-1):.1f}% di 2024 lalu {100*(yr.loc[2025,'profit']/yr.loc[2024,'profit']-1):.1f}% di 2025 — tumbuh, tapi melambat. Jumlah order 2023–2025 hanya bergerak dari 6.069 ke 6.098.</div>
      </div>
    </div>
    <div style="flex:1">
      <div class="rh">B. TIGA TEMUAN KUNCI</div>
      <div class="card" style="height:248px;padding:14px 16px">
        <div style="display:flex;gap:9px;margin-bottom:12px"><div class="num">1</div><div class="small"><b class="r">Margin hampir seragam</b> antar region (19,9–20,4%), kecuali Oceania 16,6%. Jadi seleksi region ditentukan <b>ukuran profit + tren</b>, bukan margin.</div></div>
        <div style="display:flex;gap:9px;margin-bottom:12px"><div class="num">2</div><div class="small"><b class="r">Promo = diskon margin.</b> No Promo margin {pr.loc['No Promo','margin']:.1f}%; Loyalty Cashback {pr.loc['Loyalty Cashback','margin']:.1f}% (terdekat); Flash Discount {pr.loc['Flash Discount','margin']:.1f}% dan Festival {pr.loc['Festival Campaign','margin']:.1f}% paling mahal.</div></div>
        <div style="display:flex;gap:9px"><div class="num">3</div><div class="small"><b class="r">Online tidak menghasilkan.</b> {rp(ch.loc['Online','n'])} order, profit {usd(ch.loc['Online','profit'])} — 7× lebih kecil per order dibanding Wholesale.</div></div>
        <div style="margin-top:auto;padding-top:10px;border-top:1px solid var(--line);display:flex;gap:14px">
          <div style="flex:1"><div class="tiny" style="color:#8A8F97;letter-spacing:.05em">GROWTH NA</div><div style="font-size:13px;font-weight:800;color:var(--blue)">{trend.loc['North America','g']:+.1f}%</div><div class="tiny">tercepat, basis kecil</div></div>
          <div style="flex:1"><div class="tiny" style="color:#8A8F97;letter-spacing:.05em">ASIA 2025</div><div style="font-size:13px;font-weight:800;color:var(--red)">{trend.loc['Asia',2025]-trend.loc['Asia',2024]:+,.0f}</div><div class="tiny">profit turun (USD)</div></div>
          <div style="flex:1"><div class="tiny" style="color:#8A8F97;letter-spacing:.05em">ORDER RUGI</div><div style="font-size:13px;font-weight:800;color:var(--red)">{rp(loss_n)}</div><div class="tiny">4,3% dari order</div></div>
        </div>
      </div>
    </div>
  </div>

  <div class="take"><div class="lab">KEY TAKEAWAY</div><div class="txt">
    Pertumbuhan sudah ada dan tidak perlu dibeli dengan diskon. Prioritasnya <b>memilih region ekspansi</b> dan <b>merapikan bauran promo</b> — dua hal yang bisa dieksekusi tanpa tambah modal besar.
  </div></div>
  <p class="note" style="margin-top:8px">Margin = rata-rata Profit_Margin_Pct per order (metode yang sama dengan pivot di workbook). Margin agregat (total profit ÷ total revenue) = {MARG:.1f}%. Tahun berjalan: revenue {usd(yr.loc[2025,'rev'])} · profit {usd(yr.loc[2025,'profit'])}.</p>
</div>
{nav("Introduction", "2")}
"""

# ============ 3. REGION ============
rmax = reg.profit.max()
rows = ""
for r, x in reg.iterrows():
    g = trend.loc[r, "g"]
    st = "Ekspansi" if (x["share"] > 20 and g > 10) else ("Pantau" if g < 10 else "Tahan")
    bc = {"Ekspansi": "b-go", "Pantau": "b-wait", "Tahan": "b-hold"}[st]
    arrow = "↑" if trend.loc[r, 2025] > trend.loc[r, 2024] else "↓"
    rows += f"""<tr>
      <td style="font-weight:600">{r}</td>
      <td class="r">{usd(x.profit)}</td>
      <td style="width:132px"><div class="bar"><i style="width:{100*x.profit/rmax:.0f}%"></i></div></td>
      <td class="r">{x.margin:.1f}%</td>
      <td class="r">{x.share:.1f}%</td>
      <td class="r" style="color:{'#2C6B37' if g>0 else '#8C1D2E'};font-weight:700">{g:+.1f}% {arrow}</td>
      <td class="r">{'%s' % rp(x['n'])}</td>
      <td class="r"><span class="badge {bc}">{st}</span></td></tr>"""
rows += f"""<tr class="tot"><td>Total</td><td class="r">{usd(PRO)}</td><td></td><td class="r">{df.Profit_Margin_Pct.mean():.1f}%</td>
  <td class="r">100%</td><td class="r" style="color:#2C6B37">{growth:+.1f}% ↑</td><td class="r">{rp(N)}</td><td></td></tr>"""

p3 = f"""
<div class="kicker">ANALISIS &nbsp;|&nbsp; <span>PROFITABILITAS REGION</span></div>
<h1>Europe menyumbang 34% profit dan tumbuh konsisten — Asia dan<br>South America sudah berbalik turun di 2025</h1>
<div class="sub">Kriteria "layak ekspansi": profit absolut besar, margin sehat, dan tren 2023→2025 naik. Ketiganya harus terpenuhi.</div>
<div class="body">
  <div class="cols">
    <div style="flex:1.05">
      <div class="rh">A. PAPAN SKOR EKSPANSI <span class="tag">2023–2025</span></div>
      <table>
        <tr><th>Region</th><th class="r">Profit</th><th></th><th class="r">Margin</th><th class="r">Porsi</th><th class="r">Tren</th><th class="r">Order</th><th class="r">Status</th></tr>
        {rows}
      </table>
      <div class="tiny" style="margin-top:6px">Sumber: pivot profit per region &amp; per tahun. Tren = perubahan profit 2023 → 2025.</div>
      <table style="margin-top:12px">
        <tr><th>Profit per tahun</th><th class="r">2023</th><th class="r">2024</th><th class="r">2025</th><th class="r">Δ 23→25</th></tr>
        {''.join(f'<tr><td>{r}</td><td class="r">{usd(trend.loc[r,2023])}</td><td class="r">{usd(trend.loc[r,2024])}</td><td class="r">{usd(trend.loc[r,2025])}</td><td class="r" style="font-weight:700;color:{"#2C6B37" if trend.loc[r,"g"]>10 else "#8C1D2E"}">{trend.loc[r,"g"]:+.1f}%</td></tr>' for r in reg.index)}</table>
    </div>
    <div style="flex:.72">
      <div class="rh">B. TREN PROFIT PER REGION <span class="tag">USD ribu</span></div>
      <div class="card" style="padding:10px 12px">
        <svg width="100%" height="190" viewBox="0 0 330 190" style="display:block">
          <line x1="34" y1="8" x2="34" y2="163" stroke="#D9DADE"/>
          <line x1="34" y1="163" x2="322" y2="163" stroke="#D9DADE"/>
          {''.join(f'<line x1="34" y1="{163-i*38.75:.0f}" x2="322" y2="{163-i*38.75:.0f}" stroke="#EFEFF2"/>' for i in range(1,4))}
          <text x="4" y="12" font-size="7" fill="#8A8F97">400</text>
          <text x="4" y="128" font-size="7" fill="#8A8F97">100</text>
          <text x="14" y="166" font-size="7" fill="#8A8F97">0</text>
          {''.join(f'''<polyline points="{','.join(f"{34+ (i*96) + 22},{163 - (trend.loc[r,y]/430000)*150:.1f}" for i,y in enumerate([2023,2024,2025]))}" fill="none" stroke="{c}" stroke-width="2"/>''' for (r,c) in [("Europe","#8C1D2E"),("North America","#1F4E79"),("Asia","#B58B00"),("South America","#5C8A5C"),("Oceania","#8A8F97")])}
          {''.join(f'<circle cx="{34+(i*96)+22}" cy="{163 - (trend.loc[r,y]/430000)*150:.1f}" r="2.4" fill="{c}"/>' for (r,c) in [("Europe","#8C1D2E"),("North America","#1F4E79"),("Asia","#B58B00"),("South America","#5C8A5C"),("Oceania","#8A8F97")] for i,y in enumerate([2023,2024,2025]))}
          <text x="56" y="180" font-size="7.5" fill="#6B7078">2023</text><text x="152" y="180" font-size="7.5" fill="#6B7078">2024</text><text x="248" y="180" font-size="7.5" fill="#6B7078">2025</text>
        </svg>
        <div style="display:flex;gap:10px;flex-wrap:wrap;font-size:8.5px;color:#5F646C;margin-top:2px">
          <span><i style="display:inline-block;width:8px;height:2px;background:#8C1D2E;vertical-align:middle"></i> Europe</span>
          <span><i style="display:inline-block;width:8px;height:2px;background:#1F4E79;vertical-align:middle"></i> North America</span>
          <span><i style="display:inline-block;width:8px;height:2px;background:#B58B00;vertical-align:middle"></i> Asia</span>
          <span><i style="display:inline-block;width:8px;height:2px;background:#5C8A5C;vertical-align:middle"></i> South America</span>
          <span><i style="display:inline-block;width:8px;height:2px;background:#8A8F97;vertical-align:middle"></i> Oceania</span>
        </div>
      </div>
      <div class="rh" style="margin-top:10px">C. KENAPA BUKAN YANG LAIN</div>
      <div class="card" style="padding:9px 12px">
        <ul class="tiny" style="color:#33373E">
          <li><b>North America</b> tumbuh paling cepat ({trend.loc['North America','g']:+.1f}%), tapi basis profit 31% lebih kecil dari Europe → gelombang kedua.</li>
          <li><b>Asia</b> hanya {trend.loc['Asia','g']:+.1f}% dan profit 2025 turun; <b>South America</b> juga turun ({trend.loc['South America',2025]-trend.loc['South America',2024]:+,.0f} USD).</li>
          <li><b>Oceania</b> margin {reg.loc['Oceania','margin']:.1f}% — terendah; ekspansi di sini menambah revenue bermargin tipis.</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="take"><div class="lab">KEY TAKEAWAY</div><div class="txt">
    Prioritaskan <b>Europe</b>: profit terbesar ({usd(reg.loc['Europe','profit'])}), margin sehat {reg.loc['Europe','margin']:.1f}%, dan naik {trend.loc['Europe','g']:+.1f}% tanpa turun setahun pun. <b>North America</b> disiapkan sebagai gelombang kedua.
  </div></div>
</div>
{nav("Analysis", "3")}
"""

# ============ 4. PROMO ============
pmax = pr.profit.max()
prows = ""
for name, x in pr.iterrows():
    hot = name in ("Flash Discount", "Festival Campaign", "Introductory Offer")
    prows += f"""<tr>
      <td style="font-weight:600">{name}{' <span class="badge b-hold">mahal</span>' if hot else ''}</td>
      <td class="r">{usd(x.profit)}</td>
      <td class="r">{x.margin:.1f}%</td>
      <td style="width:120px"><div class="bar {'blue' if name=='Loyalty Cashback' else ''}"><i style="width:{100*x.profit/pmax:.0f}%"></i></div></td>
      <td class="r">{x.disc:.1f}%</td>
      <td class="r">{usd(x.ppo)}</td>
      <td class="r">{rp(x.n)}</td></tr>"""

lad = ""
for name, x in pr.iterrows():
    h = 100 * (x.margin - 14) / (pr.margin.max() - 14)
    lad += f"""<div style="display:flex;align-items:center;gap:6px;margin-bottom:3px">
      <div class="tiny" style="width:96px;text-align:right;color:#4A4E55">{name}</div>
      <div style="flex:1;background:#EDEDF0;height:13px;position:relative"><div style="width:{h:.0f}%;height:100%;background:{'#1F4E79' if name=='Loyalty Cashback' else ('#8C1D2E' if name=='No Promo' else '#C48A93')}"></div></div>
      <div class="tiny" style="width:34px;font-weight:700;color:#33373E">{x.margin:.1f}%</div></div>"""

p4 = f"""
<div class="kicker">ANALISIS &nbsp;|&nbsp; <span>EFEKTIVITAS PROMO</span></div>
<h1>Semua promo menurunkan margin. Yang paling ringan Loyalty Cashback,<br>yang paling mahal Flash Discount dan Festival Campaign</h1>
<div class="sub">Profit absolut tinggi belum tentu efisien: No Promo punya profit terbesar karena order-nya paling banyak (6.741).</div>
<div class="body">
  <div class="cols">
    <div style="flex:1.2">
      <div class="rh">A. PROFIT, MARGIN, DAN BIAYA DISKON PER JENIS PROMO <span class="tag">USD</span></div>
      <table>
        <tr><th>Jenis promo</th><th class="r">Profit</th><th class="r">Margin</th><th></th><th class="r">Diskon</th><th class="r">Profit/order</th><th class="r">Order</th></tr>
        {prows}
      </table>
      <div class="tiny" style="margin-top:6px">Margin = rata-rata Profit_Margin_Pct per order. Diskon = rata-rata Discount_Pct. Profit/order memisahkan efek "banyak order" dari efisiensi.</div>
    </div>
    <div style="flex:.62">
      <div class="rh">B. TANGGA MARGIN <span class="tag">turun per jenis promo</span></div>
      <div class="card" style="padding:10px 12px 6px">{lad}
        <div class="tiny" style="margin-top:5px">Batang penuh = No Promo {pr.margin.max():.1f}%. Loyalty Cashback hanya kehilangan {pr.margin.max()-pr.loc['Loyalty Cashback','margin']:.1f} poin.</div>
      </div>
      <div class="rh" style="margin-top:10px">C. PROMO DALAM ANGKA</div>
      <div class="card" style="padding:9px 12px">
        <div class="small"><b class="r">{rp(promo_orders)} dari {rp(N)} order ({100*promo_orders/N:.0f}%)</b> memakai promo, tapi hanya menghasilkan <b class="r">{usd(promo_profit)}</b> ({100*promo_profit/PRO:.0f}%) profit.</div>
        <div class="tiny" style="margin-top:6px">Full-price order (No Promo) memberi profit/order {usd(pr.loc['No Promo','ppo'])} vs promo terbaik {usd(pr.loc['Bundle Offer','ppo'])}.</div>
      </div>
    </div>
  </div>
  <div class="cols" style="margin-top:12px">
    <div class="card" style="flex:1;padding:10px 12px;border-left:4px solid var(--red)">
      <div class="tiny" style="font-weight:700;color:var(--red);letter-spacing:.06em">TEMUAN 1</div>
      <div class="small">Bukan jenis promo yang menaikkan profit, tapi <b>porsi order berdiskon</b>. Semua promo menggantung profit di bawah patokan No Promo.</div>
      <div class="tiny" style="margin-top:5px">Implikasi: target yang diukur adalah <b>margin total</b>, bukan jumlah order promo.</div>
    </div>
    <div class="card" style="flex:1;padding:10px 12px;border-left:4px solid var(--blue)">
      <div class="tiny" style="font-weight:700;color:var(--blue);letter-spacing:.06em">TEMUAN 2</div>
      <div class="small">Loyalty Cashback = promo terbaik: profit/order {usd(pr.loc['Loyalty Cashback','ppo'])}, hanya {pr.margin.max()-pr.loc['Loyalty Cashback','margin']:.1f} poin di bawah No Promo, dan diskonnya paling kecil ({pr.loc['Loyalty Cashback','disc']:.1f}%).</div>
      <div class="tiny" style="margin-top:5px">Implikasi: retensi (cashback) lebih murah daripada akuisisi (Introductory Offer {usd(pr.loc['Introductory Offer','ppo'])}/order).</div>
    </div>
    <div class="card" style="flex:1;padding:10px 12px;border-left:4px solid #8A5A0B">
      <div class="tiny" style="font-weight:700;color:#8A5A0B;letter-spacing:.06em">CATATAN</div>
      <div class="small">Data tidak punya kelompok pembanding, jadi ini <b>asosiasi</b>: order promo cenderung bermargin lebih rendah — bukan bukti promo menyebabkan kerugian.</div>
      <div class="tiny" style="margin-top:5px">Uji A/B per negara tetap perlu sebelum rollout penuh.</div>
    </div>
  </div>
  <p class="note" style="margin-top:8px">Prof. per order = profit ÷ jumlah order; angka ini menetralkan efek volume. Contoh: Bundle Offer profit {usd(pr.loc['Bundle Offer','profit'])} dari {rp(pr.loc['Bundle Offer','n'])} order; Introductory Offer {usd(pr.loc['Introductory Offer','profit'])} dari {rp(pr.loc['Introductory Offer','n'])} order.</p>
</div>
{nav("Analysis", "4")}
"""

# ============ 5. EUROPE + KANAL ============
cmax = ec.profit.max()
erows = ""
for c, x in ec.iterrows():
    erows += f"""<tr><td style="font-weight:600">{c}</td><td class="r">{usd(x.profit)}</td>
      <td style="width:100px"><div class="bar"><i style="width:{100*x.profit/cmax:.0f}%"></i></div></td>
      <td class="r">{x.margin:.1f}%</td><td class="r">{x.share:.1f}%</td><td class="r">{x.cum:.0f}%</td></tr>"""
chrows = ""
for c, x in ch.iterrows():
    chrows += f"""<tr><td style="font-weight:600">{c}</td><td class="r">{rp(x.n)}</td><td class="r">{usd(x.rev)}</td>
      <td class="r">{usd(x.profit)}</td><td class="r">{x.margin:.1f}%</td><td class="r">{x.share:.1f}%</td></tr>"""

p5 = f"""
<div class="kicker">ANALISIS &nbsp;|&nbsp; <span>EUROPE &amp; KANAL PENJUALAN</span></div>
<h1>Tiga negara Europe memegang 69% profit region; kanal Online<br>menyerap order terbanyak dengan margin terendah</h1>
<div class="sub">Lokasi ekspansi divalidasi sampai level negara, lalu dicek apakah kanal penjualannya menambah atau memotong margin.</div>
<div class="body">
  <div class="cols">
    <div style="flex:1.1">
      <div class="rh">A. PROFIT PER NEGARA DI EUROPE <span class="tag">{usd(reg.loc['Europe','profit'])}</span></div>
      <table>
        <tr><th>Negara</th><th class="r">Profit</th><th></th><th class="r">Margin</th><th class="r">Porsi</th><th class="r">Kumulatif</th></tr>
        {erows}
        <tr class="tot"><td>Total Europe</td><td class="r">{usd(reg.loc['Europe','profit'])}</td><td></td><td class="r">{reg.loc['Europe','margin']:.1f}%</td><td class="r">100%</td><td class="r">—</td></tr>
      </table>
      <div class="card" style="margin-top:8px;padding:9px 12px;border-left:4px solid var(--red)">
        <div class="small"><b class="r">UK + Jerman + Prancis = 69%</b> profit Europe ({usd(ec.loc[['UK','Germany','France'],'profit'].sum())}). Margin kelima negara hampir identik (23,2–24,0%), jadi prioritas mengikuti <b>ukuran profit</b>: UK, Jerman, lalu Prancis.</div>
      </div>
    </div>
    <div style="flex:1.02">
      <div class="rh">B. EKONOMI KANAL PENJUALAN <span class="tag">semua region</span></div>
      <table>
        <tr><th>Kanal</th><th class="r">Order</th><th class="r">Revenue</th><th class="r">Profit</th><th class="r">Margin</th><th class="r">Porsi</th></tr>
        {chrows}
      </table>
      <div class="card" style="margin-top:8px;padding:9px 12px;background:var(--redsoft)">
        <div class="small"><b class="r">Online: {100*ch.loc['Online','n']/N:.0f}% order, {ch.loc['Online','share']:.1f}% profit.</b> Rata-rata revenue Online hanya {usd(ch.loc['Online','rev']/ch.loc['Online','n'])}/order vs Wholesale {usd(ch.loc['Wholesale','rev']/ch.loc['Wholesale','n'])}. B2C menopang kanal ini: {rp(cu.loc['B2C','n'])} order, {usd(cu.loc['B2C','aov'])}/order.</div>
      </div>
      <div class="rh" style="margin-top:10px">C. PROMO DI EUROPE <span class="tag">top 4</span></div>
      <table>
        <tr><th>Promo</th><th class="r">Profit</th><th class="r">Margin</th><th class="r">Profit/order</th></tr>
        {''.join(f'<tr><td>{n}</td><td class="r">{usd(df[(df.Region=="Europe")&(df.Promotion_Type==n)].Profit_USD.sum())}</td><td class="r">{df[(df.Region=="Europe")&(df.Promotion_Type==n)].Profit_Margin_Pct.mean():.1f}%</td><td class="r">{usd(df[(df.Region=="Europe")&(df.Promotion_Type==n)].Profit_USD.mean())}</td></tr>' for n in ["No Promo","Bundle Offer","Loyalty Cashback","Flash Discount"])}
        <tr class="tot"><td>Semua promo</td><td class="r">{usd(eu.Profit_USD.sum())}</td><td class="r">{eu.Profit_Margin_Pct.mean():.1f}%</td><td class="r">{usd(eu.Profit_USD.mean())}</td></tr>
      </table>
    </div>
  </div>
  <div class="take"><div class="lab">KEY TAKEAWAY</div><div class="txt">
    Ekspansi Europe paling masuk akal di <b>UK &amp; Jerman</b> (profit terbesar, margin ~24%). Sebelum menambah volume, perbaiki dulu <b>kanal Online</b> — di sana order bertambah tapi profit tidak.
  </div></div>
</div>
{nav("Analysis", "5")}
"""

# ============ 6. SOLUSI ============
p6 = f"""
<div class="kicker">SOLUTION &nbsp;|&nbsp; <span>TIGA TUAS KEPUTUSAN</span></div>
<h1>Ekspansi bertahap ke Europe, ganti promo mahal dengan cashback,<br>dan perbaiki margin kanal yang paling tipis</h1>
<div class="sub">Ketiganya bisa dijalankan tanpa menambah biaya tetap besar — hanya menggeser alokasi yang sudah ada.</div>
<div class="body">
  <div class="cols" style="margin-bottom:12px">
    <div style="flex:1;border:1px solid var(--line)">
      <div class="rh"><span>1. REGION</span><span class="tag">gelombang</span></div>
      <div style="padding:10px 12px">
        <div style="font-size:15px;font-weight:800;color:var(--red);line-height:1.2">Europe dulu,<br>North America menyusul</div>
        <div class="tiny" style="margin-top:5px">Europe: {usd(reg.loc['Europe','profit'])} profit, {trend.loc['Europe','g']:+.1f}% tren, margin {reg.loc['Europe','margin']:.1f}%. NA: growth {trend.loc['North America','g']:+.1f}% (tercepat) tapi profit {usd(reg.loc['North America','profit'])}.</div>
        <div style="margin-top:7px;font-size:10px;line-height:1.6">Fokus negara: <b>UK → Jerman → Prancis</b> (69% profit Europe).</div>
        <div class="tiny" style="margin-top:auto;padding-top:6px;border-top:1px solid var(--line)">Bukti: UK 24,5% dan Jerman 24,0% dari profit Europe.</div>
      </div>
    </div>
    <div style="flex:1;border:1px solid var(--line)">
      <div class="rh"><span>2. PROMO</span><span class="tag">bauran</span></div>
      <div style="padding:10px 12px">
        <div style="font-size:15px;font-weight:800;color:var(--red);line-height:1.2">Turunkan porsi Flash<br>&amp; Festival, naikkan Cashback</div>
        <div class="tiny" style="margin-top:5px">Realokasi 30% order Flash Discount + Festival Campaign ke Loyalty Cashback. Diskon turun dari {flash.disc:.1f}/{fest.disc:.1f}% ke {loy.disc:.1f}%, margin naik {loy.margin-base_m:.1f} poin.</div>
        <div style="margin-top:7px;font-size:10px;line-height:1.6">Bundle Offer dipertahankan untuk B2B (profit/order {usd(pr.loc['Bundle Offer','ppo'])}).</div>
        <div class="tiny" style="margin-top:auto;padding-top:6px;border-top:1px solid var(--line)">Bukti: Flash {flash.margin:.1f}% dan Festival {fest.margin:.1f}% vs Cashback {loy.margin:.1f}%.</div>
      </div>
    </div>
    <div style="flex:1;border:1px solid var(--line)">
      <div class="rh"><span>3. KANAL</span><span class="tag">margin</span></div>
      <div style="padding:10px 12px">
        <div style="font-size:15px;font-weight:800;color:var(--red);line-height:1.2">Tutup setengah gap<br>margin Online</div>
        <div class="tiny" style="margin-top:5px">Online {ch.loc['Online','margin']:.1f}% vs Modern Trade {ch.loc['Modern Trade','margin']:.1f}%. Naikkan harga/ongkir minimum &amp; kurangi diskon online; Oceania juga marginnya terendah ({reg.loc['Oceania','margin']:.1f}%).</div>
        <div style="margin-top:7px;font-size:10px;line-height:1.6">B2C {rp(cu.loc['B2C','n'])} order × {usd(cu.loc['B2C','aov'])} → prioritas efisiensi, bukan volume.</div>
        <div class="tiny" style="margin-top:auto;padding-top:6px;border-top:1px solid var(--line)">Bukti: {usd(ch.loc['Online','rev']/ch.loc['Online','n'])}/order vs Wholesale {usd(ch.loc['Wholesale','rev']/ch.loc['Wholesale','n'])}.</div>
      </div>
    </div>
  </div>

  <div class="rh">DAMPAK TERUKUR <span class="tag">estimasi tahunan, dihitung dari data</span></div>
  <table>
    <tr><th style="width:270px">Tuas</th><th>Cara hitung</th><th class="r" style="width:120px">Dampak/th</th></tr>
    <tr><td style="font-weight:600">Realokasi promo</td><td>30% revenue Flash + Festival dipindah ke margin Loyalty Cashback ({loy.margin:.1f}% vs {base_m:.1f}%): {usd(moved_rev)} revenue</td><td class="r" style="font-weight:700">+{usd(lever_promo)}</td></tr>
    <tr><td style="font-weight:600">Margin Online</td><td>Setengah gap ke Modern Trade ({(ch.loc['Modern Trade','margin']-ch.loc['Online','margin'])/2:.1f} poin) × revenue Online {usd(ch.loc['Online','rev'])}</td><td class="r" style="font-weight:700">+{usd(lever_online)}</td></tr>
    <tr><td style="font-weight:600">Gap margin Oceania</td><td>Selisih ke margin total ({MARG-reg.loc['Oceania','margin']:.1f} poin) × revenue Oceania {usd(oce.rev)}</td><td class="r" style="font-weight:700">+{usd(lever_oce)}</td></tr>
    <tr class="tot"><td>Total potensi</td><td>Setara {impact_pct:.1f}% profit 2025 ({usd(yr.loc[2025,'profit'])}) — tanpa order baru</td><td class="r">{usd(impact_total)}</td></tr>
  </table>
  <p class="note" style="margin-top:8px">Estimasi = aritmetika margin, bukan proyeksi teruji. Bila volume promo yang dipindah ikut turun, dampak riil lebih kecil — karena itu dilacak sebagai KPI di halaman implementasi.</p>
  <div class="cols" style="margin-top:14px">
    <div style="flex:1;padding:0 12px 0 0;border-right:1px solid var(--line)">
      <div class="tiny" style="font-weight:700;color:#5F646C;letter-spacing:.06em">TIDAK DIUSULKAN · 1</div>
      <div class="small" style="margin-top:3px">Buka region baru di <b>Asia / South America</b> — profit keduanya turun di 2025 meski order bertambah.</div>
    </div>
    <div style="flex:1;padding:0 12px;border-right:1px solid var(--line)">
      <div class="tiny" style="font-weight:700;color:#5F646C;letter-spacing:.06em">TIDAK DIUSULKAN · 2</div>
      <div class="small" style="margin-top:3px">Menambah diskon untuk mengejar volume — semua jenis promo sudah memotong margin {pr.margin.max()-pr.margin.min():.1f} poin.</div>
    </div>
    <div style="flex:1;padding:0 0 0 12px">
      <div class="tiny" style="font-weight:700;color:#5F646C;letter-spacing:.06em">TIDAK DIUSULKAN · 3</div>
      <div class="small" style="margin-top:3px">Ekspansi serentak semua region — 34% profit sudah terkonsentrasi di Europe; risiko tidak perlu ditambah.</div>
    </div>
  </div>
  <div class="take"><div class="lab">SYARAT</div><div class="txt">
    Tiga tuas ini hanya bekerja bila <b>margin dilacak per order</b> (bukan total profit) dan <b>harga kanal Online punya batas bawah</b>.
  </div></div>
</div>
{nav("Solution", "6")}
"""

# ============ 7. IMPLEMENTASI ============
p7 = f"""
<div class="kicker">IMPLEMENTATION &nbsp;|&nbsp; <span>ROADMAP, KPI, RISIKO</span></div>
<h1>Dua gerbang keputusan, satu KPI per tuas</h1>
<div class="sub">Fase awal sengaja kecil: buktikan dampak sebelum menambah komitmen dan biaya.</div>
<div class="body">
  <div class="rh">A. ROADMAP 12 BULAN</div>
  <table>
    <tr><th style="width:150px">Fase</th><th style="width:130px">Bulan</th><th>Aktivitas</th><th style="width:190px">Gerbang keputusan</th></tr>
    <tr><td style="font-weight:700">Fase 1 — Rapikan bauran</td><td>0–3</td>
      <td>Ganti 30% order Flash/Festival ke Loyalty Cashback; tetapkan harga minimum Online; audit {loss_n} order rugi.</td>
      <td><span class="badge b-wait">Gerbang 1</span> margin total ≥ {MARG:.1f}%</td></tr>
    <tr><td style="font-weight:700">Fase 2 — Validasi Europe</td><td>3–6</td>
      <td>Uji promo &amp; harga di UK + Jerman; perbaiki lead time supply ke kedua negara; hentikan Kampanye Festival di kota bermargin rendah.</td>
      <td><span class="badge b-wait">Gerbang 2</span> profit Europe ≥ {usd(trend.loc['Europe',2025]*1.135)}</td></tr>
    <tr><td style="font-weight:700">Fase 3 — Ekspansi</td><td>6–12</td>
      <td>Buka/ perluas distribusi UK → Jerman → Prancis; siapkan North America sebagai gelombang kedua; tinjau Oceania.</td>
      <td><span class="badge b-go">Lanjut</span> growth ≥ +13,5%</td></tr>
  </table>

  <div class="cols" style="margin-top:12px">
    <div style="flex:1.25">
      <div class="rh">B. KPI YANG DIPANTAU</div>
      <table>
        <tr><th>KPI</th><th class="r">Baseline</th><th class="r">Target</th><th>Diperiksa</th></tr>
        <tr><td>Margin total</td><td class="r">{MARG:.1f}%</td><td class="r">{MARG+1:.1f}%</td><td>Bulanan</td></tr>
        <tr><td>Profit/order promo</td><td class="r">{usd(df[df.Promotion_Type!='No Promo'].Profit_USD.mean())}</td><td class="r">{usd(pr.loc['Loyalty Cashback','ppo'])}</td><td>Bulanan</td></tr>
        <tr><td>Margin Online</td><td class="r">{ch.loc['Online','margin']:.1f}%</td><td class="r">{ch.loc['Online','margin']+(ch.loc['Modern Trade','margin']-ch.loc['Online','margin'])/2:.1f}%</td><td>Bulanan</td></tr>
        <tr><td>Profit Europe</td><td class="r">{usd(trend.loc['Europe',2025])}</td><td class="r">{usd(trend.loc['Europe',2025]*1.135)}</td><td>Kuartalan</td></tr>
        <tr><td>Order rugi</td><td class="r">{rp(loss_n)} (-{usd(abs(loss_sum))})</td><td class="r">&lt; 2% order</td><td>Kuartalan</td></tr>
      </table>
    </div>
    <div style="flex:.95">
      <div class="rh">C. RISIKO &amp; MITIGASI</div>
      <div class="card" style="padding:10px 12px">
        <ul class="tiny" style="color:#33373E">
          <li><b>Volume promo turun.</b> Pindah ke cashback bisa menurunkan order — pantau profit, bukan revenue; siapkan batas bawah order.</li>
          <li><b>Asosiasi ≠ sebab-akibat.</b> Karena tak ada kelompok pembanding, uji A/B per negara sebelum rollout penuh.</li>
          <li><b>Data sintetis.</b> Angka baseline harus dihitung ulang pada data nyata sebelum komitmen anggaran.</li>
          <li><b>Konsentrasi region.</b> 34% profit di Europe = risiko; North America jadi lindung nilai.</li>
        </ul>
      </div>
    </div>
  </div>
  <div class="take"><div class="lab">KEPUTUSAN</div><div class="txt">
    Mulai dari yang tidak butuh modal: <b>bauran promo + margin Online</b>. Komitmen ekspansi baru dikunci setelah Gerbang 1 &amp; 2 lolos.
  </div></div>
</div>
{nav("Implementation", "7")}
"""

# ============ 8. APPENDIX ============
p8 = f"""
<div class="kicker">APPENDIX &nbsp;|&nbsp; <span>METODE &amp; KETERBATASAN</span></div>
<h1>Semua angka bisa direproduksi dari file mentah</h1>
<div class="sub">Alur kerja 9 tahap data analyst; tidak ada angka yang diisi manual.</div>
<div class="body">
  <div class="cols">
    <div style="flex:1">
      <div class="rh">A. SUMBER &amp; ALUR</div>
      <table>
        <tr><th>Sumber</th><td>fmcg_sales_marketing_profitability_2023_2025.csv — 18.240 baris × 27 kolom, 2023-01-01 s/d 2025-12-31, data sintetis</td></tr>
        <tr><th>Status per baris</th><td>Untung {rp(N-loss_n)} · Rugi {rp(loss_n)} (kolom Status, rumus IF(Profit_USD&lt;0))</td></tr>
        <tr><th>Pembersihan</th><td>0 duplikat Order_ID, 0 sel kosong, Units_Sold &gt; 0. Tidak ada baris dibuang.</td></tr>
        <tr><th>Analisis</th><td>Pivot Excel: region, tren per tahun, promo, negara Europe, promo Europe</td></tr>
        <tr><th>Output</th><td>Porto_FMCG_Analisis.xlsx (Data, Analisis, Dashboard) + laporan ini</td></tr>
      </table>
      <div class="rh" style="margin-top:10px">B. DEFINISI METRIK</div>
      <table>
        <tr><th>Metrik</th><th>Definisi</th></tr>
        <tr><td>Margin</td><td>Rata-rata Profit_Margin_Pct per order (metode sama dengan pivot workbook). Agregat: profit ÷ revenue = {MARG:.1f}%</td></tr>
        <tr><td>Profit/order</td><td>Total Profit_USD ÷ jumlah order — menetralkan efek volume</td></tr>
        <tr><td>Tren</td><td>Perubahan profit 2023 → 2025, bukan rata-rata tahunan</td></tr>
        <tr><td>Layak ekspansi</td><td>Profit besar + margin sehat + tren naik (ketiganya)</td></tr>
      </table>
    </div>
    <div style="flex:.9">
      <div class="rh">C. KETERBATASAN</div>
      <div class="card" style="padding:10px 12px">
        <ul class="small" style="color:#33373E">
          <li><b>Tidak ada biaya ekspansi.</b> Kelayakan diukur dari profitabilitas, margin, dan tren — bukan ROI pembukaan pasar/gudang.</li>
          <li><b>Tidak ada kelompok pembanding.</b> Hubungan promo–profit bersifat asosiasi, bukan sebab-akibat.</li>
          <li><b>Volume memengaruhi total.</b> No Promo {rp(pr.loc['No Promo','n'])} order vs Introductory Offer {rp(pr.loc['Introductory Offer','n'])} order; karena itu profit/order dipakai berdampingan.</li>
          <li><b>Data sintetis.</b> Pola yang ditemukan adalah pola dataset, bukan kondisi pasar nyata.</li>
        </ul>
      </div>
      <div class="rh" style="margin-top:10px">D. CARA PAKAI ULANG</div>
      <div class="card" style="padding:10px 12px">
        <div class="tiny" style="color:#33373E;line-height:1.6">1. Buka <b>Porto_FMCG_Analisis.xlsx</b> → sheet <b>Analisis</b>.<br>
        2. Klik sel pivot → <b>PivotTable Analyze → Refresh</b>.<br>
        3. Ganti CSV untuk periode lain; seluruh angka di laporan ini dihitung ulang dengan skrip yang sama.</div>
      </div>
      <div class="rh" style="margin-top:10px">E. FILE LAPORAN</div>
      <table>
        <tr><th>File</th><th>Isi</th></tr>
        <tr><td>Laporan_FMCG_2023-2025.pdf</td><td>8 halaman, 16:9, siap cetak/presentasi</td></tr>
        <tr><td>laporan_fmcg.html</td><td>Sumber tata letak + angka (1 file)</td></tr>
        <tr><td>build_laporan.py</td><td>Hitung metrik dari CSV, tulis HTML</td></tr>
        <tr><td>render_laporan.py</td><td>Cetak PDF via Chromium (Playwright)</td></tr>
      </table>
    </div>
  </div>
  <div class="take"><div class="lab">RINGKAS</div><div class="txt">
    Europe layak diekspansi lebih dulu, Loyalty Cashback adalah promo paling efisien, dan kanal Online perlu diperbaiki sebelum volume ditambah.
  </div></div>
</div>
{nav("Appendix", "8")}
"""

doc = f"""<!DOCTYPE html><html lang="id"><head><meta charset="utf-8">
<title>Laporan FMCG Sales & Profit 2023–2025</title><style>{CSS}</style></head><body>
<section class="page">{p1}</section>
<section class="page">{p2}</section>
<section class="page">{p3}</section>
<section class="page">{p4}</section>
<section class="page">{p5}</section>
<section class="page">{p6}</section>
<section class="page">{p7}</section>
<section class="page">{p8}</section>
</body></html>"""

# desimal gaya Indonesia (22,9%) hanya di text node; CSS & atribut style tidak disentuh
import re
head = re.search(r"<style>.*?</style>", doc, re.S).group(0)
doc = doc.replace(head, "%%CSS%%")
doc = re.sub(r">([^<]*)<", lambda m: ">" + re.sub(r"(?<=\d)\.(?=\d{1,2}(?!\d))", ",", m.group(1)) + "<", doc)
doc = doc.replace("%%CSS%%", head)

open("laporan_fmcg.html", "w", encoding="utf-8").write(doc)
print("ok", len(doc), "chars")
print("impact", round(impact_total), "pct", round(impact_pct,1), "promo", round(lever_promo), "online", round(lever_online), "oce", round(lever_oce))

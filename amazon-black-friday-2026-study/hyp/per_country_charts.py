"""Single-country versions of the faceted charts, for the tabbed figures in the article."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect()
OUT = os.path.join(CHARTS, "by_country"); os.makedirs(OUT, exist_ok=True)
def fix_d(df): df["d"] = pd.to_datetime(df.d).dt.date; return df
def save_c(fig, name, m):
    fig.tight_layout(); p = os.path.join(OUT, f"{name}_{m.replace('.', '_')}.png"); fig.savefig(p, bbox_inches="tight", dpi=150); plt.close(fig)
def dates(ax, days=(5, 12, 19, 27)):
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=list(days))); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d"))

# 1. daily price step + share on sale (two panels stacked)
daily = fix_d(con.execute("""SELECT m, d, median(r) idx, avg((r<=0.95)::INT) cut5, avg((r>=1.02)::INT) up2, quantile_cont(r,0.25) q25, quantile_cont(r,0.75) q75 FROM rel WHERE d >= DATE '2026-11-05' GROUP BY 1,2 ORDER BY 1,2""").df())
for m in MKTS:
    g = daily[daily.m == m]; x = pd.to_datetime(g.d); s, e = EVENT[m]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True, gridspec_kw={"height_ratios": [1.1, 1]})
    a1.fill_between(x, g.q25 * 100, g.q75 * 100, color=C["blue"], alpha=0.12, lw=0); a1.plot(x, g.idx * 100, color=C["blue"], lw=2.5)
    for ax in (a1, a2):
        ax.axvspan(pd.Timestamp(s) - pd.Timedelta(hours=12), pd.Timestamp(e) + pd.Timedelta(hours=12), color=C["grey"], alpha=0.25, lw=0)
        ax.axvline(pd.Timestamp(BF_DAY), color=C["orange"], lw=1.4, ls="--")
    a1.set_ylim(80, 104); a1.set_ylabel("median price index (pre-event = 100)"); a1.set_title(f"{MKT_LABEL[m]}: the price step", loc="left")
    a2.plot(x, g.cut5 * 100, color=C["blue"], lw=2.5, label="on sale (>=5% below own pre-event price)"); a2.plot(x, g.up2 * 100, color=C["red"], lw=2, label="dearer (>=2% above)")
    a2.set_ylim(0, 70); a2.set_ylabel("% of panel"); a2.legend(loc="upper left", fontsize=8); dates(a2)
    a2.text(pd.Timestamp(BF_DAY) + pd.Timedelta(hours=6), 66, "Black Friday", fontsize=8, color=C["orange"])
    save_c(fig, "step", m)

# 2. intraday
OFF = {"com": -5, "ca": -5, "co.uk": 0, "ie": 0, "de": 1, "fr": 1, "es": 1, "it": 1, "pl": 1, "se": 1, "co.jp": 9, "com.au": 11}
j3 = con.execute("SELECT marketplace m, asin, ts_utc, price_value p FROM observation WHERE job='J3' AND status='ok' AND price_value IS NOT NULL").df()
j3["ts_utc"] = pd.to_datetime(j3.ts_utc, utc=True); j3["local"] = j3.ts_utc + pd.to_timedelta(j3.m.map(OFF), unit="h"); j3["ld"] = j3.local.dt.date; j3["lh2"] = (j3.local.dt.hour // 2) * 2
DAYS = {dt.date(2026, 11, 10): ("Nov 10 (ordinary Tuesday)", C["grey"]), dt.date(2026, 11, 27): ("Black Friday", C["blue"]), dt.date(2026, 11, 30): ("Cyber Monday", C["orange"])}
for m in MKTS:
    fig, ax = plt.subplots(figsize=(10, 5))
    for day, (lab, c) in DAYS.items():
        g = j3[(j3.m == m) & (j3.ld == day)]
        if g.empty: continue
        first = g.sort_values("local").groupby("asin").p.first(); gg = g.join(first.rename("p0"), on="asin"); gg["diff"] = abs(gg.p / gg.p0 - 1) > 0.005
        s = gg.groupby("lh2")["diff"].mean(); ax.plot(s.index, s.values * 100, color=c, lw=2.5, marker="o", ms=4, label=lab)
    ax.set_ylim(0, 70); ax.set_xticks(range(0, 24, 2)); ax.set_xlabel("local hour"); ax.set_ylabel("% of tracked products whose price moved since 00-02h"); ax.legend(loc="upper left", fontsize=9)
    ax.set_title(f"{MKT_LABEL[m]}: does anything happen during the day?", loc="left"); save_c(fig, "intraday", m)

# 3. early deals vs bestsellers
idx = fix_d(con.execute("SELECT m, d, stratum s, avg((r<=0.95)::INT) on_sale FROM rel WHERE stratum IN ('early_deal','bestseller') GROUP BY 1,2,3 ORDER BY 1,2").df())
for m in MKTS:
    fig, ax = plt.subplots(figsize=(10, 5))
    for s, c, lab in [("early_deal", C["orange"], "products on a deal in early November"), ("bestseller", C["blue"], "bestsellers")]:
        g = idx[(idx.m == m) & (idx.s == s)]; ax.plot(pd.to_datetime(g.d), g.on_sale * 100, color=c, lw=2.5, label=lab)
    ax.axvline(pd.Timestamp(BF_DAY), color=C["grey"], lw=1.2, ls="--"); ax.set_ylim(0, 100); ax.set_ylabel("% of products >=5% below own Nov 5-18 median"); ax.legend(loc="upper center", fontsize=9); dates(ax, (1, 8, 15, 22, 29))
    ax.set_title(f"{MKT_LABEL[m]}: early-November deals, cut, raised, cut again", loc="left"); save_c(fig, "early", m)

# 4. new deals per day
first = fix_d(con.execute("WITH f AS (SELECT marketplace m, deal_id, min(ts_utc)::DATE d0 FROM deal GROUP BY 1,2) SELECT m, d0 d, count(*) n FROM f GROUP BY 1,2 ORDER BY 1,2").df())
for m in MKTS:
    g = first[(first.m == m) & (first.d >= BASE_START)]
    fig, ax = plt.subplots(figsize=(10, 5)); ax.bar(pd.to_datetime(g.d), g.n, color=C["blue"], width=0.8); ax.axvline(pd.Timestamp(BF_DAY), color=C["orange"], lw=1.4, ls="--")
    ax.set_ylabel("deals seen for the first time that day"); dates(ax); ax.set_title(f"{MKT_LABEL[m]}: new deals per day", loc="left"); save_c(fig, "newdeals", m)
print(len(os.listdir(OUT)), "files")

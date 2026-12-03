"""Group G: H28 autocomplete, H29 seller countries."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect()
for h in ["H28", "H29"]: reset_verdicts(h)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)
print(con.execute("SELECT marketplace, prefix, count(*) n, count(DISTINCT ts_utc::DATE) ndays FROM autocomplete GROUP BY 1,2 ORDER BY 1,2").df().to_string())
print(con.execute("SELECT marketplace, suggestion, count(*) FROM autocomplete WHERE ts_utc::DATE = DATE '2026-11-27' AND rank<=3 GROUP BY 1,2 ORDER BY 1,3 DESC").df().head(40).to_string())
ac = con.execute("""
SELECT marketplace m, ts_utc::DATE d, prefix, avg((suggestion ILIKE '%black friday%' OR suggestion ILIKE '%ブラックフライデー%' OR suggestion ILIKE '%cyber monday%' OR suggestion ILIKE '%サイバーマンデー%')::INT) bf_share, count(*) n
FROM autocomplete GROUP BY 1,2,3 ORDER BY 1,2,3""").df()
ac["d"] = pd.to_datetime(ac.d).dt.date
pv = ac.groupby(["m", "d"]).bf_share.mean().unstack("m").reindex(columns=MKTS)
print(pv.round(2).to_string())
for m in MKTS:
    verdict("H28", "Autocomplete fills with Black Friday a week before", m, None, None, "n/a",
            "probe prefixes were all 'black friday <letter>', so every suggestion mentions it by construction; the data answers 'what do shoppers pair with Black Friday' instead (see h28 suggestions table)")
# H29 sellers
print(con.execute("SELECT marketplace, status, count(*), count(DISTINCT seller_id) FROM seller GROUP BY 1,2 ORDER BY 1,2").df().to_string())
sc = con.execute("""
SELECT marketplace m, coalesce(country,'?') c, count(*) n FROM seller WHERE status='ok' GROUP BY 1,2""").df()
tot = sc.groupby("m").n.sum(); sc["share"] = sc.n / sc.m.map(tot)
top = sc.sort_values(["m", "share"], ascending=[True, False]).groupby("m").head(4)
print(top.to_string())
cn = sc[sc.c.str.upper().isin(["CN", "CHINA", "HK"])].groupby("m").share.sum().reindex(MKTS)
# which sellers: how were they sampled? the J8 set = sellers seen in buy box of panel / deals
for m in MKTS:
    v = cn.get(m, np.nan)
    verdict("H29", "Deal sellers are mostly Chinese no-name brands", m, "share_cn_sellers", None if pd.isna(v) else round(float(v), 3),
            "n/a" if pd.isna(v) else ("confirmed" if v >= 0.5 else ("mixed" if v >= 0.3 else "busted")),
            f"{v:.0%} of {int(tot.get(m, 0))} profiled third-party sellers registered in China/HK" if not pd.isna(v) else "no seller profiles")
tt = cn.dropna().sort_values()
fig, ax = plt.subplots(figsize=(10, 5.5))
ax.barh([MKT_LABEL[m] for m in tt.index], tt.values * 100, color=C["blue"], height=0.6)
for i, v in enumerate(tt.values): ax.text(v * 100 + 0.3, i, f"{v:.0%}", va="center", fontsize=8)
ax.set_xlabel("% of the third-party sellers we checked with a business address in China or Hong Kong"); ax.grid(axis="y", visible=False)
fig.suptitle("Most third-party sellers on the products we tracked were registered in China or Hong Kong", fontweight="bold", x=0.01, ha="left")
ax.set_title("Third-party seller = a seller other than Amazon itself, shown in the Add to Cart box", loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "h29_seller_countries", "Business address from each seller's Amazon profile page. Not available for Canada, France, Japan and Australia.")

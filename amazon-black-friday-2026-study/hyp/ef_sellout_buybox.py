"""Group E/F: H22 sell-out, H26 buy box, H27 offer counts."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect()
for h in ["H22", "H23", "H26", "H27"]: reset_verdicts(h)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
print(con.execute("SELECT stock_status, stock IS NULL sn, is_seller_limit, count(*), min(stock), median(stock), max(stock) FROM stock GROUP BY 1,2,3 ORDER BY 4 DESC").df())
print(con.execute("SELECT job, status, is_available, count(*) FROM observation WHERE job='J4' GROUP BY 1,2,3 ORDER BY 4 DESC").df())
print(con.execute("SELECT marketplace, count(DISTINCT asin) asins, count(DISTINCT run_id) slots, count(*) FROM stock GROUP BY 1 ORDER BY 1").df())
# H22: per tracked deal ASIN (J4), any out-of-stock signal: product-details is_available=false, or stock quantity 0
oos = con.execute("""
WITH pd AS (SELECT marketplace m, asin, run_id, is_available, price_value FROM observation WHERE job='J4' AND status IN ('ok','oos','used_buybox','no_price')),
 st AS (SELECT marketplace m, asin, run_id, stock, is_seller_limit, stock_status FROM stock),
 j AS (SELECT m, asin, run_id, is_available, stock, is_seller_limit FROM pd FULL OUTER JOIN st USING (m, asin, run_id)),
 per AS (SELECT m, asin, count(*) checks, bool_or(is_available = false) ever_unavail, bool_or(stock = 0) ever_zero,
         bool_or(stock IS NOT NULL AND stock BETWEEN 1 AND 5 AND NOT coalesce(is_seller_limit,false)) ever_low, bool_or(is_seller_limit) limited, avg(stock) avg_stock,
         sum((is_available=false)::INT)::DOUBLE / count(*) share_unavail
         FROM j GROUP BY 1,2)
SELECT m, count(*) asins, round(avg(checks),1) checks, avg(ever_unavail::INT) ever_unavail, avg(ever_zero::INT) ever_zero, avg(ever_low::INT) ever_low,
       avg(limited::INT) limited, avg((share_unavail>=0.5)::INT) mostly_unavail, median(avg_stock) med_stock
FROM per GROUP BY 1 ORDER BY 1""").df().set_index("m").reindex(MKTS)
print("== H22 sell-out of tracked deals ==\n", oos.round(3))
for m, r in oos.iterrows():
    verdict("H22", "Deals sell out", m, "share_ever_unavailable", round(float(r.ever_unavail), 3),
            "busted" if r.ever_unavail < 0.10 else ("mixed" if r.ever_unavail < 0.30 else "confirmed"),
            f"of {int(r.asins)} deal products checked every 2h ({r.checks:.0f} checks each): {r.ever_unavail:.1%} ever unavailable, {r.mostly_unavail:.1%} unavailable most of the time; stock qty readable for a subset: {r.ever_low:.1%} showed 1-5 units left; {r.limited:.1%} had a per-customer limit")
    verdict("H23", "'X% claimed' bar reflects demand", m, None, None, "n/a", "claimed-percentage not captured")
fig, ax = plt.subplots(figsize=(10, 5.5)); tt = oos.sort_values("ever_unavail")
ax.barh([MKT_LABEL[m] for m in tt.index], tt.ever_unavail * 100, color=C["blue"], height=0.6)
for i, v in enumerate(tt.ever_unavail): ax.text(v * 100 + 0.3, i, f"{v:.0%}", va="center", fontsize=8)
ax.set_xlabel("% of the deals we checked that were ever out of stock, Nov 20 to Dec 1"); ax.grid(axis="y", visible=False)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
fig.suptitle("Did the deals sell out? Rarely", fontweight="bold", x=0.01, ha="left")
ax.set_title("Share of deals that showed as unavailable at least once", loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "h22_sellout", "50 deals per store checked every 2 hours.")

# H26 buy box: Amazon as seller, pre vs BF vs post
bb = con.execute("""
SELECT m, d, count(*) n, avg((bb_name IS NULL OR bb_name ILIKE 'amazon%')::INT) amz, avg((bb_fba = true)::INT) fba, avg((bb_name IS NULL)::INT) nobb,
       avg(CASE WHEN r<=0.95 THEN (bb_name IS NULL OR bb_name ILIKE 'amazon%')::INT END) amz_on_sale, avg(CASE WHEN r>0.95 THEN (bb_name IS NULL OR bb_name ILIKE 'amazon%')::INT END) amz_not_sale
FROM rel WHERE d IN (DATE '2026-11-18', DATE '2026-11-27', DATE '2026-12-02') GROUP BY 1,2 ORDER BY 1,2""").df()
bb["d"] = pd.to_datetime(bb.d).dt.date
pv = bb.pivot(index="m", columns="d", values=["amz", "nobb"]).reindex(MKTS)
print("== H26 buy box held by Amazon (share of panel) ==\n", pv.round(3))
print(bb[bb.d == dt.date(2026, 11, 27)].set_index("m")[["amz_on_sale", "amz_not_sale"]].reindex(MKTS).round(3))
for m in MKTS:
    g = bb[bb.m == m].set_index("d")
    a0, a1 = g.loc[dt.date(2026, 11, 18)].amz, g.loc[dt.date(2026, 11, 27)].amz
    on, off = g.loc[dt.date(2026, 11, 27)].amz_on_sale, g.loc[dt.date(2026, 11, 27)].amz_not_sale
    verdict("H26", "On BF Amazon itself takes the buy box", m, "amazon_buybox_bf_minus_pre_pp", round(float((a1 - a0) * 100), 1),
            "confirmed" if a1 - a0 >= 5 else ("busted" if a1 - a0 < 2 else "mixed"),
            f"Amazon itself (no third-party seller named) holds the buy box on {a0:.0%} of panel Nov 18 -> {a1:.0%} on BF -> {g.loc[dt.date(2026, 12, 2)].amz:.0%} Dec 2; on BF, Amazon sells {on:.0%} of on-sale products vs {off:.0%} of the rest")
# H27 offers
of = con.execute("""
SELECT m, d, median(offers) med_offers, avg((offers IS NOT NULL)::INT) cov FROM rel WHERE d IN (DATE '2026-11-18', DATE '2026-11-27', DATE '2026-12-02') GROUP BY 1,2 ORDER BY 1,2""").df()
of["d"] = pd.to_datetime(of.d).dt.date
pair = con.execute("""
SELECT a.m, avg((b.offers < a.offers)::INT) fewer, avg((b.offers > a.offers)::INT) more, median(b.offers - a.offers) med_delta, count(*) n
FROM rel a JOIN rel b ON a.m=b.m AND a.asin=b.asin AND a.d=DATE '2026-11-18' AND b.d=DATE '2026-11-27'
WHERE a.offers IS NOT NULL AND b.offers IS NOT NULL GROUP BY 1""").df().set_index("m").reindex(MKTS)
print("== H27 offers ==\n", of.pivot(index="m", columns="d", values=["med_offers", "cov"]).reindex(MKTS).round(2)); print(pair.round(3))
for m, r in pair.iterrows():
    verdict("H27", "Sellers pull out during the event (fewer offers)", m, "share_fewer_offers", round(float(r.fewer), 3),
            "confirmed" if r.fewer - r.more >= 0.10 else ("busted" if r.fewer - r.more <= 0.0 else "mixed"),
            f"of {int(r.n)} products with an offer count both days: {r.fewer:.0%} had fewer offers on BF than Nov 18, {r.more:.0%} more; median change {r.med_delta:+.0f}")

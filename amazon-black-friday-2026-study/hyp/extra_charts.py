"""Charts for the article that no hypothesis script produced: Japan daily line, dearer-after chart, rank lift, retitled reference-price chart."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect()
def fix_d(df): df["d"] = pd.to_datetime(df.d).dt.date; return df

# Japan: share of panel above / below its Nov 5-12 median, and share with a strike-through, by day
jp = fix_d(con.execute("""WITH e AS (SELECT asin, median(p) pe FROM j1 WHERE m='co.jp' AND d BETWEEN DATE '2026-11-05' AND DATE '2026-11-12' GROUP BY 1 HAVING count(*)>=6)
SELECT d, avg((p>=pe*1.05)::INT) up5, avg((p<=pe*0.95)::INT) down5, avg((op > p*1.001)::INT) strike FROM j1 JOIN e USING (asin) WHERE m='co.jp' AND d>=DATE '2026-11-05' GROUP BY 1 ORDER BY 1""").df())
fig, ax = plt.subplots(figsize=(10, 5))
x = pd.to_datetime(jp.d)
ax.plot(x, jp.up5 * 100, color=C["red"], lw=2.2, label="at least 5% more expensive than in early November")
ax.plot(x, jp.down5 * 100, color=C["blue"], lw=2.2, label="at least 5% cheaper than in early November")
ax.plot(x, jp.strike * 100, color=C["grey"], lw=2, ls="--", label="shows a crossed-out price (a discount badge)")
for xd, txt in [(dt.date(2026, 11, 13), "Nov 13: discounts switched off"), (dt.date(2026, 11, 27), "Nov 27, 00:00 JST: switched back on")]:
    ax.axvline(pd.Timestamp(xd), color=C["text2"], lw=1, ls=":"); ax.text(pd.Timestamp(xd) + pd.Timedelta(hours=8), 92, txt, fontsize=8, color=C["text2"])
ax.set_ylim(0, 100); ax.set_ylabel("% of the 2,300 products we tracked"); ax.legend(loc="center left", fontsize=8)
ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[5, 13, 20, 27])); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d"))
fig.suptitle("Amazon.co.jp: discounts switched off on Nov 13, back on for Black Friday", fontweight="bold", x=0.01, ha="left")
ax.set_title("Each line is a share of the products we tracked in Japan, compared with their typical price on Nov 5 to 12", loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "a09_japan_switch", "Prices read every day at 06:00 UTC (15:00 in Tokyo).")

# Dearer than before the event: Nov 18 vs Dec 2
# Same products on both days; products whose seller changed between Nov 18 and Dec 2, and moves above 1.5x, excluded (audit.md item 4).
# Japan left out: its sale was still running on Dec 2 (until Dec 7).
da = con.execute("""WITH a AS (SELECT m, asin, r r18, bb_name b18 FROM rel WHERE d=DATE '2026-11-18'),
 b AS (SELECT m, asin, r r02, bb_name b02 FROM rel WHERE d=DATE '2026-12-02')
SELECT m, avg((r18>=1.02)::INT) pre, avg((r02>=1.02)::INT) post FROM a JOIN b USING (m, asin)
WHERE coalesce(b18,'AMZ')=coalesce(b02,'AMZ') AND r02<1.5 AND m<>'co.jp' GROUP BY 1""").df().set_index("m").reindex([x for x in MKTS if x != "co.jp"]).sort_values("post")
print("== A08 dearer after (same products, exclusions) ==\n", (da * 100).round(2).to_string())
pct = lambda v: f"{int(v * 100 + 0.5)}%"
fig, ax = plt.subplots(figsize=(10, 6)); y = np.arange(len(da)); h = 0.38
ax.barh(y + h / 2, da.pre * 100, height=h, color=C["grey"], label="Nov 18, before the sale")
ax.barh(y - h / 2, da.post * 100, height=h, color=C["red"], label="Dec 2, after the sale")
for i, (a, b) in enumerate(zip(da.pre, da.post)):
    ax.text(a * 100 + 0.4, i + h / 2, pct(a), va="center", fontsize=8); ax.text(b * 100 + 0.4, i - h / 2, pct(b), va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in da.index]); ax.set_xlabel("% of the products we tracked that cost at least 2% more than their usual price"); ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8)
fig.suptitle("After the sale, more products cost more than before it", fontweight="bold", x=0.01, ha="left")
ax.set_title("Grey: before the sale. Red: after it. Same products on both days. Japan not shown: its sale ran until Dec 7.", loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "a08_dearer_after", "Usual price = typical price over Nov 5 to 18. Products that changed seller, and price jumps above 50%, left out. Only two days after the sale so far.")

# Rank lift
rl = con.execute("""
SELECT a.m, (b.r<=0.95)::INT on_sale, avg((c.bsr_main < a.bsr_main)::INT) improved
FROM rel a JOIN rel b ON a.m=b.m AND a.asin=b.asin AND b.d=DATE '2026-11-27' JOIN rel c ON a.m=c.m AND a.asin=c.asin AND c.d=DATE '2026-11-30'
JOIN rel c2 ON a.m=c2.m AND a.asin=c2.asin AND c2.d=DATE '2026-12-02'
WHERE a.d=DATE '2026-11-18' AND a.bsr_main IS NOT NULL AND c.bsr_main IS NOT NULL GROUP BY 1,2""").df().pivot(index="m", columns="on_sale", values="improved").reindex(MKTS).sort_values(1)
print("== B6 rank lift (same base as the article, B6) ==\n", (rl * 100).round(2).to_string())
fig, ax = plt.subplots(figsize=(10, 6)); y = np.arange(len(rl)); h = 0.38
ax.barh(y + h / 2, rl[1] * 100, height=h, color=C["blue"], label="products on sale (at least 5% below their usual price)")
ax.barh(y - h / 2, rl[0] * 100, height=h, color=C["grey"], label="products not on sale")
for i, (a, b) in enumerate(zip(rl[1], rl[0])):
    ax.text(a * 100 + 0.4, i + h / 2, f"{int(a * 100 + 0.5)}%", va="center", fontsize=8); ax.text(b * 100 + 0.4, i - h / 2, f"{int(b * 100 + 0.5)}%", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in rl.index]); ax.set_xlabel("% of products that climbed Amazon's bestseller ranking between Nov 18 and Nov 30"); ax.grid(axis="y", visible=False)
fig.suptitle("The discounts worked: products on sale climbed Amazon's bestseller ranking", fontweight="bold", x=0.01, ha="left")
ax.set_title("Blue: products on sale on Black Friday. Grey: products that were not.", loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "b06_rank_lift", "Bestseller rank = the \"Best Sellers Rank\" shown on each product page, in its main category.")

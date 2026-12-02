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
ax.plot(x, jp.up5 * 100, color=C["red"], lw=2.2, label=">=5% above its Nov 5-12 price")
ax.plot(x, jp.down5 * 100, color=C["blue"], lw=2.2, label=">=5% below its Nov 5-12 price")
ax.plot(x, jp.strike * 100, color=C["grey"], lw=2, ls="--", label="shows a crossed-out reference price")
for xd, txt in [(dt.date(2026, 11, 13), "Nov 13: discounts switched off"), (dt.date(2026, 11, 27), "Nov 27, 00:00 JST: switched back on")]:
    ax.axvline(pd.Timestamp(xd), color=C["text2"], lw=1, ls=":"); ax.text(pd.Timestamp(xd) + pd.Timedelta(hours=8), 92, txt, fontsize=8, color=C["text2"])
ax.set_ylim(0, 100); ax.set_ylabel("% of 2,300 tracked products"); ax.legend(loc="center left", fontsize=8)
ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[5, 13, 20, 27])); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d"))
fig.suptitle("Amazon.co.jp: the discount that went on holiday", fontweight="bold", x=0.01, ha="left")
save(fig, "a09_japan_switch", "06:00 UTC daily snapshot of the Japanese panel. Baseline = each product's own median price Nov 5-12.")

# Dearer than before the event: Nov 18 vs Dec 2
da = con.execute("""SELECT m, avg(CASE WHEN d=DATE '2026-11-18' THEN (r>=1.02)::INT END) pre, avg(CASE WHEN d=DATE '2026-12-02' THEN (r>=1.02)::INT END) post FROM rel WHERE d IN (DATE '2026-11-18', DATE '2026-12-02') GROUP BY 1""").df().set_index("m").reindex(MKTS).sort_values("post")
fig, ax = plt.subplots(figsize=(10, 6)); y = np.arange(len(da)); h = 0.38
ax.barh(y + h / 2, da.pre * 100, height=h, color=C["grey"], label="Nov 18, before the event")
ax.barh(y - h / 2, da.post * 100, height=h, color=C["red"], label="Dec 2, after the event")
for i, (a, b) in enumerate(zip(da.pre, da.post)):
    ax.text(a * 100 + 0.4, i + h / 2, f"{a:.0%}", va="center", fontsize=8); ax.text(b * 100 + 0.4, i - h / 2, f"{b:.0%}", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in da.index]); ax.set_xlabel("% of panel products at least 2% above their own Nov 5-18 median price"); ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8)
fig.suptitle("The week after: more products cost more than before Black Friday", fontweight="bold", x=0.01, ha="left")
save(fig, "a08_dearer_after", "Provisional: two post-event days. Will be re-run on the Dec 15 export.")

# Rank lift
rl = con.execute("""
SELECT a.m, (b.r<=0.95)::INT on_sale, avg((c.bsr_main < a.bsr_main)::INT) improved
FROM rel a JOIN rel b ON a.m=b.m AND a.asin=b.asin AND b.d=DATE '2026-11-27' JOIN rel c ON a.m=c.m AND a.asin=c.asin AND c.d=DATE '2026-11-30'
WHERE a.d=DATE '2026-11-18' AND a.bsr_main IS NOT NULL AND c.bsr_main IS NOT NULL GROUP BY 1,2""").df().pivot(index="m", columns="on_sale", values="improved").reindex(MKTS).sort_values(1)
fig, ax = plt.subplots(figsize=(10, 6)); y = np.arange(len(rl)); h = 0.38
ax.barh(y + h / 2, rl[1] * 100, height=h, color=C["blue"], label="products on sale (>=5% below pre-event price)")
ax.barh(y - h / 2, rl[0] * 100, height=h, color=C["grey"], label="products not on sale")
for i, (a, b) in enumerate(zip(rl[1], rl[0])):
    ax.text(a * 100 + 0.4, i + h / 2, f"{a:.0%}", va="center", fontsize=8); ax.text(b * 100 + 0.4, i - h / 2, f"{b:.0%}", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in rl.index]); ax.set_xlabel("% of products whose bestseller rank improved between Nov 18 and Nov 30"); ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8)
fig.suptitle("Did the discounts work? Rank movement during the event", fontweight="bold", x=0.01, ha="left")
save(fig, "b06_rank_lift", "Amazon bestseller rank (main category) as shown on the product page, 06:00 UTC snapshots.")

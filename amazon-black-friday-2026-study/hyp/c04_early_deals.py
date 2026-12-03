"""C4: products on a deal on Nov 1-4: cheaper, the same or dearer on Black Friday than in early November (same method as B2)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import *
style(); con = connect()
ed = con.execute("""
WITH early AS (SELECT m, asin, median(p) p_early FROM j1 WHERE d BETWEEN DATE '2026-11-01' AND DATE '2026-11-04' AND stratum='early_deal' GROUP BY 1,2 HAVING count(*)>=2),
 bf AS (SELECT m, asin, p p_bf, pmed FROM rel WHERE d=DATE '2026-11-27' AND stratum='early_deal')
SELECT m, avg((p_early < pmed*0.95)::INT) was_deal,
  avg(CASE WHEN p_early < pmed*0.95 THEN (p_bf < p_early*0.98)::INT END) cheaper,
  avg(CASE WHEN p_early < pmed*0.95 THEN (abs(p_bf/p_early-1) <= 0.02)::INT END) same,
  avg(CASE WHEN p_early < pmed*0.95 THEN (p_bf > p_early*1.02)::INT END) dearer
FROM early JOIN bf USING (m, asin) GROUP BY 1""").df().set_index("m")
STORES = ["com", "co.uk", "de", "fr", "es", "it", "ie", "pl", "se"]   # the stores in the study's table
ed = ed.reindex(STORES)
for m, r in ed.iterrows():
    print(MKT_LABEL[m], *[round(100 * r[k]) for k in ("was_deal", "cheaper", "same", "dearer")])
ed = ed.sort_values("dearer")
fig, ax = plt.subplots(figsize=(10, 5.8)); y = np.arange(len(ed))
left = np.zeros(len(ed))
for k, c, lab, tc in [("cheaper", C["blue"], "cheaper on Black Friday", "white"), ("same", C["grey"], "same price", C["text"]), ("dearer", C["red"], "cost more on Black Friday", "white")]:
    v = ed[k].values * 100
    ax.barh(y, v, left=left, color=c, height=0.66, label=lab)
    for yi, (l, w) in enumerate(zip(left, v)):
        if w >= 6: ax.text(l + w / 2, yi, f"{round(w)} %", ha="center", va="center", color=tc, fontsize=10, fontweight="bold")
    left += v
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in ed.index], fontsize=10.5)
ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100]); ax.set_xticklabels(["0", "25", "50", "75", "100 %"])
ax.grid(axis="y", visible=False); ax.set_axisbelow(True)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3, fontsize=9.5)
fig.suptitle("Products on a deal in early November: was Black Friday cheaper?", fontweight="bold", x=0.01, ha="left")
save(fig, "c04_early_deals", "Products on a deal on Nov 1 to 4: Black Friday price vs their early-November price. Same = within 2 %.")

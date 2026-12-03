"""C5: share of products on sale on the Tuesday before, Black Friday and Cyber Monday, per store (connected dots)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import *
style(); con = connect()
df = con.execute("""SELECT m,
  avg(CASE WHEN d=DATE '2026-11-24' THEN (r<=0.95)::INT END) tue,
  avg(CASE WHEN d=DATE '2026-11-27' THEN (r<=0.95)::INT END) bf,
  avg(CASE WHEN d=DATE '2026-11-30' THEN (r<=0.95)::INT END) cm
FROM rel WHERE d IN ('2026-11-24','2026-11-27','2026-11-30') GROUP BY 1""").df().set_index("m") * 100
df = df.sort_values("bf")
for m, r in df.iterrows(): print(MKT_LABEL[m], round(r.tue), round(r.bf), round(r.cm))
fig, ax = plt.subplots(figsize=(10, 6.2)); y = np.arange(len(df))
for yi, (m, r) in enumerate(df.iterrows()):
    lo, hi = min(r), max(r)
    ax.plot([lo, hi], [yi, yi], color=C["grid"] if m != "co.jp" else C["text2"], lw=3, zorder=1)
for k, c, lab, mk in [("tue", C["grey"], "Tuesday Nov 24", "o"), ("bf", C["blue"], "Black Friday", "o"), ("cm", C["orange"], "Cyber Monday", "D")]:
    ax.scatter(df[k], y, s=70 if mk == "o" else 45, color=c, label=lab, zorder=3, edgecolor="white", linewidth=0.8, marker=mk)
for yi, (m, r) in enumerate(df.iterrows()):
    ax.text(max(r) + 2, yi, f"{round(r.bf)} %", va="center", fontsize=9.5, color=C["blue"], fontweight="bold")
ax.annotate("Japan's sale started\non Black Friday", xy=(df.loc["co.jp", "tue"], list(df.index).index("co.jp")), xytext=(8, list(df.index).index("co.jp") + 1.6),
            fontsize=9, color=C["text2"], arrowprops=dict(arrowstyle="->", color=C["text2"], lw=0.8))
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in df.index], fontsize=10.5)
ax.set_xlim(0, 75); ax.set_xlabel("% of products on sale (at least 5 % below their price before the sale)")
ax.grid(axis="y", visible=False)
ax.legend(loc="lower right", fontsize=9.5)
fig.suptitle("Tuesday, Black Friday, Cyber Monday: the same share of products on sale", fontweight="bold", x=0.01, ha="left")
save(fig, "c05_tue_fri_mon", "Daily reading at 06:00 UTC. Japan is measured against its own two weeks before Nov 27, so its Tuesday is before its sale.")

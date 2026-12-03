"""C8: share of Amazon search-box suggestions for "black friday <letter>" that ask WHEN it starts, before vs during the event."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import *
style(); con = connect()
con.execute("SET TimeZone='UTC'")
WHEN = re.compile(r"wann|quand|date|quando|cuando|cuándo|when|いつ|kiedy|när|start|begin|inizia|empieza|commence")
rows = con.execute("SELECT marketplace, CAST(ts_utc AS DATE) d, lower(suggestion) FROM autocomplete").fetchall()
import datetime as dt
agg = {}
for m, d, s in rows:
    if d > dt.date(2026, 11, 30): continue
    k = (m, "before" if d < dt.date(2026, 11, 19) else "during")
    a = agg.setdefault(k, [0, 0]); a[0] += bool(WHEN.search(s)); a[1] += 1
stores = sorted({m for m, _ in agg}, key=lambda m: agg[(m, "before")][0] / agg[(m, "before")][1])
for m in stores:
    print(MKT_LABEL[m], *(f"{100*agg[(m,w)][0]/agg[(m,w)][1]:.1f}% of {agg[(m,w)][1]}" for w in ("before", "during")))
y = np.arange(len(stores)); h = 0.38
b = [100 * agg[(m, "before")][0] / agg[(m, "before")][1] for m in stores]
d = [100 * agg[(m, "during")][0] / agg[(m, "during")][1] for m in stores]
fig, ax = plt.subplots(figsize=(10, 6.4))
ax.barh(y + h / 2, b, h, color=C["blue"], label="Nov 1 to 18")
ax.barh(y - h / 2, d, h, color=C["grey"], label="Nov 19 to 30 (Amazon sale in Europe and North America)")
for yi, v in zip(y, b):
    ax.text(v + 0.4, yi + h / 2, f"{round(v)} %", va="center", fontsize=9.5, fontweight="bold", color=C["text"])
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in stores], fontsize=10.5)
ax.set_xlim(0, 30); ax.set_xticks([0, 10, 20, 30]); ax.set_xticklabels(["0", "10", "20", "30 %"])
ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=9.5)
fig.suptitle('"When does Black Friday start?": share of Amazon search suggestions asking when', fontweight="bold", x=0.01, ha="left")
save(fig, "c08_search_when", 'Every day we typed "black friday a" to "black friday z" (and a few other prefixes) into each store\'s search box. '
     "Japan has far fewer suggestions (640 against about 8,000 for Germany) because Japanese doesn't use a to z prefixes.")

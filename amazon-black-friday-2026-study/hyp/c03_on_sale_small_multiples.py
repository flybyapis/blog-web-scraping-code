"""C3: share of products on sale per day, one small panel per store. The sale is a plateau, not a day.
Uses share on sale (>=5% below own baseline), not the median index: in stores where under half the panel was cut
(France, Ireland, Poland, Sweden) the median stays at 100 and would hide the step."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from common import *
style(); con = connect()
# Amazon's own deal start/end times (local calendar dates): see deal.deal_start_time / deal_end_time on Nov 27
BAND = {m: (dt.date(2026, 11, 19), dt.date(2026, 11, 30)) for m in MKTS}
BAND["com.au"] = (dt.date(2026, 11, 17), dt.date(2026, 11, 30))
BAND["co.jp"] = (dt.date(2026, 11, 27), dt.date(2026, 12, 2))   # runs to Dec 7; our data ends Dec 2
df = con.execute("SELECT m, d, avg((r<=0.95)::INT) on_sale FROM rel GROUP BY 1,2 ORDER BY 1,2").df()
df["d"] = pd.to_datetime(df.d)
bf = df[df.d == pd.Timestamp(BF_DAY)].set_index("m").on_sale
order = bf.sort_values(ascending=False).index.tolist()
fig, axes = facet_grid(12, 4, figsize=(13, 8.2))
for ax, m in zip(axes, order):
    g = df[df.m == m]; s, e = BAND[m]
    ax.axvspan(pd.Timestamp(s), pd.Timestamp(e) + pd.Timedelta(days=1), color=C["grey"], alpha=0.25, lw=0)
    ax.axvline(pd.Timestamp(BF_DAY), color=C["orange"], lw=1.2, ls="--")
    ax.plot(g.d, g.on_sale * 100, color=C["blue"], lw=2.4)
    v = round(bf[m] * 100)
    ax.text(pd.Timestamp(BF_DAY) - pd.Timedelta(hours=10), min(v + 8, 92), f"{v}%", fontsize=10, fontweight="bold", color=C["text"], ha="right")
    ax.set_title(MKT_LABEL[m], loc="left", fontsize=11)
    ax.set_ylim(0, 100); ax.set_yticks([0, 25, 50, 75])
    ax.xaxis.set_major_locator(matplotlib.ticker.FixedLocator([matplotlib.dates.date2num(pd.Timestamp(x)) for x in ("2026-11-01", "2026-11-19", "2026-11-27")]))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d"))
    ax.tick_params(axis="x", labelsize=8.5)
for ax in axes[::4]: ax.set_ylabel("% of products on sale", fontsize=9)
fig.suptitle("Black Friday on Amazon was a plateau, not a day: share of products on sale each day", fontweight="bold", x=0.01, ha="left")
fig.tight_layout(rect=(0, 0.045, 1, 1))
fig.text(0.01, 0.004, "On sale = at least 5% below the product's usual price (its median over Nov 5 to 18, the same reference for every day). Grey: Amazon's sale, from its own deal start and end times.\n"
         "Orange dashed: Black Friday (Nov 27), with its share. US and Canada: our 06:00 UTC reading is the evening before there, so their lines move one day after the grey band.",
         fontsize=7.5, color=C["text2"], ha="left", va="bottom")
p = os.path.join(CHARTS, "c03_on_sale_small_multiples"); fig.savefig(p + ".png", bbox_inches="tight"); fig.savefig(p + ".svg", bbox_inches="tight"); plt.close(fig); print("chart:", p)

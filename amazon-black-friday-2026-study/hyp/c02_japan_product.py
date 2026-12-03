"""C2: Japan, one product: discount switched off on Nov 13 and back on at midnight Nov 27."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from common import *
style(); con = connect()
m, asin = "co.jp", "B00BR3VPLC"
df = con.execute("SELECT d, p, op FROM j1 WHERE m=? AND asin=? ORDER BY d", [m, asin]).df()
df["d"] = pd.to_datetime(df.d); df = df.set_index("d").reindex(pd.date_range("2026-11-04", "2026-12-02"))
df.loc[pd.Timestamp("2026-12-03")] = df.iloc[-1]
fig, ax = plt.subplots(figsize=(10, 5.6))
ax.axvspan(pd.Timestamp("2026-11-27"), pd.Timestamp("2026-12-03"), color=C["grey"], alpha=0.25, lw=0)
ax.plot(df.index, df.op, color=C["orange"], lw=2, ls="--", drawstyle="steps-post", label="crossed-out price shown on the page")
ax.plot(df.index, df.p, color=C["blue"], lw=2.8, drawstyle="steps-post", label="price you paid that day")
for d in ("2026-11-13", "2026-11-27"):
    ax.axvline(pd.Timestamp(d), color=C["text"], lw=1, ls="--")
y = 2650
ax.text(pd.Timestamp("2026-11-05"), y, "Nov 5 to 12\n¥999, crossed out ¥2,300\n\"57 % off\"", fontsize=9.5, va="top", fontweight="bold")
ax.text(pd.Timestamp("2026-11-14"), y, "Nov 13 to 26\n¥2,300\nno crossed-out price", fontsize=9.5, va="top", fontweight="bold")
ax.text(pd.Timestamp("2026-11-27") + pd.Timedelta(hours=8), y, "From Black Friday\n¥989, crossed out ¥2,300\n\"57 % off\" again", fontsize=9.5, va="top", fontweight="bold")
ax.set_ylim(0, 2750)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"¥{v:,.0f}"))
ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[5, 13, 20, 27]))
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d"))
ax.legend(loc="lower center", bbox_to_anchor=(0.55, 0.02), fontsize=9)
fig.suptitle("Japan: the discount that went on holiday", fontweight="bold", x=0.01, ha="left")
ax.set_title(f"One product on amazon.co.jp (ASIN {asin}), daily price at 06:00 UTC", loc="left", fontsize=9.5, fontweight="normal", color=C["text2"])
save(fig, "c02_japan_product", "Grey band: Amazon.co.jp's Black Friday sale (from Nov 27). No reading before Nov 5.")

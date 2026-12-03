"""C1: one product's price path vs its crossed-out price (badge vs real saving). DE goes in the article, US for US pitches."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd
from common import *
style(); con = connect()
CASES = [  # m, asin, currency symbol, slug, event (Amazon's own deal dates, local), badge, real cut (as on the study page)
    ("de", "B01N1UX8RW", "€", "c01_product_path_de", (dt.date(2026, 11, 19), dt.date(2026, 11, 30)), 53, 5),
    ("com", "B01M16WBW1", "$", "c01_product_path_us", (dt.date(2026, 11, 19), dt.date(2026, 11, 30)), 56, 30),
]
for m, asin, cur, slug, (es, ee), badge, real in CASES:
    df = con.execute("SELECT d, p, op FROM j1 WHERE m=? AND asin=? ORDER BY d", [m, asin]).df()
    df["d"] = pd.to_datetime(df.d)
    days = pd.date_range("2026-11-01", "2026-12-02")
    df = df.set_index("d").reindex(days)
    df.loc[pd.Timestamp("2026-12-03")] = df.iloc[-1]  # so steps-post draws the last day
    usual = con.execute("SELECT pmed FROM base WHERE m=? AND asin=?", [m, asin]).fetchone()[0]
    bf = df.loc[pd.Timestamp(BF_DAY)]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ax.axvspan(pd.Timestamp(es), pd.Timestamp(ee) + pd.Timedelta(days=1), color=C["grey"], alpha=0.25, lw=0)
    ax.text(pd.Timestamp(es), df.op.max() * 1.31, "Amazon's Black Friday sale", fontsize=8.5, color=C["text2"], va="top")
    op_plot = df.op.copy(); o1, o2 = df.op.first_valid_index(), df.op.last_valid_index(); op_plot.loc[o1:o2] = op_plot.loc[o1:o2].ffill()
    ax.plot(df.index, op_plot, color=C["orange"], lw=2, ls="--", drawstyle="steps-post", label="crossed-out price shown on the page")
    # days with no new-item price (e.g. only a used offer shown): draw the last known price, display only
    first, last = df.p.first_valid_index(), df.p.last_valid_index()
    p_plot = df.p.copy(); p_plot.loc[first:last] = p_plot.loc[first:last].ffill()
    ax.plot(df.index, p_plot, color=C["blue"], lw=2.8, drawstyle="steps-post", label="price you paid that day")
    ax.axhline(usual, color=C["text2"], lw=1, ls=":")
    ax.text(pd.Timestamp("2026-11-01"), usual * 1.015, f"usual price (Nov 5 to 18): {cur}{usual:,.2f}", fontsize=8.5, color=C["text2"], va="bottom")
    ax.axvline(pd.Timestamp(BF_DAY), color=C["text"], lw=1, ls="--")
    ax.annotate(f"Black Friday: {cur}{bf.p:,.2f}\nBadge: {badge}% off {cur}{bf.op:,.2f}\nReal: {real}% off its usual price",
                xy=(pd.Timestamp(BF_DAY), bf.p), xytext=(pd.Timestamp("2026-11-19") + pd.Timedelta(hours=6), df.op.max() * 0.06),
                fontsize=10, fontweight="bold", color=C["text"], bbox=dict(fc="white", ec="none", alpha=0.92, pad=3), arrowprops=dict(arrowstyle="->", color=C["text2"], lw=1))
    ax.set_ylim(0, df.op.max() * 1.35)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{cur}{v:,.0f}"))
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[1, 8, 15, 22, 27]))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d"))
    ax.legend(loc="upper left", fontsize=9)
    fig.suptitle(f"A {badge}% badge for a {real}% saving", fontweight="bold", x=0.01, ha="left")
    ax.set_title(f"One product on amazon.{m} (ASIN {asin}), daily price at 06:00 UTC", loc="left", fontsize=9.5, fontweight="normal", color=C["text2"])
    cap = ("Daily reading at 06:00 UTC = 10 pm the evening before in California, so the sale shows from Nov 20." if m == "com"
           else "The badge compares with the crossed-out price, not with the usual price.")
    save(fig, slug, cap)

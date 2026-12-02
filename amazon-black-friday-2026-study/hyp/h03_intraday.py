"""H3: Prices drop at midnight on Black Friday / change during the day (J3 intraday, 100 ASINs per market, every 2 h)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect(); reset_verdicts("H3")
OFF = {"com": -5, "ca": -5, "co.uk": 0, "ie": 0, "de": 1, "fr": 1, "es": 1, "it": 1, "pl": 1, "se": 1, "co.jp": 9, "com.au": 11}
j3 = con.execute("""
SELECT marketplace m, asin, ts_utc, price_value p, run_id FROM observation
WHERE job='J3' AND status='ok' AND price_value IS NOT NULL""").df()
j3["ts_utc"] = pd.to_datetime(j3.ts_utc, utc=True)
j3["local"] = j3.apply(lambda r: r.ts_utc + pd.Timedelta(hours=OFF[r.m]), axis=1)
j3["ld"] = j3.local.dt.date; j3["lh"] = j3.local.dt.hour
j3["lh2"] = (j3.lh // 2) * 2
DAYS = {dt.date(2026, 11, 10): "Nov 10 (control)", dt.date(2026, 11, 27): "Black Friday", dt.date(2026, 11, 30): "Cyber Monday"}
rows = []; curves = {}
for m in MKTS:
    for day, lab in DAYS.items():
        g = j3[(j3.m == m) & (j3.ld == day)]
        prev = j3[(j3.m == m) & (j3.ld == day - dt.timedelta(days=1))]
        if g.empty: continue
        first = g.sort_values("local").groupby("asin").first()  # first reading of the local day (00-02h)
        lastprev = prev.sort_values("local").groupby("asin").last()
        both = first.join(lastprev, rsuffix="_prev", how="inner")
        midnight_drop = (both.p < both.p_prev * 0.98).mean() if len(both) else np.nan
        midnight_any = (abs(both.p / both.p_prev - 1) > 0.005).mean() if len(both) else np.nan
        gg = g.join(first.p.rename("p0"), on="asin")
        gg["diff"] = abs(gg.p / gg.p0 - 1) > 0.005
        byh = gg.groupby("lh2")["diff"].mean()
        curves[(m, lab)] = byh
        changed_any = gg.groupby("asin")["diff"].any().mean()
        n_asin = gg.asin.nunique(); n_read = len(gg)
        # when did changes happen: hour of first change
        fc = gg[gg["diff"]].groupby("asin").lh2.min()
        rows.append(dict(m=m, day=lab, n_asin=n_asin, readings=n_read, prev_cov=len(both), midnight_drop=midnight_drop,
                         midnight_any=midnight_any, changed_during_day=changed_any,
                         first_change_hour_med=fc.median() if len(fc) else np.nan))
T = pd.DataFrame(rows)
pd.set_option("display.width", 200)
print(T.pivot(index="m", columns="day", values=["midnight_drop", "changed_during_day"]).round(3).reindex(MKTS))
print(T[T.day == "Black Friday"].set_index("m").reindex(MKTS)[["n_asin", "readings", "prev_cov", "midnight_drop", "midnight_any", "changed_during_day", "first_change_hour_med"]])
for _, r in T[T.day == "Black Friday"].iterrows():
    if np.isnan(r.midnight_drop):
        v = "n/a"
    else:
        v = "busted" if (r.midnight_drop < 0.10 and r.changed_during_day < 0.15) else ("mixed" if r.midnight_drop < 0.25 else "confirmed")
    verdict("H3", "Prices drop at midnight on Black Friday", r.m, "share_midnight_drop", None if np.isnan(r.midnight_drop) else round(float(r.midnight_drop), 3), v,
            f"{r.midnight_drop:.1%} of {int(r.prev_cov)} tracked products cheaper at 00-02h local than the previous evening; {r.changed_during_day:.1%} changed price at some point during BF day (control day Nov 10: {T[(T.m==r.m)&(T.day.str.startswith('Nov 10'))].changed_during_day.iloc[0]:.1%})")
fig, axes = facet_grid()
cols = {"Nov 10 (control)": C["grey"], "Black Friday": C["blue"], "Cyber Monday": C["orange"]}
for ax, m in zip(axes, MKTS):
    for lab, c in cols.items():
        s = curves.get((m, lab))
        if s is None: continue
        ax.plot(s.index, s.values * 100, color=c, lw=2, label=lab, marker="o", ms=3)
    ax.set_title(MKT_LABEL[m], loc="left"); ax.set_xticks(range(0, 24, 6)); ax.set_ylim(0, 60)
axes[0].legend(fontsize=7, loc="upper left")
fig.supxlabel("local hour"); fig.supylabel("% of tracked products whose price differs from its 00-02h reading")
fig.suptitle("Do prices move during Black Friday itself? (100 products per market, checked every 2 hours)", fontweight="bold", x=0.01, ha="left")
save(fig, "h03_intraday", "Products: 60 early deals, 25 bestsellers, 10 long tail, 5 flagship per market. Change = >0.5% from the first reading of the local day.")

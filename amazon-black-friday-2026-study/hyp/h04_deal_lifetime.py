"""H4: Deals expire within the day (J2 deal sweeps every 3 h, top ~500 of the deals page, two sorts)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect(); reset_verdicts("H4"); reset_verdicts("H24")
d = con.execute("""
SELECT marketplace m, deal_id, min(ts_utc) first_seen, max(ts_utc) last_seen, count(DISTINCT run_id) sweeps,
       min(deal_start_time) st, max(deal_end_time) en, max(deal_type_code) typ, count(DISTINCT asin) n_asin,
       bool_or(ts_utc::DATE = DATE '2026-11-27') seen_bf, bool_or(ts_utc::DATE <= DATE '2026-11-18') seen_pre
FROM deal GROUP BY 1,2""").df()
for c in ["first_seen", "last_seen", "st", "en"]:
    d[c] = pd.to_datetime(d[c], utc=True)
d["planned_h"] = (d.en - d.st).dt.total_seconds() / 3600
d["observed_h"] = (d.last_seen - d.first_seen).dt.total_seconds() / 3600
bins = [-1, 24, 72, 168, 336, 1e9]; labels = ["<=1 day", "1-3 days", "3-7 days", "7-14 days", ">14 days"]
d["bucket"] = pd.cut(d.planned_h, bins=bins, labels=labels)
bf = d[d.seen_bf]
rows = []
for m in MKTS:
    g = bf[bf.m == m]
    dist = g.bucket.value_counts(normalize=True).reindex(labels).fillna(0)
    rows.append(dict(m=m, deals_bf=len(g), lightning=(g.typ == "LIGHTNING_DEAL").mean(), planned_med_days=g.planned_h.median() / 24,
                     le1day=dist["<=1 day"], le3days=dist["<=1 day"] + dist["1-3 days"], gt7days=dist["7-14 days"] + dist[">14 days"],
                     live_before_nov19=(g.st < pd.Timestamp("2026-11-19", tz="UTC")).mean(),
                     ends_with_event=(g.en.dt.date >= dt.date(2026, 11, 30)).mean(),
                     **{f"b_{l}": dist[l] for l in labels}))
T = pd.DataFrame(rows).set_index("m")
pd.set_option("display.width", 200)
print(T[["deals_bf", "lightning", "planned_med_days", "le1day", "le3days", "gt7days", "live_before_nov19", "ends_with_event"]].round(3))
for m, r in T.iterrows():
    verdict("H4", "Deals expire within the day", m, "share_deals_le1day", round(float(r.le1day), 3),
            "busted" if r.le1day < 0.10 else ("mixed" if r.le1day < 0.30 else "confirmed"),
            f"of {int(r.deals_bf)} deals listed on BF: {r.le1day:.1%} planned <=24h, {r.gt7days:.1%} >7 days, median planned {r.planned_med_days:.1f} days; {r.live_before_nov19:.1%} already live before Nov 19; lightning deals {r.lightning:.1%}")
    verdict("H24", "Lightning deals matter", m, "share_lightning_bf", round(float(r.lightning), 3),
            "busted" if r.lightning < 0.05 else "mixed", f"{r.lightning:.1%} of deals on BF are lightning deals")
# chart: stacked planned-duration buckets per country, deals seen on BF
tt = T.sort_values("le3days", ascending=True)
fig, ax = plt.subplots(figsize=(11, 6)); left = np.zeros(len(tt))
cols = [SEQ[6], SEQ[4], SEQ[3], SEQ[1], "#d9d9d9"]
for lab, c in zip(labels, cols):
    v = tt[f"b_{lab}"].values * 100
    ax.barh([MKT_LABEL[m] for m in tt.index], v, left=left, color=c, label={"<=1 day": "1 day or less", ">14 days": "more than 14 days"}.get(lab, lab), height=0.7, edgecolor="white", linewidth=1.5)
    for i, (l, x) in enumerate(zip(left, v)):
        if x >= 5: ax.text(l + x / 2, i, f"{x:.0f}", ha="center", va="center", fontsize=8, color="white" if lab in labels[:2] else C["text"])
    left += v
ax.set_xlim(0, 100); ax.set_xlabel("% of the deals shown on Black Friday"); ax.grid(axis="y", visible=False)
ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.1), fontsize=8, title="How long the deal was planned to run (from Amazon's own start and end times)")
fig.suptitle("'Ends today'? Most Black Friday deals were planned to run for a week or more", fontweight="bold", x=0.01, ha="left")
save(fig, "h04_deal_duration", "Deals on Amazon's Deals page on Nov 27 (top ~500, checked every 3 hours).")
# deal churn: new deal ids per day
churn = con.execute("""
WITH f AS (SELECT marketplace m, deal_id, min(ts_utc)::DATE d0 FROM deal GROUP BY 1,2)
SELECT m, d0, count(*) n FROM f GROUP BY 1,2 ORDER BY 1,2""").df()
print(churn.pivot(index="d0", columns="m", values="n").fillna(0).astype(int).loc["2026-11-15":"2026-12-02"].to_string())

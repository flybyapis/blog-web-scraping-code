"""Group A/B hypotheses on the J1 06:00 daily panel: H1 H2 H5 H6 H7 H8 H9 H10."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np, datetime as dt
import matplotlib.pyplot as plt
from common import *

pd.set_option("display.width", 200, "display.max_columns", 30, "display.precision", 3)
style()
con = connect()
for h in ["H1", "H2", "H5", "H6", "H7", "H8", "H9", "H10"]:
    reset_verdicts(h)

# ---------------------------------------------------------------- daily index
daily = con.execute("""
SELECT m, d, count(*) n, median(r) idx, avg((r <= 0.95)::INT) cut5, avg((r >= 1.02)::INT) up2,
       quantile_cont(r, 0.25) q25, quantile_cont(r, 0.75) q75
FROM rel GROUP BY 1,2 ORDER BY 1,2""").df()
daily["d"] = pd.to_datetime(daily["d"]).dt.date

def ev(m): return EVENT[m]
rows = []
for m in MKTS:
    g = daily[daily.m == m].set_index("d")
    s, e = ev(m)
    event = g.loc[(g.index >= s) & (g.index <= e)]
    bf, cm = g.loc[BF_DAY], g.loc[CYBER_MONDAY]
    pre = g.loc[(g.index >= BASE_START) & (g.index <= BASE_END)]
    first_event = event.index.min()
    rows.append(dict(m=m, idx_pre=pre.idx.median(), idx_event=event.idx.median(), idx_bf=bf.idx,
                     idx_cm=cm.idx, idx_tue=g.loc[dt.date(2026, 11, 24)].idx,
                     cut5_event=event.cut5.mean(), cut5_bf=bf.cut5, cut5_cm=cm.cut5,
                     cut5_tue=g.loc[dt.date(2026, 11, 24)].cut5,
                     cut5_firstday=event.cut5.iloc[0], first_event=first_event,
                     idx_min=event.idx.min(), idx_min_day=event.idx.idxmin()))
t = pd.DataFrame(rows).set_index("m")
print("\n== H1/H2 daily index (median price vs own Nov 5-18 median) ==")
print(t[["idx_pre", "idx_event", "idx_tue", "idx_bf", "idx_cm", "idx_min", "idx_min_day",
         "cut5_firstday", "cut5_tue", "cut5_bf", "cut5_cm"]])
for m, r in t.iterrows():
    # H1: BF day deeper than the rest of the event week? need >=1pp more products cut than Tue Nov 24
    diff = (r.cut5_bf - r.cut5_tue) * 100
    verdict("H1", "Black Friday is the cheapest day", m, "share_cut5_bf_minus_tue_pp", round(diff, 1),
            "busted" if diff < 1 else ("mixed" if diff < 3 else "confirmed"),
            f"BF {r.cut5_bf:.1%} vs Tue Nov 24 {r.cut5_tue:.1%} of panel >=5% cheaper; min index day {r.idx_min_day}")
    diff2 = (r.cut5_cm - r.cut5_bf) * 100
    verdict("H2", "Cyber Monday has its own deeper discounts", m, "share_cut5_cm_minus_bf_pp", round(diff2, 1),
            "busted" if diff2 < 1 else ("mixed" if diff2 < 3 else "confirmed"),
            f"CM {r.cut5_cm:.1%} vs BF {r.cut5_bf:.1%}")

# chart: 12 facets, index line with IQR band, event shading
fig, axes = facet_grid()
for ax, m in zip(axes, MKTS):
    g = daily[daily.m == m]
    x = pd.to_datetime(g.d)
    ax.fill_between(x, g.q25 * 100, g.q75 * 100, color=C["blue"], alpha=0.12, lw=0)
    ax.plot(x, g.idx * 100, color=C["blue"], lw=2)
    s, e = ev(m)
    ax.axvspan(pd.Timestamp(s) - pd.Timedelta(hours=12), pd.Timestamp(e) + pd.Timedelta(hours=12),
               color=C["grey"], alpha=0.25, lw=0)
    ax.axvline(pd.Timestamp(BF_DAY), color=C["orange"], lw=1.2, ls="--")
    ax.set_title(MKT_LABEL[m], loc="left")
    ax.set_ylim(80, 104)
    ax.tick_params(axis="x", labelrotation=45, labelsize=8)
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[5, 12, 19, 27]))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d"))
fig.suptitle("The price step: median panel price vs each product's own Nov 5-18 median (=100)",
             fontweight="bold", x=0.01, ha="left")
save(fig, "h01_daily_index", "Grey = Amazon Black Friday Week; orange dashed = Black Friday (Nov 27). Band = interquartile range. 06:00 UTC daily snapshot, frozen panel.")

# chart 2: share of panel >=5% cheaper per day, grouped lines (<=4 per panel)
groups = [("North America", ["com", "ca"]), ("Big Europe", ["co.uk", "de", "fr"]),
          ("South & small Europe", ["es", "it", "ie", "pl"]), ("Others", ["se", "co.jp", "com.au"])]
cols = [C["blue"], C["orange"], C["aqua"], C["violet"]]
fig, axes = plt.subplots(2, 2, figsize=(12, 7), sharex=True, sharey=True)
for ax, (title, ms) in zip(axes.flatten(), groups):
    for c, m in zip(cols, ms):
        g = daily[(daily.m == m) & (daily.d >= BASE_START)]
        ax.plot(pd.to_datetime(g.d), g.cut5 * 100, color=c, lw=2, label=MKT_LABEL[m])
        ax.annotate(MKT_LABEL[m], (pd.to_datetime(g.d).iloc[-1], g.cut5.iloc[-1] * 100), color=c,
                    fontsize=8, xytext=(4, 0), textcoords="offset points", va="center")
    ax.axvline(pd.Timestamp(BF_DAY), color=C["grey"], lw=1, ls="--")
    ax.set_title(title, loc="left"); ax.legend(loc="upper left", fontsize=8)
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[5, 12, 19, 27]))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d"))
axes[0, 0].set_ylabel("% of panel >=5% below own pre-event median")
fig.suptitle("Share of products actually on sale, by day", fontweight="bold", x=0.01, ha="left")
save(fig, "h01_share_on_sale_by_day", "Dashed = Black Friday. Panel: 42,000 frozen + 6,000 late-added products, 06:00 UTC daily snapshot.")

# ---------------------------------------------------------------- H5 reversion
post = con.execute("""
SELECT m, d, avg((r >= 1.02)::INT) up2, avg((r <= 0.95)::INT) cut5, median(r) idx, count(*) n
FROM rel WHERE d >= DATE '2026-12-01' GROUP BY 1,2 ORDER BY 1,2""").df()
print("\n== H5 post-event (Dec 1-2) ==")
print(post.pivot(index="m", columns="d", values=["idx", "cut5", "up2"]).round(3))
for m in MKTS:
    g = post[post.m == m]
    last = g[g.d == g.d.max()].iloc[0]
    # before the event: shares on Nov 18
    pre = daily[(daily.m == m) & (daily.d == BASE_END)].iloc[0]
    verdict("H5", "Prices return to normal after the event", m, "share_up2_last_day", round(float(last.up2), 3),
            "mixed" if last.up2 - pre.up2 > 0.03 else "confirmed",
            f"last day {last.d}: index {last.idx:.3f}, {last.cut5:.1%} still >=5% cheaper, {last.up2:.1%} >=2% dearer (Nov 18: {pre.up2:.1%})")

# ---------------------------------------------------------------- BF day metrics
bf = con.execute(f"""
SELECT m, asin, p, op, dp, pmed, pmin, pmax, r, r_min, p_usd, stratum, bf_category, price_band
FROM rel WHERE d = DATE '{BF_DAY}'""").df()
bf["real_cut"] = 1 - bf.r
bf["best_cut"] = 1 - bf.r_min
bf["disp_cut"] = np.where(bf.op.notna() & (bf.op > 0), 1 - bf.p / bf.op, np.nan)
bf["has_strike"] = bf.op.notna() & (bf.op > bf.p * 1.001)
bf["fake_strike_max"] = bf.has_strike & (bf.op > bf.pmax * 1.005)   # strike above any baseline price
bf["fake_strike_med"] = bf.has_strike & (bf.op > bf.pmed * 1.005)
bf["not_below_min"] = bf.has_strike & (bf.p >= bf.pmin * 0.995)

def tiers(s):
    bins = [-np.inf, -0.02, 0.05, 0.10, 0.20, 0.30, 0.50, np.inf]
    labels = ["dearer", "same", "5-10%", "10-20%", "20-30%", "30-50%", ">50%"]
    return pd.cut(s, bins=bins, labels=labels, right=False)

rows = []
for m in MKTS:
    g = bf[bf.m == m]
    cut = g[g.real_cut >= CUT_THRESHOLD]
    st = g[g.has_strike]
    rows.append(dict(m=m, n=len(g), share_cut5=(g.real_cut >= 0.05).mean(), share_cut20=(g.real_cut >= 0.20).mean(),
                     share_cut30=(g.real_cut >= 0.30).mean(), share_cut50=(g.real_cut >= 0.50).mean(),
                     med_cut_if_cut=cut.real_cut.median(), med_cut_all=g.real_cut.median(),
                     share_up2=(g.real_cut <= -0.02).mean(),
                     n_strike=len(st), share_strike=len(st) / len(g),
                     disp_med=st.disp_cut.median(), real_med_strike=st.real_cut.median(),
                     best_med_strike=st.best_cut.median(),
                     fake_max=st.fake_strike_max.mean() if len(st) else np.nan,
                     fake_med=st.fake_strike_med.mean() if len(st) else np.nan,
                     not_below_min=st.not_below_min.mean() if len(st) else np.nan))
T = pd.DataFrame(rows).set_index("m")
print("\n== H6 size of the real cut on Black Friday ==")
print(T[["n", "share_cut5", "share_cut20", "share_cut30", "share_cut50", "med_cut_if_cut", "med_cut_all", "share_up2"]])
print("\n== H7/H8 strike prices on Black Friday ==")
print(T[["n_strike", "share_strike", "disp_med", "real_med_strike", "best_med_strike", "fake_max", "fake_med", "not_below_min"]])
for m, r in T.iterrows():
    verdict("H6", "Discounts are 30-50%", m, "share_cut30", round(float(r.share_cut30), 3),
            "busted" if r.share_cut30 < 0.15 else "mixed",
            f"median real cut among cut products {r.med_cut_if_cut:.1%}; {r.share_cut30:.1%} cut >=30%, {r.share_cut50:.1%} >=50%")
    if m in NO_STRIKE or r.n_strike < 100:
        verdict("H7", "Strike price was the normal price", m, "fake_strike_share", None, "n/a", "no strike-price data")
        verdict("H8", "Displayed % matches real saving", m, "disp_minus_real_pp", None, "n/a", "no strike-price data")
    else:
        verdict("H7", "Strike price was the normal price", m, "fake_strike_share", round(float(r.fake_max), 3),
                "busted" if r.fake_max >= 0.25 else ("mixed" if r.fake_max >= 0.10 else "confirmed"),
                f"{r.fake_max:.1%} of strike prices above ANY price seen Nov 5-18; {r.fake_med:.1%} above the median; {r.not_below_min:.1%} of 'deals' not below pre-event low; strike on {r.share_strike:.1%} of panel")
        d = (r.disp_med - r.real_med_strike) * 100
        verdict("H8", "Displayed % matches real saving", m, "disp_minus_real_pp", round(float(d), 1),
                "busted" if d >= 5 else ("mixed" if d >= 2 else "confirmed"),
                f"median displayed {r.disp_med:.1%} vs real {r.real_med_strike:.1%} (vs best pre-event price {r.best_med_strike:.1%})")
    verdict("H9", "Some products get MORE expensive on BF", m, "share_up2", round(float(r.share_up2), 3),
            "confirmed" if r.share_up2 >= 0.05 else ("mixed" if r.share_up2 >= 0.02 else "busted"),
            f"{r.share_up2:.1%} of panel >=2% above own Nov 5-18 median on Nov 27")

# chart H6: stacked tier distribution per country (ordinal ramp + grey/red)
def tiers_r(r):
    # Same boundaries as the outcome donuts (c06), compared on r = price / usual price to avoid float edge effects
    return pd.Series(np.select([r >= 1.02, r > 0.95, r > 0.90, r > 0.80, r > 0.70, r > 0.50, r <= 0.50],
                               ["dearer", "same", "5-10%", "10-20%", "20-30%", "30-50%", ">50%"], default=None), index=r.index).where(r.notna())
tier_tab = bf.assign(t=pd.Categorical(tiers_r(bf.r), categories=["dearer", "same", "5-10%", "10-20%", "20-30%", "30-50%", ">50%"])).groupby(["m", "t"], observed=False).size().unstack().reindex(MKTS)
print("== H6 tiers (% of products) ==\n", (tier_tab.div(tier_tab.sum(axis=1), axis=0) * 100).round(2).to_string())
tier_tab = tier_tab.div(tier_tab.sum(axis=1), axis=0) * 100
tier_tab = tier_tab.loc[tier_tab[["5-10%", "10-20%", "20-30%", "30-50%", ">50%"]].sum(axis=1).sort_values().index]
colors = {"dearer": C["red"], "same": "#d9d9d9", "5-10%": SEQ[1], "10-20%": SEQ[2], "20-30%": SEQ[3],
          "30-50%": SEQ[4], ">50%": SEQ[6]}
TIER_LABEL = {"dearer": "more expensive", "same": "no real change", "5-10%": "5-10% cheaper", "10-20%": "10-20% cheaper",
              "20-30%": "20-30% cheaper", "30-50%": "30-50% cheaper", ">50%": "over 50% cheaper"}
fig, ax = plt.subplots(figsize=(11, 6))
left = np.zeros(len(tier_tab))
for col in ["dearer", "same", "5-10%", "10-20%", "20-30%", "30-50%", ">50%"]:
    v = tier_tab[col].values
    ax.barh([MKT_LABEL[m] for m in tier_tab.index], v, left=left, color=colors[col], label=TIER_LABEL[col], height=0.7,
            edgecolor="white", linewidth=1.5)
    for i, (l, x) in enumerate(zip(left, v)):
        if x >= 6:
            ax.text(l + x / 2, i, f"{int(x + 0.5)}", ha="center", va="center", fontsize=8,
                    color="white" if col in ("30-50%", ">50%", "dearer") else C["text"])
    left += v
ax.set_xlim(0, 100); ax.set_xticks([0, 20, 40, 60, 80, 100]); ax.set_xticklabels(["0", "20", "40", "60", "80", "100%"])
ax.set_xlabel("share of the products we tracked in each store"); ax.grid(axis="y", visible=False)
ax.legend(ncol=7, loc="upper center", bbox_to_anchor=(0.5, -0.1), fontsize=8, title="Black Friday price compared with the product's usual price")
fig.suptitle("Black Friday on Amazon: most products got a small cut or none at all", fontweight="bold", x=0.01, ha="left")
ax.set_title("Each bar is all the products we tracked in one store, split by how their Black Friday price compared with their usual price",
             loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "h06_real_cut_tiers", "Usual price = the product's typical price over Nov 5 to 18. More expensive = at least 2% above it. No real change = from 5% below to 2% above. Prices read at 06:00 UTC on Nov 27.")

# chart H8: displayed vs real, two bars per country
tt = T.drop(index=[m for m in MKTS if m in NO_STRIKE or T.loc[m, "n_strike"] < 100 or m == "co.jp"]).sort_values("disp_med")
fig, ax = plt.subplots(figsize=(10, 6))
y = np.arange(len(tt)); h = 0.38
ax.barh(y + h / 2, tt.disp_med * 100, height=h, color=C["orange"], label="the badge (discount vs the crossed-out price)")
ax.barh(y - h / 2, tt.real_med_strike * 100, height=h, color=C["blue"], label="the real saving (vs the product's usual price)")
for i, (a, b) in enumerate(zip(tt.disp_med, tt.real_med_strike)):
    ax.text(a * 100 + 0.5, i + h / 2, f"{a:.0%}", va="center", fontsize=8)
    ax.text(b * 100 + 0.5, i - h / 2, f"{b:.0%}", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in tt.index]); ax.set_xlabel("typical discount on Black Friday")
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8)
fig.suptitle("The badge promised about twice the real saving in the UK and Germany", fontweight="bold", x=0.01, ha="left")
ax.set_title("Products showing a crossed-out price on Black Friday (Nov 27). Orange: what the badge said. Blue: what you really saved.",
             loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "h08_displayed_vs_real", "Usual price = the product's typical price over Nov 5 to 18. Australia not shown (crossed-out price not captured); Japan has its own section.")

# chart H7: fake strike share
fig, ax = plt.subplots(figsize=(10, 5.5))
tt = tt.sort_values("fake_max")
ax.barh([MKT_LABEL[m] for m in tt.index], tt.fake_max * 100, color=C["red"], height=0.6, label="higher than ANY price in the 2 weeks before")
ax.barh([MKT_LABEL[m] for m in tt.index], tt.fake_med * 100, color="none", edgecolor=C["text2"], height=0.6, lw=1, label="higher than the usual price (outline)")
for i, v in enumerate(tt.fake_max):
    ax.text(v * 100 + 0.5, i, f"{v:.0%}", va="center", fontsize=8)
ax.set_xlabel("share of crossed-out prices on Black Friday"); ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
fig.suptitle("Many crossed-out prices were higher than anything the product cost in the 2 weeks before",
             fontweight="bold", x=0.01, ha="left")
ax.set_title("Red: the crossed-out price was higher than every price we saw for that product on Amazon from Nov 5 to 18",
             loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "h07_fake_strike_share", "Crossed-out prices on Nov 27. In a hand check, 32 of the 37 labelled pages (86%) called it the manufacturer's list price (RRP). Japan has its own section.")

# ---------------------------------------------------------------- H10 pre-event creep
creep = con.execute(f"""
WITH a AS (SELECT m, asin, median(p) p1 FROM j1 WHERE d BETWEEN DATE '2026-11-05' AND DATE '2026-11-09' GROUP BY 1,2 HAVING count(*)>=3),
     b AS (SELECT m, asin, median(p) p2 FROM j1 WHERE d BETWEEN DATE '2026-11-14' AND DATE '2026-11-18' GROUP BY 1,2 HAVING count(*)>=3)
SELECT m, count(*) n, avg((p2 > p1*1.02)::INT) up, avg((p2 < p1*0.98)::INT) down, median(p2/p1) ratio
FROM a JOIN b USING (m, asin) GROUP BY 1""").df().set_index("m").reindex(MKTS)
# and the same for products that then got a strike price on BF
creep2 = con.execute(f"""
WITH a AS (SELECT m, asin, median(p) p1 FROM j1 WHERE d BETWEEN DATE '2026-11-05' AND DATE '2026-11-09' GROUP BY 1,2 HAVING count(*)>=3),
     b AS (SELECT m, asin, median(p) p2 FROM j1 WHERE d BETWEEN DATE '2026-11-14' AND DATE '2026-11-18' GROUP BY 1,2 HAVING count(*)>=3),
     s AS (SELECT m, asin FROM j1 WHERE d = DATE '{BF_DAY}' AND op > p*1.001)
SELECT m, count(*) n, avg((p2 > p1*1.02)::INT) up_strike FROM a JOIN b USING (m, asin) JOIN s USING (m, asin) GROUP BY 1""").df().set_index("m").reindex(MKTS)
creep["up_among_bf_strike"] = creep2.up_strike
print("\n== H10 pre-event creep: Nov 14-18 vs Nov 5-9 ==")
print(creep)
for m, r in creep.iterrows():
    net = (r.up - r.down) * 100
    verdict("H10", "Prices creep up before the event", m, "net_share_up_pp", round(float(net), 1),
            "confirmed" if net >= 25 else ("mixed" if net >= 8 else "busted"),
            f"{r.up:.1%} of products >=2% dearer in Nov 14-18 than Nov 5-9 ({r.down:.1%} cheaper); median ratio {r.ratio:.3f}; among products with a BF strike price {r.up_among_bf_strike:.1%}")

# ---------------------------------------------------------------- examples for H9 and H7
ex = con.execute(f"""
SELECT m, asin, pmed, pmin, pmax, p AS p_bf, op AS strike_bf, round(p/pmed,3) r
FROM rel WHERE d = DATE '{BF_DAY}' AND r >= 1.10 AND pmed >= 15
ORDER BY m, r DESC""").df()
print("\n== H9 examples: >=10% dearer on BF (top 3 per market) ==")
print(ex.groupby("m").head(3).to_string())
ex7 = con.execute(f"""
SELECT m, asin, pmed, pmin, pmax, p AS p_bf, op AS strike_bf, round(op/pmax,2) strike_over_max, dp
FROM rel WHERE d = DATE '{BF_DAY}' AND op > pmax*1.3 AND pmed >= 15 AND p <= pmed
ORDER BY m, strike_over_max DESC""").df()
print("\n== H7 examples: strike price >=30% above any pre-event price (top 3 per market) ==")
print(ex7.groupby("m").head(3).to_string())

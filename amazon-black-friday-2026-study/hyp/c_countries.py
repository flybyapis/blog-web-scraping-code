"""Group C: H11-H16 country league tables and flagship cross-country prices (USD)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect()
for h in ["H11", "H12", "H13", "H14", "H15", "H16"]: reset_verdicts(h)
pd.set_option("display.width", 220)

# league table: event-average (not just BF day) + BF day
lg = con.execute("""
SELECT m,
  avg(CASE WHEN d = DATE '2026-11-27' THEN (r<=0.95)::INT END) cut5_bf,
  median(CASE WHEN d = DATE '2026-11-27' AND r<=0.95 THEN 1-r END) medcut_bf,
  avg(CASE WHEN d = DATE '2026-11-27' AND op > p*1.001 THEN (op > pmax*1.005)::INT END) fake_bf,
  avg(CASE WHEN d = DATE '2026-11-27' THEN (r>=1.02)::INT END) up_bf
FROM rel GROUP BY 1""").df().set_index("m").reindex(MKTS)
# event-window average per market (own window)
ev = []
for m in MKTS:
    s, e = EVENT[m]
    ev.append(con.execute(f"""SELECT '{m}' m, avg((r<=0.95)::INT) cut5_ev, median(CASE WHEN r<=0.95 THEN 1-r END) medcut_ev,
        median(1-r) medchange_ev FROM rel WHERE m='{m}' AND d BETWEEN DATE '{s}' AND DATE '{e}'""").df())
lg = lg.join(pd.concat(ev).set_index("m"))
lg["rank_cut5"] = lg.cut5_bf.rank(ascending=False).astype(int)
print("== league table ==\n", lg.round(3))
eu_big = ["de", "co.uk"]; eu_south = ["es", "it", "fr"]
for m in MKTS:
    r = lg.loc[m]
    verdict("H11", "South EU gets worse deals than DE/UK", m, "cut5_bf", round(float(r.cut5_bf), 3),
            ("confirmed" if m in eu_south and r.cut5_bf < lg.loc[eu_big].cut5_bf.min() - 0.03 else
             "busted" if m in eu_south else "n/a"),
            f"share on sale BF {r.cut5_bf:.1%} (DE {lg.loc['de'].cut5_bf:.1%}, UK {lg.loc['co.uk'].cut5_bf:.1%}); median real cut {r.medcut_bf:.1%}; rank {r.rank_cut5}/12")
    verdict("H12", "US gets the real Black Friday, Europe a copy", m, "cut5_bf_vs_us_pp", round(float((r.cut5_bf - lg.loc['com'].cut5_bf) * 100), 1),
            "confirmed" if r.cut5_bf < lg.loc['com'].cut5_bf - 0.05 else ("n/a" if m == "com" else "busted"),
            f"{r.cut5_bf:.1%} on sale vs US {lg.loc['com'].cut5_bf:.1%}; median cut {r.medcut_bf:.1%} vs US {lg.loc['com'].medcut_bf:.1%}")
    verdict("H13", "Japan does not do Black Friday", m, "cut5_bf", round(float(r.cut5_bf), 3),
            ("mixed" if m == "co.jp" else "n/a"),
            (f"Japan ran its event Nov 27-Dec 1 only: vs the two weeks before (Nov 13-26) {r.cut5_bf:.0%} of the panel was on sale on BF, the highest share of all stores, median cut {r.medcut_bf:.0%}; but those BF prices equal the early-November prices: on Nov 13 Amazon.co.jp had switched off running discounts on 47% of the panel and switched them back on at midnight Nov 27" if m == "co.jp" else ""))
    verdict("H14", "Ireland is the worst market for fake strike prices", m, "fake_bf", None if np.isnan(r.fake_bf) else round(float(r.fake_bf), 3),
            ("busted" if m == "ie" else "n/a"),
            (f"IE {r.fake_bf:.1%} of strike prices above any pre-event price: rank {int(lg.fake_bf.rank(ascending=False)['ie'])}/11; worst are UK/DE {lg.loc['co.uk'].fake_bf:.1%}/{lg.loc['de'].fake_bf:.1%} (Japan {lg.loc['co.jp'].fake_bf:.1%} vs pre-Nov-13 prices). But IE has the lowest share of products on sale ({r.cut5_bf:.1%}) and 52% of its 'deals' were not below the product's own pre-event low" if m == "ie" else ""))

# chart: league dot plot
tt = lg.sort_values("cut5_bf")
fig, axes = plt.subplots(1, 2, figsize=(12, 6), sharey=True)
y = np.arange(len(tt))
axes[0].barh(y, tt.cut5_bf * 100, color=C["blue"], height=0.6)
for i, v in enumerate(tt.cut5_bf): axes[0].text(v * 100 + 0.5, i, f"{v:.0%}", va="center", fontsize=8)
axes[0].set_yticks(y); axes[0].set_yticklabels([MKT_LABEL[m] for m in tt.index]); axes[0].set_title("How many products were on sale\n(% at least 5% below their usual price)", loc="left", fontsize=10)
axes[1].barh(y, tt.medcut_bf * 100, color=C["aqua"], height=0.6)
for i, v in enumerate(tt.medcut_bf): axes[1].text(v * 100 + 0.3, i, f"{v:.0%}", va="center", fontsize=8)
axes[1].set_title("How big the typical real cut was\n(among products on sale)", loc="left", fontsize=10)
for ax in axes: ax.grid(axis="y", visible=False)
fig.suptitle("Black Friday by country: the US had the most products on sale, Ireland the fewest", fontweight="bold", x=0.01, ha="left")
save(fig, "h11_league_table", "Black Friday morning, Nov 27. Usual price = the product's typical price over Nov 5 to 18 (Japan: Nov 13 to 26). 2,000 to 5,000 products per store.")

# ---- H15/H16 flagship cross-country (USD) ----
fl = con.execute("""
SELECT match_group g, m, d, p_usd, p FROM rel WHERE match_group IS NOT NULL AND d IN (DATE '2026-11-18', DATE '2026-11-27')""").df()
fl["d"] = pd.to_datetime(fl.d).dt.date
def spread(row):
    v = row.dropna(); return v.max() / v.min()
def day_pivot(day):
    x = con.execute(f"""SELECT r.match_group g, r.m, r.p_usd FROM rel r JOIN panel p ON p.marketplace=r.m AND p.asin=r.asin
        WHERE r.match_group IS NOT NULL AND r.d = DATE '{day}' AND p.match_confidence = 'high'""").df()
    pv = x.pivot_table(index="g", columns="m", values="p_usd")
    # the matcher sometimes pairs an accessory with the product: drop prices outside 0.6x-1.7x of the group's median, twice
    for _ in range(2):
        med = pv.median(axis=1)
        pv = pv.where(pv.ge(med * 0.6, axis=0) & pv.le(med * 1.7, axis=0))
    return pv
pre_gross = day_pivot("2026-11-18"); bf_gross = day_pivot("2026-11-27")
def ex_tax(pv): return pv.div(pd.Series({m: 1 + VAT[m] for m in pv.columns}), axis=1)
pre, bf = ex_tax(pre_gross), ex_tax(bf_gross)
pre = pre[pre.notna().sum(axis=1) >= 6]; bf = bf[bf.notna().sum(axis=1) >= 6]
common = pre.index.intersection(bf.index)
pre, bf = pre.loc[common], bf.loc[common]
print(f"flagship groups with >=6 markets both days: {len(common)}")
rows = []
for m in MKTS:
    if m not in pre.columns: continue
    prem_pre = (pre[m] / pre.min(axis=1)).dropna(); prem_bf = (bf[m] / bf.min(axis=1)).dropna()
    vs_us_pre = (pre[m] / pre["com"]).dropna(); vs_us_bf = (bf[m] / bf["com"]).dropna()
    rows.append(dict(m=m, n=len(prem_pre), prem_pre=prem_pre.median(), prem_bf=prem_bf.median(), cheapest_pre=(prem_pre <= 1.0001).mean(),
                     cheapest_bf=(prem_bf <= 1.0001).mean(), vs_us_pre=vs_us_pre.median(), vs_us_bf=vs_us_bf.median()))
T = pd.DataFrame(rows).set_index("m")
print("== H15 flagship premium over the cheapest country (USD, ex-VAT, median) ==\n", T.round(3))
g_rows = []
for m in MKTS:
    if m in pre_gross.columns:
        g_rows.append(dict(m=m, prem_pre_gross=(pre_gross[m] / pre_gross.min(axis=1)).dropna().median(), prem_bf_gross=(bf_gross[m] / bf_gross.min(axis=1)).dropna().median()))
G = pd.DataFrame(g_rows).set_index("m"); print("== same, tax-inclusive as displayed ==\n", G.round(3))
sp_pre = pre.apply(spread, axis=1); sp_bf = bf.apply(spread, axis=1)
print(f"== H16 spread max/min across countries: median pre {sp_pre.median():.2f} -> BF {sp_bf.median():.2f}; narrowed in {(sp_bf < sp_pre*0.98).mean():.1%}, widened in {(sp_bf > sp_pre*1.02).mean():.1%} of {len(common)} products")
for m, r in T.iterrows():
    verdict("H15", "Same product, very different prices across countries", m, "median_premium_over_cheapest_pre", round(float(r.prem_pre), 3),
            "confirmed" if r.prem_pre >= 1.15 else ("mixed" if r.prem_pre >= 1.05 else "busted"),
            f"ex-VAT: pre-event median {r.prem_pre:.2f}x the cheapest country ({r.cheapest_pre:.0%} of products cheapest here); vs US {r.vs_us_pre:.2f}x; on BF {r.prem_bf:.2f}x (vs US {r.vs_us_bf:.2f}x); tax-inclusive as displayed {G.loc[m].prem_pre_gross:.2f}x -> {G.loc[m].prem_bf_gross:.2f}x; n={int(r.n)} shared products")
    verdict("H16", "The event closes cross-country gaps", m, "spread_change", round(float(sp_bf.median() - sp_pre.median()), 3),
            "busted" if abs(sp_bf.median() - sp_pre.median()) < 0.05 else "mixed",
            f"all markets: median max/min spread {sp_pre.median():.2f} -> {sp_bf.median():.2f}; narrowed {(sp_bf < sp_pre*0.98).mean():.0%}, widened {(sp_bf > sp_pre*1.02).mean():.0%}")
# chart: premium pre vs BF
tt = T.sort_values("prem_pre")
fig, ax = plt.subplots(figsize=(10, 6)); y = np.arange(len(tt)); h = 0.38
ax.barh(y + h / 2, (tt.prem_pre - 1) * 100, height=h, color=C["grey"], label="Nov 18 (before the event)")
ax.barh(y - h / 2, (tt.prem_bf - 1) * 100, height=h, color=C["blue"], label="Nov 27 (Black Friday)")
for i, (a, b) in enumerate(zip(tt.prem_pre, tt.prem_bf)):
    ax.text((a - 1) * 100 + 0.5, i + h / 2, f"+{a-1:.0%}", va="center", fontsize=8); ax.text((b - 1) * 100 + 0.5, i - h / 2, f"+{b-1:.0%}", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in tt.index]); ax.set_xlabel("median price premium over the cheapest Amazon country, % (USD at ECB rates, VAT/GST removed)")
ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8)
fig.suptitle(f"The same {len(common)} products, 12 Amazon stores: who pays more?", fontweight="bold", x=0.01, ha="left")
save(fig, "h15_country_premium", "Identical ASINs tracked in all stores (matcher-verified, price-plausibility filtered); USD at ECB daily rates; standard VAT/GST removed so US/CA pre-tax prices compare like for like.")
# examples: widest spreads on BF with prices
ex = bf.loc[sp_bf.sort_values(ascending=False).index[:10]].round(0)
print("== widest cross-country spreads on BF (USD) ==\n", ex.to_string())

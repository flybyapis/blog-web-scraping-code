"""Group D: H17-H21 what gets discounted (strata, Amazon devices, categories, price bands, demand)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect()
for h in ["H17", "H18", "H19", "H20", "H21"]: reset_verdicts(h)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
bf = con.execute("""
SELECT r.m, r.asin, r.r, 1-r.r cut, (r.r<=0.95)::INT on_sale, coalesce(r.stratum,'late_add') stratum, r.bf_category cat, r.price_band band,
       pre.blm blm_pre, pre.bsr_main bsr_pre, pre.reviews_count rev_pre, pre.offers offers_pre
FROM rel r LEFT JOIN j1 pre ON pre.m=r.m AND pre.asin=r.asin AND pre.d=DATE '2026-11-18'
WHERE r.d = DATE '2026-11-27'""").df()
# H17 strata
s = bf.groupby(["m", "stratum"]).agg(n=("asin", "size"), on_sale=("on_sale", "mean"), medcut=("cut", lambda x: x[x >= 0.05].median())).reset_index()
pv = s.pivot(index="m", columns="stratum", values="on_sale").reindex(MKTS)
print("== H17 share on sale by stratum ==\n", pv.round(3))
print(s.pivot(index="m", columns="stratum", values="n").reindex(MKTS))
for m in MKTS:
    r = pv.loc[m]
    diff = (r.get("long_tail", np.nan) - r.get("bestseller", np.nan)) * 100
    verdict("H17", "Bestsellers get the smallest cuts, long tail the biggest", m, "on_sale_longtail_minus_bestseller_pp", round(float(diff), 1),
            "confirmed" if diff >= 5 else ("busted" if diff <= -5 else "mixed"),
            f"share on sale: bestsellers {r.get('bestseller', np.nan):.1%}, long tail {r.get('long_tail', np.nan):.1%}, early deals {r.get('early_deal', np.nan):.1%}, late-added deals {r.get('late_add', np.nan):.1%}, flagship {r.get('flagship', np.nan):.1%}")
# H18 amazon devices
dv = bf.assign(dev=bf.cat == "amazon_devices").groupby(["m", "dev"]).agg(n=("asin", "size"), on_sale=("on_sale", "mean"), medcut=("cut", lambda x: x[x >= 0.05].median())).reset_index()
pv = dv.pivot(index="m", columns="dev", values=["n", "on_sale", "medcut"]).reindex(MKTS)
print("== H18 Amazon devices vs rest ==\n", pv.round(3))
for m in MKTS:
    r = pv.loc[m]
    try:
        d1 = (r[("on_sale", True)] - r[("on_sale", False)]) * 100; c1 = r[("medcut", True)]; c0 = r[("medcut", False)]; n = r[("n", True)]
    except KeyError:
        continue
    verdict("H18", "Amazon's own devices get the deepest cuts", m, "devices_on_sale_minus_rest_pp", round(float(d1), 1),
            "confirmed" if d1 >= 15 and c1 > c0 else ("mixed" if d1 >= 5 else "busted"),
            f"devices ({int(n)}): {r[('on_sale', True)]:.0%} on sale, median cut {c1:.0%}; rest: {r[('on_sale', False)]:.0%}, {c0:.0%}")
# H19 categories: heatmap share on sale
ct = bf.groupby(["m", "cat"]).agg(n=("asin", "size"), on_sale=("on_sale", "mean"), medcut=("cut", lambda x: x[x >= 0.05].median())).reset_index()
hm = ct.pivot(index="cat", columns="m", values="on_sale").reindex(columns=MKTS)
hm = hm.loc[hm.mean(axis=1).sort_values(ascending=False).index]
print("== H19 share on sale by category ==\n", hm.round(2))
hm2 = ct.pivot(index="cat", columns="m", values="medcut").reindex(columns=MKTS).loc[hm.index]
print("== H19 median cut by category (on-sale products) ==\n", hm2.round(2))
for m in MKTS:
    col = hm[m].dropna().sort_values(ascending=False)
    el = hm.loc[["electronics", "computers", "phones"], m].mean(); other = hm.loc[["toys", "home_kitchen", "beauty"], m].mean()
    verdict("H19", "Electronics are discounted more than toys/home/beauty", m, "electronics_minus_others_pp", round(float((el - other) * 100), 1),
            "confirmed" if el - other >= 5 else ("busted" if el - other <= -5 else "mixed"),
            f"top: {col.index[0]} {col.iloc[0]:.0%}, {col.index[1]} {col.iloc[1]:.0%}; bottom: {col.index[-1]} {col.iloc[-1]:.0%}; electronics/computers/phones avg {el:.0%} vs toys/home/beauty {other:.0%}")
fig, ax = plt.subplots(figsize=(12, 6.5))
im = ax.imshow(hm.values * 100, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", SEQ), aspect="auto", vmin=0, vmax=80)
ax.set_xticks(range(len(MKTS))); ax.set_xticklabels([MKT_LABEL[m] for m in MKTS], rotation=45, ha="right")
ax.set_yticks(range(len(hm))); ax.set_yticklabels([c.replace("_", " ") for c in hm.index]); ax.grid(False)
for i in range(len(hm)):
    for j in range(len(MKTS)):
        v = hm.values[i, j]
        if not np.isnan(v): ax.text(j, i, f"{v*100:.0f}", ha="center", va="center", fontsize=8, color="white" if v > 0.45 else C["text"])
fig.colorbar(im, ax=ax, shrink=0.6, label="% on sale (at least 5% below usual price)")
fig.suptitle("Black Friday was not just electronics: every category went on sale", fontweight="bold", x=0.01, ha="left")
ax.set_title("Each square: % of the products we tracked in that category and store that were on sale on Black Friday. Darker = more on sale.", loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "h19_category_heatmap", "Categories are Amazon's own Black Friday categories. Usual price = the product's typical price over Nov 5 to 18.")
# H20 price bands
pb = bf.groupby(["m", "band"]).agg(n=("asin", "size"), on_sale=("on_sale", "mean"), medcut=("cut", lambda x: x[x >= 0.05].median())).reset_index()
order = ["<25", "25-100", "100-500", ">500"]
pv1 = pb.pivot(index="m", columns="band", values="on_sale").reindex(MKTS)[order]; pv2 = pb.pivot(index="m", columns="band", values="medcut").reindex(MKTS)[order]
print("== H20 share on sale by price band ==\n", pv1.round(3)); print("== H20 median cut by price band ==\n", pv2.round(3))
for m in MKTS:
    verdict("H20", "Cheap products get bigger % cuts than expensive ones", m, "medcut_lt25_minus_gt100_pp", round(float((pv2.loc[m, "<25"] - pv2.loc[m, "100-500"]) * 100), 1),
            "confirmed" if pv2.loc[m, "<25"] - pv2.loc[m, "100-500"] >= 0.03 else ("busted" if pv2.loc[m, "<25"] - pv2.loc[m, "100-500"] <= -0.03 else "mixed"),
            f"median cut <25: {pv2.loc[m, '<25']:.0%}, 25-100: {pv2.loc[m, '25-100']:.0%}, 100-500: {pv2.loc[m, '100-500']:.0%}, >500: {pv2.loc[m, '>500']:.0%}; share on sale <25 {pv1.loc[m, '<25']:.0%} vs 100-500 {pv1.loc[m, '100-500']:.0%}")
# H21 demand: pre-event bought_last_month and BSR by on-sale status
dm = bf.groupby(["m", "on_sale"]).agg(n=("asin", "size"), blm=("blm_pre", "median"), blm_cov=("blm_pre", lambda x: x.notna().mean()), bsr=("bsr_pre", "median"), rev=("rev_pre", "median")).reset_index()
pv = dm.pivot(index="m", columns="on_sale", values=["blm", "bsr", "rev", "blm_cov"]).reindex(MKTS)
print("== H21 pre-event demand signals, not on sale (0) vs on sale (1) ==\n", pv.round(1))
for m in MKTS:
    r = pv.loc[m]
    b0, b1 = r[("blm", 0)], r[("blm", 1)]; s0, s1 = r[("bsr", 0)], r[("bsr", 1)]
    verdict("H21", "Discounted products are the ones nobody bought", m, "blm_on_sale_over_not", None if pd.isna(b0) or b0 == 0 else round(float(b1 / b0), 2),
            "busted" if (not pd.isna(b1) and not pd.isna(b0) and b1 >= b0) else ("confirmed" if (not pd.isna(b1) and b1 < b0 * 0.7) else "mixed"),
            f"median 'bought last month' before the event: on-sale {b1} vs not {b0} (coverage {r[('blm_cov', 1)]:.0%}); median BSR on-sale {s1} vs not {s0}; median reviews {r[('rev', 1)]} vs {r[('rev', 0)]}")

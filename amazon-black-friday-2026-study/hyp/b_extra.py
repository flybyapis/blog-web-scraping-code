"""B angles: B1 Dec 1 deal wave, B2 early deals cut twice, B3 deals-page badge vs real, B4 deal rank vs real,
B5 sponsored share, B6 rank/bought lift, B7 review growth, B8 autocomplete terms, B9 purchase limits,
B10 seller concentration on deals, B11 rebound so far."""
import sys, os, re, collections; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, numpy as np
from common import *
style(); con = connect()
for h in [f"B{i}" for i in range(1, 12)]: reset_verdicts(h)
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 200)
def fix_d(df, c="d"): df[c] = pd.to_datetime(df[c]).dt.date; return df

# ---------------------------------------------------------------- B1 Dec 1 deal wave
first = con.execute("""
WITH f AS (SELECT marketplace m, deal_id, asin, min(ts_utc)::DATE d0, max(ts_utc)::DATE d1 FROM deal GROUP BY 1,2,3)
SELECT m, d0 d, count(DISTINCT deal_id) n FROM f GROUP BY 1,2 ORDER BY 1,2""").df(); fix_d(first)
wave = con.execute("""
WITH f AS (SELECT marketplace m, deal_id, asin, min(ts_utc)::DATE d0 FROM deal GROUP BY 1,2,3),
 ev AS (SELECT DISTINCT marketplace m, asin FROM deal WHERE ts_utc::DATE BETWEEN DATE '2026-11-20' AND DATE '2026-11-30'),
 nw AS (SELECT m, asin, deal_id FROM f WHERE d0 = DATE '2026-12-01'),
 dec1 AS (SELECT marketplace m, asin, max(discount_percentage) badge FROM deal WHERE ts_utc::DATE = DATE '2026-12-01' GROUP BY 1,2)
SELECT nw.m, count(DISTINCT nw.deal_id) new_deals, count(DISTINCT nw.asin) new_asins,
  avg((ev.asin IS NOT NULL)::INT) was_event_deal,
  avg((r.asin IS NOT NULL)::INT) in_panel,
  avg(CASE WHEN r.asin IS NOT NULL THEN (r.r<=0.95)::INT END) panel_on_sale_dec1,
  median(CASE WHEN r.asin IS NOT NULL THEN 1-r.r END) panel_real_cut_dec1,
  median(CASE WHEN r.asin IS NOT NULL THEN dec1.badge END) panel_badge_dec1,
  avg(CASE WHEN r.asin IS NOT NULL THEN (r.r>=1.02)::INT END) panel_dearer_dec1
FROM nw LEFT JOIN ev USING (m, asin)
LEFT JOIN rel r ON r.m=nw.m AND r.asin=nw.asin AND r.d=DATE '2026-12-01'
LEFT JOIN dec1 ON dec1.m=nw.m AND dec1.asin=nw.asin
GROUP BY 1""").df().set_index("m").reindex(MKTS)
print("== B1 Dec 1 deal wave ==\n", wave.round(3))
for m, r in wave.iterrows():
    if pd.isna(r.new_deals): continue
    verdict("B1", "Black Friday ended, the deals page didn't", m, "new_deals_dec1", int(r.new_deals),
            "confirmed" if r.new_deals >= 500 else ("mixed" if r.new_deals >= 150 else "busted"),
            f"{int(r.new_deals)} deals first seen Dec 1 ({r.was_event_deal:.0%} of their products had already been deals Nov 20-30); of the {r.in_panel:.0%} in our panel, {r.panel_on_sale_dec1:.0%} were >=5% below their pre-event price on Dec 1 (median real change {r.panel_real_cut_dec1:+.0%}, median badge {r.panel_badge_dec1:.0f}%), {r.panel_dearer_dec1:.0%} were dearer")
fig, axes = facet_grid()
for ax, m in zip(axes, MKTS):
    g = first[(first.m == m) & (first.d >= BASE_START)]
    ax.bar(pd.to_datetime(g.d), g.n, color=C["blue"], width=0.8)
    ax.axvline(pd.Timestamp(BF_DAY), color=C["orange"], lw=1.2, ls="--"); ax.set_title(MKT_LABEL[m], loc="left")
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[5, 12, 19, 27])); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d")); ax.tick_params(axis="x", labelrotation=45, labelsize=8)
fig.suptitle("New deals appearing on the deals page, per day", fontweight="bold", x=0.01, ha="left")
save(fig, "b01_new_deals_per_day", "A deal counts on the first day it appears in any 3-hourly sweep of the deals page (top ~500, two sorts). Dashed = Black Friday.")

# ---------------------------------------------------------------- B2 early deals cut twice
ed = con.execute("""
WITH early AS (SELECT m, asin, median(p) p_early FROM j1 WHERE d BETWEEN DATE '2026-11-01' AND DATE '2026-11-04' AND stratum='early_deal' GROUP BY 1,2 HAVING count(*)>=2),
 bf AS (SELECT m, asin, p p_bf, pmed FROM rel WHERE d=DATE '2026-11-27' AND stratum='early_deal')
SELECT m, count(*) n, avg((p_early < pmed*0.95)::INT) was_deal_early, median(p_early/pmed) early_idx,
  avg(CASE WHEN p_early < pmed*0.95 THEN (p_bf < p_early*0.98)::INT END) bf_cheaper_than_early,
  avg(CASE WHEN p_early < pmed*0.95 THEN (abs(p_bf/p_early-1) <= 0.02)::INT END) bf_same_as_early,
  avg(CASE WHEN p_early < pmed*0.95 THEN (p_bf > p_early*1.02)::INT END) bf_dearer_than_early,
  median(CASE WHEN p_early < pmed*0.95 THEN p_bf/p_early END) bf_over_early
FROM early JOIN bf USING (m, asin) GROUP BY 1""").df().set_index("m").reindex(MKTS)
print("== B2 early deals ==\n", ed.round(3))
for m, r in ed.iterrows():
    verdict("B2", "The early-November deal was the real deal", m, "bf_dearer_than_early_share", round(float(r.bf_dearer_than_early), 3),
            "confirmed" if r.bf_dearer_than_early >= 0.4 else ("mixed" if r.bf_dearer_than_early >= 0.2 else "busted"),
            f"of {int(r.n)} 'early deal' products, {r.was_deal_early:.0%} were >=5% cheaper on Nov 1-4 than in the Nov 5-18 baseline; among those, on BF {r.bf_cheaper_than_early:.0%} were cheaper than in early Nov, {r.bf_same_as_early:.0%} the same, {r.bf_dearer_than_early:.0%} dearer (median BF/early-Nov {r.bf_over_early:.2f})")
idx = con.execute("""SELECT m, d, coalesce(stratum,'late_add') s, median(r) idx, avg((r<=0.95)::INT) on_sale FROM rel WHERE stratum IN ('early_deal','bestseller') GROUP BY 1,2,3 ORDER BY 1,2""").df(); fix_d(idx)
fig, axes = facet_grid()
for ax, m in zip(axes, MKTS):
    for s, c in [("early_deal", C["orange"]), ("bestseller", C["blue"])]:
        g = idx[(idx.m == m) & (idx.s == s)]
        ax.plot(pd.to_datetime(g.d), g.on_sale * 100, color=c, lw=2, label=s.replace("_", " "))
    ax.axvline(pd.Timestamp(BF_DAY), color=C["grey"], lw=1, ls="--"); ax.set_title(MKT_LABEL[m], loc="left"); ax.set_ylim(0, 100)
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[1, 8, 15, 22, 29])); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d")); ax.tick_params(axis="x", labelrotation=45, labelsize=8)
axes[0].legend(fontsize=8, loc="upper left")
fig.supylabel("% of products >=5% below own Nov 5-18 median")
fig.suptitle("Early-November deals: cut, raised, cut again", fontweight="bold", x=0.01, ha="left")
save(fig, "b02_early_deals", "Early deals = 500 products per store sampled from the deals page on Nov 1-4. Bestsellers for comparison.")

# ---------------------------------------------------------------- B3 deals-page badge vs real / B4 rank vs real
dl = con.execute("""
WITH d AS (SELECT marketplace m, asin, min(position) pos, max(discount_percentage) badge, max(original_price_value) op, min(price_value) dp
           FROM deal WHERE ts_utc::DATE = DATE '2026-11-27' AND sort='default' AND category_filter IS NULL GROUP BY 1,2)
SELECT d.m, d.asin, d.pos, d.badge, d.op, d.dp, r.r, 1-r.r real_cut, r.pmax, r.pmed, r.stratum
FROM d JOIN rel r ON r.m=d.m AND r.asin=d.asin AND r.d=DATE '2026-11-27'""").df()
dl["badge_f"] = dl.badge / 100
dl["bucket"] = pd.cut(dl.pos, [0, 50, 100, 200, 1000], labels=["1-50", "51-100", "101-200", "201+"])
rows = []
for m in MKTS:
    g = dl[dl.m == m]
    if len(g) < 30: continue
    sp = g[["pos", "real_cut"]].corr(method="spearman").iloc[0, 1]; sb = g[["pos", "badge_f"]].corr(method="spearman").iloc[0, 1]
    bb = g.groupby("bucket", observed=True).agg(real=("real_cut", "median"), badge=("badge_f", "median"), n=("asin", "size"))
    rows.append(dict(m=m, n=len(g), badge_med=g.badge_f.median(), real_med=g.real_cut.median(), gap_pp=(g.badge_f - g.real_cut).median() * 100,
                     badge_double=((g.badge_f >= 2 * g.real_cut) & (g.badge_f > 0)).mean(), not_on_sale=(g.real_cut < 0.05).mean(),
                     op_above_max=(g.op > g.pmax * 1.005).mean(), rho_real=sp, rho_badge=sb,
                     real_top50=bb.real.get("1-50", np.nan), real_201=bb.real.get("201+", np.nan), badge_top50=bb.badge.get("1-50", np.nan), badge_201=bb.badge.get("201+", np.nan)))
T = pd.DataFrame(rows).set_index("m")
print("== B3/B4 deals page on BF (products also in panel) ==\n", T.round(3))
for m, r in T.iterrows():
    verdict("B3", "Deals-page badge vs real cut", m, "badge_minus_real_pp", round(float(r.gap_pp), 1),
            "busted" if r.gap_pp >= 5 else ("mixed" if r.gap_pp >= 2 else "confirmed"),
            f"{int(r.n)} deals-page products in panel on BF: median badge {r.badge_med:.0%}, median real cut {r.real_med:.0%}; badge >= 2x real for {r.badge_double:.0%}; {r.not_on_sale:.0%} not even 5% below their pre-event price; {r.op_above_max:.0%} of deal reference prices above any pre-event price")
    verdict("B4", "Top deal slots go to the biggest badge, not the biggest saving", m, "spearman_pos_real", round(float(r.rho_real), 3),
            "confirmed" if (r.rho_real > -0.1 and r.rho_badge < -0.15) else ("busted" if r.rho_real < -0.15 else "mixed"),
            f"rank vs real cut rho={r.rho_real:+.2f}, rank vs badge rho={r.rho_badge:+.2f}; median real cut top 50: {r.real_top50:.0%} vs rank 201+: {r.real_201:.0%}; badge top 50 {r.badge_top50:.0%} vs 201+ {r.badge_201:.0%}")
tt = T.sort_values("badge_med")
fig, ax = plt.subplots(figsize=(10, 6)); y = np.arange(len(tt)); h = 0.38
ax.barh(y + h / 2, tt.badge_med * 100, height=h, color=C["orange"], label="the badge (what the Deals page said)")
ax.barh(y - h / 2, tt.real_med * 100, height=h, color=C["blue"], label="the real saving (vs the product's usual price)")
for i, (a, b) in enumerate(zip(tt.badge_med, tt.real_med)):
    ax.text(a * 100 + 0.5, i + h / 2, f"{a:.0%}", va="center", fontsize=8); ax.text(b * 100 + 0.5, i - h / 2, f"{b:.0%}", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels([MKT_LABEL[m] for m in tt.index]); ax.set_xlabel("typical discount on Black Friday"); ax.grid(axis="y", visible=False); ax.legend(loc="lower right", fontsize=8)
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
fig.suptitle("Amazon's Deals page: big badges, much smaller real savings in most stores", fontweight="bold", x=0.01, ha="left")
ax.set_title("Products on Amazon's Black Friday Deals page on Nov 27. Orange: the badge. Blue: what you really saved.", loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "b03_deals_badge_vs_real", "Usual price = the product's typical price over Nov 5 to 18. Only deals we were also tracking every day (83 to 150 per store).")

# ---------------------------------------------------------------- B5 sponsored share
sp = con.execute("""SELECT marketplace m, ts_utc::DATE d, avg((is_sponsored = true)::INT) sponsored, count(*) n FROM listing GROUP BY 1,2 ORDER BY 1,2""").df(); fix_d(sp)
rows = []
for m in MKTS:
    g = sp[sp.m == m].set_index("d")
    s, e = EVENT[m]
    pre = g.loc[(g.index >= BASE_START) & (g.index <= BASE_END)].sponsored.mean(); ev = g.loc[(g.index >= s) & (g.index <= e)].sponsored.mean()
    rows.append(dict(m=m, pre=pre, event=ev, bf=g.loc[BF_DAY].sponsored if BF_DAY in g.index else np.nan))
S = pd.DataFrame(rows).set_index("m"); print("== B5 sponsored share of listing slots ==\n", S.round(3))
for m, r in S.iterrows():
    verdict("B5", "Ads took more of the Black Friday pages", m, "sponsored_event_minus_pre_pp", round(float((r.event - r.pre) * 100), 1),
            "confirmed" if r.event - r.pre >= 0.03 else ("busted" if r.event - r.pre <= 0.0 else "mixed"),
            f"sponsored slots on the hub listing pages: {r.pre:.1%} pre-event -> {r.event:.1%} during the event (BF {r.bf:.1%})")
fig, axes = facet_grid()
for ax, m in zip(axes, MKTS):
    g = sp[(sp.m == m) & (sp.d >= BASE_START)]
    ax.plot(pd.to_datetime(g.d), g.sponsored * 100, color=C["blue"], lw=2); ax.axvline(pd.Timestamp(BF_DAY), color=C["orange"], lw=1.2, ls="--"); ax.set_title(MKT_LABEL[m], loc="left")
    ax.xaxis.set_major_locator(matplotlib.dates.DayLocator(bymonthday=[5, 12, 19, 27])); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %d")); ax.tick_params(axis="x", labelrotation=45, labelsize=8)
fig.supylabel("% of listing slots that are sponsored"); fig.suptitle("Sponsored products on Amazon's Black Friday category pages", fontweight="bold", x=0.01, ha="left")
save(fig, "b05_sponsored_share", "Daily crawl of the Black Friday hub category listings (J6), all positions.")

# ---------------------------------------------------------------- B6 rank / bought lift, B7 reviews
lift = con.execute("""
SELECT a.m, (b.r<=0.95)::INT on_sale, count(*) n,
  median(ln(c.bsr_main::DOUBLE/a.bsr_main)) bsr_logratio, avg((c.bsr_main < a.bsr_main)::INT) bsr_improved,
  median(CASE WHEN a.blm>0 THEN c2.blm::DOUBLE/a.blm END) blm_ratio, avg(CASE WHEN a.blm>0 THEN (c2.blm > a.blm)::INT END) blm_up,
  median(CASE WHEN a.reviews_count>0 THEN (c2.reviews_count - a.reviews_count)::DOUBLE/a.reviews_count END) rev_growth
FROM rel a JOIN rel b ON a.m=b.m AND a.asin=b.asin AND b.d=DATE '2026-11-27'
JOIN rel c ON a.m=c.m AND a.asin=c.asin AND c.d=DATE '2026-11-30'
JOIN rel c2 ON a.m=c2.m AND a.asin=c2.asin AND c2.d=DATE '2026-12-02'
WHERE a.d=DATE '2026-11-18' AND a.bsr_main IS NOT NULL AND c.bsr_main IS NOT NULL GROUP BY 1,2 ORDER BY 1,2""").df()
pv = lift.pivot(index="m", columns="on_sale", values=["n", "bsr_improved", "bsr_logratio", "blm_up", "blm_ratio", "rev_growth"]).reindex(MKTS)
print("== B6/B7 demand lift Nov 18 -> Nov 30 (BSR) / Dec 2 (bought, reviews), not on sale (0) vs on sale (1) ==\n", pv.round(3))
for m in MKTS:
    r = pv.loc[m]
    try: d = (r[("bsr_improved", 1)] - r[("bsr_improved", 0)]) * 100
    except KeyError: continue
    verdict("B6", "The shallow cuts still moved units (rank/bought lift)", m, "bsr_improved_on_sale_minus_not_pp", round(float(d), 1),
            "confirmed" if d >= 10 else ("mixed" if d >= 3 else "busted"),
            f"bestseller rank improved Nov 18->Nov 30 for {r[('bsr_improved', 1)]:.0%} of on-sale products vs {r[('bsr_improved', 0)]:.0%} of the rest; 'bought last month' rose for {r[('blm_up', 1)]:.0%} vs {r[('blm_up', 0)]:.0%}")
    verdict("B7", "Reviews grew faster for discounted products", m, "rev_growth_on_sale", round(float(r[("rev_growth", 1)]), 4),
            "mixed" if r[("rev_growth", 1)] > r[("rev_growth", 0)] else "busted",
            f"median review growth Nov 18->Dec 2: on-sale {r[('rev_growth', 1)]:.1%} vs not {r[('rev_growth', 0)]:.1%}")

# ---------------------------------------------------------------- B8 autocomplete terms
ac = con.execute("""SELECT marketplace m, ts_utc::DATE d, suggestion FROM autocomplete WHERE rank <= 5""").df(); fix_d(ac)
stop = {"black", "friday", "deals", "deal", "sale", "sales", "offers", "2026", "de", "la", "el", "en", "del", "il", "di", "der", "die", "und", "for", "the", "and", "pour", "les", "le", "ofertas", "angebote", "offerte", "offres", "oferta", "ブラックフライデー", "セール"}
top = {}
for m in MKTS:
    g = ac[(ac.m == m) & (ac.d.between(dt.date(2026, 11, 24), dt.date(2026, 11, 30)))]
    words = collections.Counter(w for s in g.suggestion for w in re.findall(r"[\w\-']+", s.lower()) if w not in stop and len(w) > 2)
    top[m] = words.most_common(8)
    verdict("B8", "What shoppers typed next to 'black friday'", m, None, None, "mixed", "top terms Nov 24-30: " + ", ".join(f"{w} ({c})" for w, c in top[m]))
print("== B8 top autocomplete terms (event week) ==")
for m in MKTS: print(m, top[m])

# ---------------------------------------------------------------- B9 purchase limits
lim = con.execute("""
WITH per AS (SELECT marketplace m, asin, bool_or(is_seller_limit) limited, min(CASE WHEN is_seller_limit THEN stock END) lim FROM stock WHERE stock_status='ok' GROUP BY 1,2)
SELECT m, count(*) n, avg(limited::INT) share_limited, median(lim) med_limit, avg((lim<=2)::INT) lim_le2, avg((lim<=5)::INT) lim_le5 FROM per GROUP BY 1""").df().set_index("m").reindex(MKTS)
print("== B9 purchase limits on tracked deals ==\n", lim.round(3))
for m, r in lim.iterrows():
    verdict("B9", "Deals carry per-customer purchase limits", m, "share_limited", round(float(r.share_limited), 3),
            "confirmed" if r.share_limited >= 0.5 else ("mixed" if r.share_limited >= 0.25 else "busted"),
            f"{r.share_limited:.0%} of {int(r.n)} tracked deals showed a per-customer limit at some check; median limit {r.med_limit:.0f} units, {r.lim_le2:.0%} limited to 2 or fewer")
fig, ax = plt.subplots(figsize=(10, 5.5)); tt = lim.sort_values("share_limited")
ax.barh([MKT_LABEL[m] for m in tt.index], tt.share_limited * 100, color=C["blue"], height=0.6)
for i, v in enumerate(tt.share_limited): ax.text(v * 100 + 0.3, i, f"{v:.0%}", va="center", fontsize=8)
ax.set_xlabel("% of the deals we checked with a \"max per customer\" limit"); ax.grid(axis="y", visible=False)
fig.suptitle("Many Black Friday deals limited how many you could buy", fontweight="bold", x=0.01, ha="left")
ax.set_title("Share of deals that showed a per-customer limit (typically 5 units)", loc="left", fontsize=9, fontweight="normal", color=C["text2"])
save(fig, "b09_purchase_limits", "50 deals per store checked every 2 hours, Nov 20 to Dec 1.")

# ---------------------------------------------------------------- B10 seller concentration on deals
sc = con.execute("""
WITH s AS (SELECT marketplace m, asin, coalesce(seller_name, 'Amazon') seller FROM stock WHERE stock_status='ok' GROUP BY 1,2,3),
 per AS (SELECT m, seller, count(DISTINCT asin) n FROM s GROUP BY 1,2),
 tot AS (SELECT m, sum(n) t FROM per GROUP BY 1)
SELECT per.m, seller, n, n/t share FROM per JOIN tot USING (m) ORDER BY m, n DESC""").df()
rows = []
for m in MKTS:
    g = sc[sc.m == m]
    if g.empty: continue
    amz = g[g.seller.str.lower().str.startswith("amazon")].share.sum()
    top5 = g[~g.seller.str.lower().str.startswith("amazon")].head(5)
    rows.append(dict(m=m, sellers=len(g), amazon=amz, top5_share=top5.share.sum(), top5=", ".join(f"{s} {v:.0%}" for s, v in zip(top5.seller, top5.share))))
SC = pd.DataFrame(rows).set_index("m"); print("== B10 sellers on tracked deals ==\n", SC)
for m, r in SC.iterrows():
    verdict("B10", "A few sellers own the deals", m, "top5_third_party_share", round(float(r.top5_share), 3),
            "busted" if r.top5_share < 0.25 else ("mixed" if r.top5_share < 0.5 else "confirmed"),
            f"{int(r.sellers)} distinct sellers on tracked deals; Amazon itself {r.amazon:.0%}; top 5 third parties {r.top5_share:.0%}: {r.top5}")

# ---------------------------------------------------------------- B11 rebound so far
rb = con.execute("""SELECT m, d, median(r) idx, avg((r<=0.95)::INT) on_sale, avg((r>=1.02)::INT) dearer FROM rel WHERE d >= DATE '2026-11-28' GROUP BY 1,2 ORDER BY 1,2""").df(); fix_d(rb)
print("== B11 post-event so far ==\n", rb.pivot(index="d", columns="m", values="on_sale").round(3).to_string())
for m in MKTS:
    g = rb[rb.m == m]; last = g.iloc[-1]
    verdict("B11", "Post-event rebound (update on Dec 16)", m, "on_sale_last_day", round(float(last.on_sale), 3), "mixed",
            f"as of {last.d}: {last.on_sale:.0%} still >=5% below pre-event, {last.dearer:.0%} >=2% above; to be re-run on the Dec 15 export")

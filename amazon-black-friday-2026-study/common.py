"""Shared definitions for the Amazon Black Friday 2026 study analysis.

Every hypothesis script imports from here so windows, baselines and FX are identical.
Build the DuckDB file once:  python common.py --build
"""
import json, os, sys, datetime as dt
import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "study.duckdb")
DATA = os.path.join(HERE, "data")
CHARTS = os.path.join(HERE, "charts")
RESULTS = os.path.join(HERE, "results", "verdicts.jsonl")

# ---- Definitions (methodology box) -----------------------------------------
BASE_START, BASE_END = dt.date(2026, 11, 5), dt.date(2026, 11, 18)
# per-market baseline: "the two weeks before the store's own event".
# co.jp: event Nov 27 -> baseline Nov 13-26 (on Nov 13 Amazon.co.jp switched off running discounts on 47 % of
# the panel; the early-November discounted prices are analysed separately in the Japan section).
# com.au: event pricing started Nov 17 -> baseline Nov 5-16.
BASE_START_M = {"co.jp": dt.date(2026, 11, 13)}
BASE_END_M = {"co.jp": dt.date(2026, 11, 26), "com.au": dt.date(2026, 11, 16)}
BASE_MIN_DAYS = 9
BASE_MIN_DAYS_M = {"co.jp": 9, "com.au": 8}
BF_DAY = dt.date(2026, 11, 27)
CYBER_MONDAY = dt.date(2026, 11, 30)
CUT_THRESHOLD = 0.05          # "real cut" = >= 5 % below own baseline median
UP_THRESHOLD = 0.02           # "more expensive" = >= 2 % above own baseline median
# Event windows (first/last day the event pricing was observed at 06:00 UTC)
EVENT = {m: (dt.date(2026, 11, 19), dt.date(2026, 11, 30)) for m in
         ["de", "co.uk", "fr", "es", "it", "pl", "se", "ie", "co.jp", "com.au"]}
EVENT.update({"com": (dt.date(2026, 11, 20), dt.date(2026, 12, 1)),
              "ca": (dt.date(2026, 11, 20), dt.date(2026, 12, 1)),
              "com.au": (dt.date(2026, 11, 17), dt.date(2026, 11, 30)),
              "co.jp": (dt.date(2026, 11, 27), dt.date(2026, 12, 1))})
MKTS = ["com", "ca", "co.uk", "de", "fr", "es", "it", "ie", "pl", "se", "co.jp", "com.au"]
MKT_LABEL = {"com": "US", "ca": "Canada", "co.uk": "UK", "de": "Germany", "fr": "France",
             "es": "Spain", "it": "Italy", "ie": "Ireland", "pl": "Poland", "se": "Sweden",
             "co.jp": "Japan", "com.au": "Australia"}
CURRENCY = {"com": "USD", "ca": "CAD", "co.uk": "GBP", "de": "EUR", "fr": "EUR", "es": "EUR",
            "it": "EUR", "ie": "EUR", "pl": "PLN", "se": "SEK", "co.jp": "JPY", "com.au": "AUD"}
NO_STRIKE = {"com.au"}        # parser gap: no original_price
# Standard VAT / GST rate included in the displayed price (US and Canada show pre-tax prices)
VAT = {"com": 0.0, "ca": 0.0, "co.uk": 0.20, "de": 0.19, "fr": 0.20, "es": 0.21, "it": 0.22, "ie": 0.23,
       "pl": 0.23, "se": 0.25, "co.jp": 0.10, "com.au": 0.10}

# ---- Chart style (dataviz reference palette) --------------------------------
C = {"blue": "#257de0", "orange": "#f47230", "aqua": "#00b894", "yellow": "#f2a600",
     "magenta": "#ee7fac", "green": "#008a17", "violet": "#6a4ce2", "red": "#ec4647",
     "grey": "#bdbdbd", "text": "#191919", "text2": "#666666", "grid": "#e6e6e6"}
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

def style():
    plt.rcParams.update({
        "figure.dpi": 150, "savefig.dpi": 200, "font.family": "DejaVu Sans", "font.size": 10,
        "axes.edgecolor": C["grid"], "axes.linewidth": 0.8, "axes.grid": True,
        "grid.color": C["grid"], "grid.linewidth": 0.6, "axes.spines.top": False,
        "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 11,
        "axes.labelcolor": C["text2"], "xtick.color": C["text2"], "ytick.color": C["text2"],
        "text.color": C["text"], "legend.frameon": False, "figure.facecolor": "white",
    })

def save(fig, name, caption=None):
    fig.tight_layout()
    if caption:
        fig.text(0.01, 0.005, caption, fontsize=7.5, color=C["text2"], ha="left", va="bottom")
    p = os.path.join(CHARTS, name)
    fig.savefig(p + ".png", bbox_inches="tight")
    fig.savefig(p + ".svg", bbox_inches="tight")
    plt.close(fig)
    print("chart:", os.path.relpath(p + ".png", HERE))

def facet_grid(n=12, ncols=4, figsize=(13, 8.5)):
    nrows = -(-n // ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize, sharex=True, sharey=True)
    return fig, axes.flatten()

# ---- Verdict log -----------------------------------------------------------
def verdict(hid, title, marketplace, metric, value, verdict, note=""):
    os.makedirs(os.path.dirname(RESULTS), exist_ok=True)
    rec = dict(h=hid, title=title, m=marketplace, metric=metric, value=value,
               verdict=verdict, note=note, ts=dt.datetime.utcnow().isoformat(timespec="seconds"))
    with open(RESULTS, "a") as f:
        f.write(json.dumps(rec, default=str) + "\n")

def reset_verdicts(hid):
    if not os.path.exists(RESULTS):
        return
    keep = [l for l in open(RESULTS) if json.loads(l)["h"] != hid]
    open(RESULTS, "w").writelines(keep)

# ---- Database --------------------------------------------------------------
def connect(read_only=True):
    con = duckdb.connect(DB, read_only=read_only)
    con.execute("SET threads TO 6")
    return con

def build():
    if os.path.exists(DB):
        os.remove(DB)
    con = duckdb.connect(DB)
    def load(name, **kw):
        opts = ", ".join([f"{k}={v}" for k, v in kw.items()])
        con.execute(f"CREATE TABLE {name} AS SELECT * FROM read_csv_auto('{DATA}/amzstudy_{name}.csv'"
                    f"{', ' + opts if opts else ''})")
        print(name, con.execute(f"SELECT count(*) FROM {name}").fetchone()[0])
    load("observation", sample_size=-1)
    load("deal", sample_size=-1)
    load("deal_page")
    load("panel")
    load("fx")
    load("stock", sample_size=-1)
    load("run")
    load("autocomplete", sample_size=-1)
    load("seller")
    load("listing", sample_size=-1)

    # FX: USD per unit of each currency, forward-filled to every calendar date
    con.execute("""
    CREATE TABLE fx_usd AS
    WITH days AS (SELECT unnest(generate_series(DATE '2026-10-01', DATE '2026-12-31', INTERVAL 1 DAY))::DATE d),
    usd AS (SELECT date, rate_per_eur usd_per_eur FROM fx WHERE currency='USD'),
    cur AS (SELECT f.date, f.currency, u.usd_per_eur / f.rate_per_eur usd_per_unit
            FROM fx f JOIN usd u USING (date)
            UNION ALL SELECT date, 'EUR', usd_per_eur FROM usd)
    , curs AS (SELECT DISTINCT currency FROM cur),
    grid AS (SELECT d.d, k.currency FROM days d CROSS JOIN curs k)
    SELECT g.d AS date, g.currency, c.usd_per_unit
    FROM grid g ASOF JOIN cur c ON c.currency = g.currency AND c.date <= g.d
    """)

    # Panel in scope
    con.execute("""
    CREATE TABLE panel_ok AS
    SELECT marketplace m, asin, stratum, bf_category, price_band, match_group, late_add
    FROM panel WHERE status IN ('frozen','late_add')""")

    # J1 06:00 UTC snapshots, priced, panel in scope, with USD price
    con.execute("""
    CREATE TABLE j1 AS
    SELECT o.marketplace m, o.asin, o.run_id, o.ts_utc::DATE d, o.price_value p,
           o.original_price_value op, o.discount_percentage dp, o.is_prime, o.is_available,
           o.buybox_seller_name bb_name, o.buybox_seller_id bb_id, o.buybox_is_amazon_fulfilled bb_fba,
           o.total_offer_count offers, o.rating, o.reviews_count, o.bsr_main, o.bought_last_month blm,
           o.price_value * fx.usd_per_unit p_usd,
           p2.stratum, p2.bf_category, p2.price_band, p2.match_group, p2.late_add
    FROM observation o
    JOIN panel_ok p2 ON p2.m = o.marketplace AND p2.asin = o.asin
    LEFT JOIN fx_usd fx ON fx.date = o.ts_utc::DATE AND fx.currency = CASE o.marketplace
        WHEN 'com' THEN 'USD' WHEN 'ca' THEN 'CAD' WHEN 'co.uk' THEN 'GBP' WHEN 'pl' THEN 'PLN'
        WHEN 'se' THEN 'SEK' WHEN 'co.jp' THEN 'JPY' WHEN 'com.au' THEN 'AUD' ELSE 'EUR' END
    WHERE o.job = 'J1' AND o.status = 'ok' AND o.price_value IS NOT NULL
      AND o.run_id LIKE '%T0600Z'""")

    # Baseline per product
    con.execute(f"""
    CREATE TABLE base AS
    SELECT m, asin, count(*) n, median(p) pmed, min(p) pmin, max(p) pmax, median(p_usd) pmed_usd,
           avg(op) op_avg
    FROM j1 WHERE d >= CASE m WHEN 'co.jp' THEN DATE '{BASE_START_M["co.jp"]}' ELSE DATE '{BASE_START}' END AND d <= CASE m
        WHEN 'co.jp' THEN DATE '{BASE_END_M["co.jp"]}' WHEN 'com.au' THEN DATE '{BASE_END_M["com.au"]}'
        ELSE DATE '{BASE_END}' END
    GROUP BY 1, 2 HAVING count(*) >= CASE m WHEN 'co.jp' THEN {BASE_MIN_DAYS_M["co.jp"]}
        WHEN 'com.au' THEN {BASE_MIN_DAYS_M["com.au"]} ELSE {BASE_MIN_DAYS} END""")

    # Daily relative price per product (vs baseline median)
    con.execute("""
    CREATE TABLE rel AS
    SELECT j.*, b.pmed, b.pmin, b.pmax, j.p / b.pmed AS r, j.p / b.pmin AS r_min
    FROM j1 j JOIN base b USING (m, asin)
    -- audit Dec 2: drop rows more than 10x away from the product's own baseline (listing swaps / unit-price parse flips,
    -- 0.001-0.008 % of rows); they never reach the BF tables but would distort tails
    WHERE j.p BETWEEN b.pmed / 10 AND b.pmed * 10""")
    for t in ["j1", "base", "rel"]:
        print(t, con.execute(f"SELECT count(*) FROM {t}").fetchone()[0])
    con.close()

if __name__ == "__main__" and "--build" in sys.argv:
    build()

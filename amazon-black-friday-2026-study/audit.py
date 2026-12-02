"""Artefact audit: is any headline claim driven by API failures, parser changes or listing swaps?"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd, numpy as np
from common import *
con = connect(); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 400)
out = []
def P(title, df): out.append(f"\n## {title}\n\n```\n{df.to_string() if hasattr(df,'to_string') else df}\n```\n"); print("==", title); print(df)

# A. fetch health per store per day (J1 06:00)
A = con.execute("""
SELECT marketplace m, ts_utc::DATE d, count(*) n, round(avg((status='ok')::INT),3) ok, round(avg((status='no_price')::INT),3) no_price,
  round(avg((status='used_buybox')::INT),3) used, round(avg((status IN ('error','not_listed'))::INT),3) err,
  round(avg((render_variant<>'full')::INT),3) variant_other, round(avg((price_source<>'price_value')::INT),3) src_other
FROM observation WHERE job='J1' AND run_id LIKE '%T0600Z' GROUP BY 1,2""").df()
A["d"] = pd.to_datetime(A.d).dt.date
worst = A.sort_values("ok").groupby("m").head(3).sort_values(["m", "d"])
P("A1. Worst three days per store by share of priced ('ok') observations", worst)
P("A2. Days where no_price or used_buybox or variant/source share exceeds 3 points above the store median", A[(A.no_price > A.groupby("m").no_price.transform("median") + 0.03) | (A.used > A.groupby("m").used.transform("median") + 0.03) | (A.variant_other > 0.05) | (A.src_other > 0.05)])

# B. extreme day-over-day moves (possible decimal/listing errors)
B = con.execute("""
WITH x AS (SELECT m, asin, d, p, lag(p) OVER (PARTITION BY m, asin ORDER BY d) pp FROM j1)
SELECT m, round(avg((p > pp*3 OR p < pp/3)::INT)*100,2) pct_x3_moves, round(avg((p > pp*10 OR p < pp/10)::INT)*100,3) pct_x10_moves, count(*) n
FROM x WHERE pp IS NOT NULL GROUP BY 1 ORDER BY 1""").df()
P("B1. Share of day-over-day price moves larger than 3x / 10x (listing swaps or parse errors), per store", B)
B2 = con.execute("""
WITH x AS (SELECT m, asin, d, p, lag(p) OVER (PARTITION BY m, asin ORDER BY d) pp, bb_name, lag(bb_name) OVER (PARTITION BY m, asin ORDER BY d) pbb FROM j1)
SELECT m, asin, d, pp, p, round(p/pp,2) ratio, pbb, bb_name FROM x WHERE pp IS NOT NULL AND (p > pp*10 OR p < pp/10) ORDER BY random() LIMIT 15""").df()
P("B2. Random sample of >10x moves", B2)
# are the >=50% 'real cuts' on BF driven by x10 errors?
B3 = con.execute("""SELECT m, count(*) FILTER (WHERE r<=0.5) cut50, count(*) FILTER (WHERE r<=0.1) cut90, count(*) FILTER (WHERE r>=2) up2x FROM rel WHERE d=DATE '2026-11-27' GROUP BY 1 ORDER BY 1""").df()
P("B3. On BF: products at <=50% of baseline, <=10% (suspicious), >=2x", B3)

# C. badge arithmetic: displayed % vs computed from the two prices
C = con.execute("""SELECT m, count(*) n, round(median(abs(dp - 100*(1-p/op))),2) med_abs_diff, round(avg((abs(dp - 100*(1-p/op)) > 3)::INT),3) share_off_by_3pp
FROM rel WHERE d=DATE '2026-11-27' AND dp IS NOT NULL AND op > p GROUP BY 1 ORDER BY 1""").df()
P("C. Badge % as displayed vs computed from price and crossed-out price (should match within rounding)", C)

# D. post-event rise robustness
D = con.execute("""
WITH a AS (SELECT m, asin, r r18, bb_name b18 FROM rel WHERE d=DATE '2026-11-18'), b AS (SELECT m, asin, r r02, bb_name b02, offers FROM rel WHERE d=DATE '2026-12-02'),
 st AS (SELECT marketplace m, asin, status FROM observation WHERE job='J1' AND run_id='J1:2026-12-02T0600Z')
SELECT a.m, count(*) n, round(avg((r18>=1.02)::INT),3) up_nov18, round(avg((r02>=1.02)::INT),3) up_dec2,
  round(avg(CASE WHEN coalesce(b18,'AMZ')=coalesce(b02,'AMZ') THEN (r02>=1.02)::INT END),3) up_dec2_same_seller,
  round(avg(CASE WHEN coalesce(b18,'AMZ')=coalesce(b02,'AMZ') AND r02<1.5 THEN (r02>=1.02)::INT END),3) up_dec2_same_seller_lt150,
  round(avg((st.status='ok')::INT),3) ok_dec2
FROM a JOIN b USING (m, asin) LEFT JOIN st USING (m, asin) GROUP BY 1 ORDER BY 1""").df()
P("D. 'Dearer after the event' with seller changes and >1.5x moves excluded", D)

# E. deal sweep coverage around Dec 1
E = con.execute("""SELECT marketplace m, ts_utc::DATE d, count(DISTINCT run_id) sweeps, round(count(*)/count(DISTINCT run_id)) rows_per_sweep, count(DISTINCT deal_id) deal_ids, count(DISTINCT asin) asins
FROM deal WHERE ts_utc::DATE BETWEEN DATE '2026-11-28' AND DATE '2026-12-02' AND sort IN ('default','min50') AND category_filter IS NULL GROUP BY 1,2 ORDER BY 1,2""").df()
P("E1. Deals page sweeps Nov 28 - Dec 2: coverage per day (rows per sweep should be stable ~1,000)", E)
E2 = con.execute("""
WITH f AS (SELECT marketplace m, deal_id, asin, min(ts_utc)::DATE d0 FROM deal GROUP BY 1,2,3),
 prev AS (SELECT DISTINCT marketplace m, asin FROM deal WHERE ts_utc::DATE <= DATE '2026-11-30')
SELECT f.m, count(*) new_deal_rows_dec1, round(avg((prev.asin IS NOT NULL)::INT),3) asin_seen_before_as_deal,
  round(avg((pg.asin IS NOT NULL)::INT),3) asin_in_pages_pre
FROM f LEFT JOIN prev USING (m, asin) LEFT JOIN (SELECT DISTINCT marketplace m, asin FROM listing WHERE ts_utc::DATE BETWEEN DATE '2026-11-20' AND DATE '2026-11-30') pg USING (m, asin)
WHERE f.d0 = DATE '2026-12-01' GROUP BY 1 ORDER BY 1""").df()
P("E2. Dec 1 'new' deals: share of ASINs that had been deals at any earlier date (deal_id regeneration check)", E2)

# F. early-November prices: fetch health Nov 1-4 for early_deal stratum
F = con.execute("""SELECT o.marketplace m, o.ts_utc::DATE d, count(*) n, round(avg((o.status='ok')::INT),3) ok, round(avg((o.price_source<>'price_value')::INT),3) src_other, round(avg((o.render_variant<>'full')::INT),3) var_other
FROM observation o JOIN panel_ok p ON p.m=o.marketplace AND p.asin=o.asin WHERE o.job='J1' AND o.run_id LIKE '%T0600Z' AND p.stratum='early_deal' AND o.ts_utc::DATE BETWEEN DATE '2026-11-01' AND DATE '2026-11-05' GROUP BY 1,2 ORDER BY 1,2""").df()
P("F. Early-deal stratum, Nov 1-5 fetch health (B2 depends on these days)", F[F.m.isin(["com", "es", "it", "co.uk"])])

# G. panel coverage per day
G = con.execute("""SELECT d, count(DISTINCT (m, asin)) products, round(count(DISTINCT (m, asin))/48000.0,3) coverage FROM j1 GROUP BY 1 ORDER BY 1""").df()
P("G. Daily priced coverage of the 48,000-product panel (J1 06:00)", G.tail(12))

# H. intraday noise: on the control day, how many 'changes' are flips back and forth (fetch noise) vs persistent
H = con.execute("""
WITH j AS (SELECT marketplace m, asin, ts_utc, price_value p FROM observation WHERE job='J3' AND status='ok' AND price_value IS NOT NULL AND ts_utc::DATE = DATE '2026-11-10'),
 s AS (SELECT m, asin, count(DISTINCT p) distinct_prices, count(*) n FROM j GROUP BY 1,2)
SELECT m, count(*) products, round(avg((distinct_prices>1)::INT),3) any_change, round(avg((distinct_prices>2)::INT),3) three_or_more_prices FROM s GROUP BY 1 ORDER BY 1""").df()
P("H. Control day Nov 10 intraday: products with >1 distinct price (change or fetch noise)", H)

# I. strike price present but equal to price (badge 0) and op < p anomalies
I = con.execute("""SELECT m, round(avg((op IS NOT NULL AND op < p)::INT),4) op_below_price, round(avg((op IS NOT NULL AND op = p)::INT),4) op_equal_price FROM rel WHERE d=DATE '2026-11-27' GROUP BY 1 ORDER BY 1""").df()
P("I. Crossed-out price below or equal to the selling price (parser oddities)", I)
open(os.path.join(HERE, "results", "audit.md"), "w").write("# Artefact audit (Dec 2)\n" + "".join(out))

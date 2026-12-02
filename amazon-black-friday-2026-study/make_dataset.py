"""Build the public dataset (Kaggle / Hugging Face) from the study tables: drop internal columns, write Parquet + gzipped CSV, data card."""
import os, sys, duckdb, datetime as dt
from common import DB, HERE, MKTS
OUT = os.path.join(HERE, "dataset"); os.makedirs(OUT, exist_ok=True)
con = duckdb.connect(DB, read_only=True)
TABLES = {
 "prices_daily": """SELECT ts_utc, run_id, job, marketplace, asin, status, price_value, original_price_value, currency, discount_percentage,
      unit_price, is_available, is_prime, is_amazon_choice, is_best_seller, buybox_seller_name, buybox_seller_id, buybox_is_amazon_fulfilled,
      buybox_stock_status, total_offer_count, rating, reviews_count, bsr_main, bsr_category, bought_last_month, delivery_date
      FROM observation WHERE job IN ('J1','J3','J4') ORDER BY ts_utc, marketplace, asin""",
 "panel": """SELECT marketplace, asin, status, stratum, bf_category, source, source_rank, price_band, parent_asin, match_group, match_confidence, first_seen, frozen, late_add, dropped_at
      FROM panel WHERE status IN ('frozen','late_add') ORDER BY marketplace, asin""",
 "deals": """SELECT ts_utc, run_id, marketplace, sort, category_filter, position, deal_id, asin, price_value, original_price_value, currency, discount_percentage,
      discount_amount_value, deal_badge_label, deal_type_code, deal_state, deal_start_time, deal_end_time, is_prime, is_amazon_fulfilled, rating, reviews_count, total_results
      FROM deal ORDER BY ts_utc, marketplace, position""",
 "stock_checks": """SELECT ts_utc, run_id, marketplace, asin, stock_status, seller_id, seller_name, stock, is_seller_limit, deal_id, deal_end_time FROM stock ORDER BY ts_utc, marketplace, asin""",
 "sellers": """SELECT marketplace, seller_id, fetched_at, seller_name, company_name, country, rating, reviews_count, positive_percentage FROM seller WHERE status='ok' ORDER BY marketplace, seller_id""",
 "autocomplete": """SELECT ts_utc, marketplace, prefix, rank, suggestion FROM autocomplete ORDER BY ts_utc, marketplace, prefix, rank""",
 "listings_daily": """SELECT ts_utc, run_id, marketplace, source, source_key, bf_category, page, position, asin, price_value, original_price_value, currency, rating, reviews_count,
      is_best_seller, is_amazon_choice, is_sponsored, bought_last_month FROM listing ORDER BY ts_utc, marketplace, source_key, page, position""",
 "fx_ecb": """SELECT date, currency, rate_per_eur FROM fx WHERE date >= DATE '2026-10-01' ORDER BY date, currency""",
}
sizes = {}
for name, sql in TABLES.items():
    con.execute(f"COPY ({sql}) TO '{OUT}/{name}.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)")
    con.execute(f"COPY ({sql}) TO '{OUT}/{name}.csv.gz' (FORMAT CSV, HEADER, COMPRESSION GZIP)")
    n = con.execute(f"SELECT count(*) FROM ({sql})").fetchone()[0]
    sizes[name] = (n, os.path.getsize(f"{OUT}/{name}.parquet") // 1024, os.path.getsize(f"{OUT}/{name}.csv.gz") // 1024)
    print(f"{name:16s} rows={n:>10,} parquet={sizes[name][1]:>7,} KB csv.gz={sizes[name][2]:>7,} KB")
last = con.execute("SELECT max(ts_utc)::DATE FROM observation").fetchone()[0]
card = f"""# Amazon Black Friday 2026 price panel — 12 stores, Nov 1 – {last}

Daily prices of 48,000 Amazon products in 12 countries through Black Friday 2026, plus deal-page sweeps every 3 hours,
sell-out checks every 2 hours, seller profiles, autocomplete suggestions and ECB exchange rates. Collected with the
FlyByAPIs Amazon API as an anonymous visitor (no account, no Prime, no personalisation). Companion to the study
"Are Black Friday Deals Real? We Tracked 42,000 Amazon Prices in 12 Countries (2026)" (link on publication).

**Version 1** ({dt.date.today()}): data through {last}. **Version 2** planned mid-December with the full window to Dec 15.
Licence: CC BY 4.0. Please cite as "FlyByAPIs, Amazon Black Friday 2026 price panel".

## Stores
amazon.com, .ca, .co.uk, .de, .fr, .es, .it, .ie, .pl, .se, .co.jp, .com.au (`marketplace` column uses the domain suffix).
Prices are in the store's currency (`currency`), tax-inclusive as displayed (US and Canada pre-tax).

## Files

| file | rows | what |
|---|---|---|
| `prices_daily` | {sizes['prices_daily'][0]:,} | product-page observations: `J1` = daily 06:00 UTC snapshot (and 18:00 UTC Nov 26–Dec 1), `J3` = 2-hourly intraday on Nov 10/27/30 (100 products per store), `J4` = 2-hourly deal re-checks (50 deals per store, Nov 20–Dec 1) |
| `panel` | {sizes['panel'][0]:,} | the tracked products with stratum, hub category, price band, cross-store match group |
| `deals` | {sizes['deals'][0]:,} | deals-page sweeps every 3 h, top ~500 in two sorts (`default`, `min50` = at least 50 % badge) plus category pages |
| `stock_checks` | {sizes['stock_checks'][0]:,} | cart stock probe for the J4 deals: quantity available, per-customer limit, seller |
| `sellers` | {sizes['sellers'][0]:,} | seller profiles of buy-box holders (business country where captured) |
| `autocomplete` | {sizes['autocomplete'][0]:,} | daily search-box suggestions for "black friday a…z" per store |
| `listings_daily` | {sizes['listings_daily'][0]:,} | daily crawl of the Black Friday hub category listings (position, sponsored flag) |
| `fx_ecb` | {sizes['fx_ecb'][0]:,} | ECB daily reference rates per EUR |

Each table is provided as Parquet (zstd) and gzipped CSV with identical content.

## Column dictionary (prices_daily)
- `ts_utc` observation time (UTC). `run_id` = job + scheduled slot, e.g. `J1:2026-11-27T0600Z`. `job` J1/J3/J4 as above.
- `status` `ok` = priced; `no_price` = page without a buy-box price; `oos` = out of stock; `used_buybox` = only a used offer; `not_listed`, `error`.
- `price_value` the selling price shown (buy box). `original_price_value` the crossed-out reference price next to it, when shown
  (Amazon's `basisPrice` block: either a manufacturer list price / RRP or Amazon's own "Was"/"Typical price"; the label is **not** captured;
  a hand check of 80 pages found 86 % RRP). Not captured on amazon.com.au. `discount_percentage` the badge as displayed.
- `is_available`, `is_prime`, `is_amazon_choice`, `is_best_seller` page badges. `buybox_seller_name` / `_id` third-party seller
  shown on the page; **empty when Amazon itself sells**. `buybox_is_amazon_fulfilled`, `buybox_stock_status` as shown.
- `total_offer_count` other offers count when shown. `rating`, `reviews_count`, `bsr_main` (best-seller rank, main category), `bsr_category`,
  `bought_last_month` (Amazon's rounded figure), `delivery_date` as displayed.

### panel
`stratum`: `bestseller` (hub best-seller lists), `early_deal` (deals page Nov 1–4), `long_tail` (deep search pages), `flagship`
(same product tracked in every store; `match_group`, `match_confidence` high/med; the matcher occasionally pairs an accessory with the product,
filter by price plausibility), `NULL` with `late_add = true` (deals added from Nov 19). `bf_category`: Amazon Black Friday hub category sampled from.
`price_band` in local currency at sampling (`<25`, `25-100`, `100-500`, `>500`).

### deals
One row per deal per sweep. `deal_start_time` / `deal_end_time` are Amazon's own. `deal_type_code` BEST_DEAL / LIGHTNING_DEAL. `position` rank on the page.
`category_filter` set on category-page sweeps, NULL on the two main sorts.

### stock_checks
`stock` = quantity the cart accepted (when `is_seller_limit` is true this is the per-customer limit, not stock). `stock = 0` is unreliable in some stores; use `prices_daily.is_available` for out-of-stock.

## Known gaps
- amazon.com.au: no reference price. amazon.pl / .se: reference price on fewer than half the products (Amazon shows its 30-day low there).
- Seller country missing for .ca, .fr, .co.jp, .com.au.
- German long tail is 74 products; device counts 47–350 per store.
- amazon.co.jp: on Nov 13 running discounts were switched off on 47 % of the panel (price rose to the list price) and switched back on at 00:00 JST Nov 27.
- Prices are one anonymous view per day; Prime, logged-in or regional variations are not observed. Sales volumes are not observable.

## Suggested baseline
Each product's own median `price_value` over the two weeks before its store's event (Nov 5–18; Australia Nov 5–16; Japan Nov 13–26), J1 06:00 UTC rows only, at least 9 priced days.
"""
open(f"{OUT}/README.md", "w").write(card); open(f"{OUT}/LICENSE", "w").write("Creative Commons Attribution 4.0 International (CC BY 4.0). https://creativecommons.org/licenses/by/4.0/\n")
print("card written")

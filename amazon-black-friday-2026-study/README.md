---
license: cc-by-4.0
language:
- en
pretty_name: Amazon Black Friday 2026 prices (48,000 products, 12 countries)
tags:
- e-commerce
- retail
- prices
- amazon
- black-friday
- time-series
size_categories:
- 1M<n<10M
configs:
- config_name: prices_daily
  data_files: prices_daily.parquet
- config_name: panel
  data_files: panel.parquet
- config_name: deals
  data_files: deals.parquet
- config_name: stock_checks
  data_files: stock_checks.parquet
- config_name: sellers
  data_files: sellers.parquet
- config_name: autocomplete
  data_files: autocomplete.parquet
- config_name: listings_daily
  data_files: listings_daily.parquet
- config_name: fx_ecb
  data_files: fx_ecb.parquet
---

# Amazon Black Friday 2026 price panel — 12 stores, Nov 1 – 2026-12-02

Daily prices of 48,000 Amazon products in 12 countries through Black Friday 2026, plus deal-page sweeps every 3 hours,
sell-out checks every 2 hours, seller profiles, autocomplete suggestions and ECB exchange rates. Collected with the
FlyByAPIs Amazon API as an anonymous visitor (no account, no Prime, no personalisation). Companion to the study
[Are Black Friday Deals Real? We Tracked 48,000 Amazon Products in 12 Countries (2026)](https://flybyapis.com/research/are-black-friday-deals-real/).

**Links**
- Study: [Are Black Friday Deals Real? We Tracked 48,000 Amazon Products in 12 Countries (2026)](https://flybyapis.com/research/are-black-friday-deals-real/)
- Dataset on Kaggle: [flybyapis/amazon-black-friday-2026-prices](https://www.kaggle.com/datasets/flybyapis/amazon-black-friday-2026-prices)
- Mirror on Hugging Face: [flybyapis/amazon-black-friday-2026-prices](https://huggingface.co/datasets/flybyapis/amazon-black-friday-2026-prices)
- Collected with: [FlyByAPIs Amazon Product Data API](https://flybyapis.com/apis/amazon-scraper/)

**Version 1** (2026-12-02): data through 2026-12-02. **Version 2** planned mid-December with the full window to Dec 15.
Licence: CC BY 4.0. Please cite as "FlyByAPIs, Amazon Black Friday 2026 price panel, https://flybyapis.com/research/are-black-friday-deals-real/".

## Stores
amazon.com, .ca, .co.uk, .de, .fr, .es, .it, .ie, .pl, .se, .co.jp, .com.au (`marketplace` column uses the domain suffix).
Prices are in the store's currency (`currency`), tax-inclusive as displayed (US and Canada pre-tax).

## Files

| file | rows | what |
|---|---|---|
| `prices_daily` | 2,125,882 | product-page observations: `J1` = daily 06:00 UTC snapshot (and 18:00 UTC Nov 26–Dec 1), `J3` = 2-hourly intraday on Nov 10/27/30 (100 products per store), `J4` = 2-hourly deal re-checks (50 deals per store, Nov 20–Dec 1) |
| `panel` | 48,000 | the tracked products with stratum, hub category, price band, cross-store match group |
| `deals` | 1,749,401 | deals-page sweeps every 3 h, top ~500 in two sorts (`default`, `min50` = at least 50 % badge) plus category pages |
| `stock_checks` | 86,084 | cart stock probe for the J4 deals: quantity available, per-customer limit, seller |
| `sellers` | 15,311 | seller profiles of buy-box holders (business country where captured) |
| `autocomplete` | 78,983 | daily search-box suggestions for "black friday a…z" per store |
| `listings_daily` | 2,012,677 | daily crawl of the Black Friday hub category listings (position, sponsored flag) |
| `fx_ecb` | 1,350 | ECB daily reference rates per EUR |

Each table is provided as Parquet (zstd) and gzipped CSV with identical content.

## Column dictionary (prices_daily)
- `ts_utc` observation time (UTC). `run_id` = job + scheduled slot, e.g. `J1:2026-11-27T0600Z`. `job` J1/J3/J4 as above.
- `status` `ok` = priced; `no_price` = page without a buy-box price; `oos` = out of stock; `used_buybox` = only a used offer; `not_listed`, `error`.
- `price_value` the selling price shown (buy box). `original_price_value` the crossed-out reference price next to it, when shown
  (Amazon's `basisPrice` block: either a manufacturer list price / RRP or Amazon's own "Was"/"Typical price"; the label is **not** captured;
  in a hand check of 80 pages, 32 of the 37 that showed a label were RRP or List price). Not captured on amazon.com.au. `discount_percentage` the badge as displayed.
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

## Code in this folder

The analysis behind every number in the study. Definitions (baseline windows, "on sale" and "dearer" thresholds, Japan and Australia exceptions) live in `common.py`, so all scripts use the same ones.

| file | what it does |
|---|---|
| `common.py` | Shared definitions + `python common.py --build` to load the raw export into DuckDB |
| `hyp/ab_daily.py` | Daily-panel hypotheses: Black Friday as cheapest day, badge vs real cut, the 12-day step, before/after prices |
| `hyp/b_extra.py` | Dec 1 deal wave, early deals cut twice, Deals page badge vs real, purchase limits, rank lift, autocomplete |
| `hyp/c_countries.py` | Country league tables and the flagship cross-country comparison |
| `hyp/d_what.py` | What gets discounted: strata, Amazon devices, categories, price bands |
| `hyp/ef_sellout_buybox.py` | Sell-outs, buy box and offer counts |
| `hyp/g_search_sellers.py` | Autocomplete suggestions and seller business countries |
| `hyp/h03_intraday.py` | Midnight drops and intraday price changes |
| `hyp/h04_deal_lifetime.py` | How long deals stay live |
| `hyp/extra_charts.py`, `hyp/per_country_charts.py` | Article charts and the per-country chart versions |
| `hyp/c01_product_path.py` to `hyp/c07_label_donut.py` | Extra article charts: one product's price path (DE, US), the Japan product, share on sale per store per day, early-November deals, Tuesday vs Black Friday vs Cyber Monday, outcome donuts per store, crossed-out price labels |
| `compile_matrix.py` | Builds `results/matrix.md` and `results/notes.md` from `results/verdicts.jsonl` |
| `audit.py` | Checks whether any headline claim is driven by API failures, parser changes or listing swaps (`results/audit.md`) |
| `make_dataset.py` | Builds the public dataset (Parquet + gzipped CSV) from the study tables |

**Outputs:** `results/facts.json` (every number per hypothesis and store), `results/scorecards.md` (per-country numbers), `results/matrix.md` (verdict per hypothesis and country), `charts/` (PNG + SVG).

**Running it:** `pip install -r requirements.txt`. The scripts read the internal raw export (`data/amzstudy_*.csv`), which is not published. The public Kaggle tables are built from it by `make_dataset.py`: the observation jobs, panel rows and seller profiles the study uses, without internal columns. To rerun the analysis on the public data, load the Kaggle tables into DuckDB and map the table names in `common.build()`.

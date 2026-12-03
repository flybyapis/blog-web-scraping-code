# Web Scraping Code for blog examples

Code examples and scripts from the [FlyByAPIs blog](https://flybyapis.com/blog/) — practical web scraping tutorials using Python and the FlyByAPIs suite of data extraction APIs.

## About

Each folder in this repo corresponds to a blog post. You'll find ready-to-run scripts that demo how to use FlyByAPIs endpoints for real-world tasks: price tracking, deal bots, SERP analysis, and more.

## Articles & Code

| Folder | Article | APIs Used |
|--------|---------|-----------|
| `amazon-rank-tracker/` | [Track Amazon Rankings: Free and Paid Tools That Update Daily](https://flybyapis.com/blog/track-amazon-rankings/) | [Amazon Product Data API](https://flybyapis.com/apis/amazon-scraper/) |
| `amazon-price-tracker-python/` | [Build an Amazon Price Tracker with Python](https://flybyapis.com/blog/amazon-price-tracker-python/) | [Amazon Product Data API](https://flybyapis.com/apis/amazon-scraper/) |
| `amazon-deals-bot-telegram/` | [Build an Amazon Deals Bot for Telegram](https://flybyapis.com/blog/amazon-deals-bot-telegram/) | [Amazon Product Data API](https://flybyapis.com/apis/amazon-scraper/) |
| `golang-web-scraper/` | [Golang Web Scraper: Build One With Colly in Under 30 Minutes](https://flybyapis.com/blog/golang-web-scraper/) | [Google Search API](https://flybyapis.com/apis/google-search/) |
| `export-google-maps-list/` | [Export Google Maps List to CSV: A Python Tutorial](https://flybyapis.com/blog/export-google-maps-list/) | [Google Maps Scraper API](https://flybyapis.com/apis/google-maps/) |
| `local-businesses-without-websites/` | [Find Local Businesses Without Websites: Free Lead Gen Goldmine](https://flybyapis.com/blog/local-businesses-without-websites/) | [Google Maps Scraper API](https://flybyapis.com/apis/google-maps/) |
| `scrape-google-maps-python/` | [Scrape Google Maps With Python: Full Tutorial With Working Code](https://flybyapis.com/blog/scrape-google-maps-python/) | [Google Maps Scraper API](https://flybyapis.com/apis/google-maps/) |
| `beautifulsoup-vs-scrapy/` | [BeautifulSoup vs Scrapy: When Each One Wins (With Benchmarks)](https://flybyapis.com/blog/beautifulsoup-vs-scrapy/) | [Google Search API](https://flybyapis.com/apis/google-search/) |
| `scrapy-tutorial/` | [How to Use Scrapy: From Install to First Spider in 20 Minutes](https://flybyapis.com/blog/how-to-use-scrapy/) | [Google Search API](https://flybyapis.com/apis/google-search/) |
| `php-web-scraping/` | [PHP Web Scraping Tutorial: From First Request to Full Crawler](https://flybyapis.com/blog/php-web-scraping-tutorial/) | [Google Search API](https://flybyapis.com/apis/google-search/) |
| `css-selector-vs-xpath/` | [CSS Selector vs XPath: The Definitive Cheat Sheet (With Real Benchmarks)](https://flybyapis.com/blog/css-selector-vs-xpath/) | [Amazon Product Data API](https://flybyapis.com/apis/amazon-scraper/) |
| `export-google-reviews/` | [How to Export Google Reviews to CSV (2 Methods That Actually Work)](https://flybyapis.com/blog/export-google-reviews/) | [Google Maps Scraper API](https://flybyapis.com/apis/google-maps/) |
| `amazon-spreadsheet/` | [Amazon Spreadsheet: Free Auto-Filling Template + CSV Method](https://flybyapis.com/blog/amazon-spreadsheet/) | [Amazon Product Data API](https://flybyapis.com/apis/amazon-scraper/) |
| `amazon-black-friday-2026-study/` | [Are Black Friday Deals Real? We Tracked 48,000 Amazon Products in 12 Countries (2026)](https://flybyapis.com/research/are-black-friday-deals-real/) · [dataset on Kaggle](https://www.kaggle.com/datasets/flybyapis/amazon-black-friday-2026-prices) | [Amazon Product Data API](https://flybyapis.com/apis/amazon-scraper/) |

## Getting Started

1. Clone the repo:
   ```bash
   git clone https://github.com/flybyapis/blog-web-scraping-code.git
   cd blog-web-scraping-code
   ```

2. Get a free API key at [RapidAPI](https://rapidapi.com/flybyapi1/api/real-time-amazon-data-the-most-complete) and set it as an environment variable:
   ```bash
   export RAPIDAPI_KEY=your_key_here
   ```

3. Navigate to any article folder and follow its own `README.md` for setup instructions.

## APIs

All examples use [FlyByAPIs](https://flybyapis.com) — a set of fast, affordable web data extraction APIs available on RapidAPI:

- [Amazon Data API](https://rapidapi.com/flybyapi1/api/real-time-amazon-data-the-most-complete)
- [Google Search API](https://rapidapi.com/flybyapi1/api/google-serp-search-api)
- [Google Maps API](https://rapidapi.com/flybyapi1/api/google-maps-extractor2)
- [AI Translator API](https://rapidapi.com/flybyapi1/api/multi-format-ai-translator-the-most-complete)

## License

MIT

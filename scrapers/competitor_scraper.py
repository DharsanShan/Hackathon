"""
competitor_scraper.py
=====================
Internal scraping module used by run_scraper.py.
Do NOT run this directly — run:  python scrapers/run_scraper.py

Saves output to: data/scraped_cache/competitor_campaigns.json
(same file app.py reads from)
"""
# Re-exports everything from run_scraper so app.py imports still work
from scrapers.run_scraper import (
    scrape_all_competitors,
    get_scrape_summary,
    OUTPUT_FILE,
    LOOKBACK_DAYS,
)

__all__ = ["scrape_all_competitors", "get_scrape_summary", "OUTPUT_FILE", "LOOKBACK_DAYS"]

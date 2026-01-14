"""Configuration for Gaspedaal.nl scraper."""

# ScrapingAnt API
SCRAPINGANT_API_URL = "https://api.scrapingant.com/v2/general"

# Target site
BASE_URL = "https://www.gaspedaal.nl"

# Request settings
DEFAULT_TIMEOUT = 120
BROWSER_RENDERING = True

# Output settings
OUTPUT_DIR = "output"
CSV_FILENAME_TEMPLATE = "gaspedaal_{keyword}_{timestamp}.csv"
JSON_FILENAME_TEMPLATE = "gaspedaal_{keyword}_{timestamp}.json"

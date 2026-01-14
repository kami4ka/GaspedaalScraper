# Gaspedaal.nl Car Scraper

A Python scraper for collecting used car listings from [Gaspedaal.nl](https://www.gaspedaal.nl/) using [ScrapingAnt API](https://scrapingant.com/).

## Features

- Scrape car listings by make and/or model
- Pagination support
- Export to CSV or JSON
- Automatic deduplication
- Data fields: title, make, model, price, year, mileage, fuel type, engine size, power, transmission, body type, color, doors, location

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Scrape all Volkswagen listings (1 page)
python main.py volkswagen --api-key YOUR_SCRAPINGANT_KEY

# Scrape Volkswagen Golf listings (3 pages)
python main.py volkswagen golf -p 3 --api-key YOUR_SCRAPINGANT_KEY

# Scrape all BMW listings (2 pages) in JSON format
python main.py bmw -p 2 -f json --api-key YOUR_SCRAPINGANT_KEY

# Using environment variable
export SCRAPINGANT_API_KEY=your_key
python main.py audi a3 -p 2
```

## Output Fields

| Field | Description |
|-------|-------------|
| title | Full listing title |
| make | Car manufacturer |
| model | Car model |
| price | Price in EUR |
| year | Year of manufacture (Bouwjaar) |
| mileage | Kilometers driven (Km.stand) |
| fuel_type | Benzine, Diesel, Elektrisch, Hybride, etc. |
| engine_size | Engine displacement (e.g., 999cc) |
| power | Power output (e.g., 85kW) |
| transmission | Automaat or Handgeschakeld |
| body_type | SUV, Hatchback, Sedan, Stationwagen, etc. |
| color | Car color |
| doors | Number of doors (e.g., 5-deurs) |
| location | City and province code |
| image_url | Main image URL |
| sources | Sites where listing is available |
| scraped_at | Timestamp of scraping |

## About Gaspedaal.nl

Gaspedaal.nl is a Dutch car aggregator that searches across 40+ car websites simultaneously, including AutoTrack, ANWB, and many dealerships. It provides a unified view of the Dutch used car market.

## ScrapingAnt API

This scraper uses [ScrapingAnt](https://scrapingant.com/) for web scraping with browser rendering.

Get your free API key at: https://app.scrapingant.com/signup

**Note:** The free plan has concurrency limited to 1 thread.

## License

MIT

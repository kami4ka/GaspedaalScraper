"""CLI entry point for Gaspedaal.nl scraper."""

import argparse
import os
import sys

from scraper import GaspedaalScraper


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Scrape car listings from Gaspedaal.nl",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scrape all Volkswagen listings (1 page)
  python main.py volkswagen --api-key YOUR_KEY

  # Scrape Volkswagen Golf listings (3 pages)
  python main.py volkswagen golf -p 3 --api-key YOUR_KEY

  # Scrape all listings (2 pages) in JSON format
  python main.py -p 2 -f json --api-key YOUR_KEY

  # Using environment variable
  export SCRAPINGANT_API_KEY=your_key
  python main.py bmw 3-serie -p 2
        """,
    )

    parser.add_argument(
        "make",
        nargs="?",
        help="Car make (e.g., volkswagen, bmw, audi)",
    )
    parser.add_argument(
        "model",
        nargs="?",
        help="Car model (e.g., golf, polo, 3-serie)",
    )
    parser.add_argument(
        "-p",
        "--pages",
        type=int,
        default=1,
        help="Number of pages to scrape (default: 1)",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["csv", "json"],
        default="csv",
        help="Output format (default: csv)",
    )
    parser.add_argument(
        "--api-key",
        help="ScrapingAnt API key (or set SCRAPINGANT_API_KEY env var)",
    )

    args = parser.parse_args()

    # Get API key
    api_key = args.api_key or os.environ.get("SCRAPINGANT_API_KEY")
    if not api_key:
        print("Error: API key required. Use --api-key or set SCRAPINGANT_API_KEY")
        sys.exit(1)

    # Create scraper and run
    scraper = GaspedaalScraper(api_key)
    collection = scraper.scrape(
        make=args.make,
        model=args.model,
        pages=args.pages,
        output_format=args.format,
    )

    sys.exit(0 if len(collection) > 0 else 1)


if __name__ == "__main__":
    main()

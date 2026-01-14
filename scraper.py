"""Gaspedaal.nl scraper using ScrapingAnt API."""

import http.client
import json
import csv
import os
import re
from datetime import datetime
from typing import List, Optional

import requests
from bs4 import BeautifulSoup

# Increase max headers limit
http.client._MAXHEADERS = 1000

from config import (
    SCRAPINGANT_API_URL,
    BASE_URL,
    DEFAULT_TIMEOUT,
    BROWSER_RENDERING,
    OUTPUT_DIR,
    CSV_FILENAME_TEMPLATE,
    JSON_FILENAME_TEMPLATE,
)
from models import CarListing, ListingCollection
from utils import (
    build_search_url,
    build_full_url,
    parse_price,
    parse_mileage,
    parse_year,
    clean_text,
    extract_fuel_type,
    extract_transmission,
    extract_body_type,
    extract_engine_size,
    extract_power,
    extract_doors,
)


class GaspedaalScraper:
    """Scraper for Gaspedaal.nl car listings."""

    def __init__(self, api_key: str):
        """Initialize scraper with ScrapingAnt API key."""
        self.api_key = api_key
        self.collection = ListingCollection()

    def _make_request(self, url: str) -> Optional[str]:
        """Make request through ScrapingAnt API."""
        params = {
            "url": url,
            "x-api-key": self.api_key,
            "browser": str(BROWSER_RENDERING).lower(),
        }

        try:
            response = requests.get(
                SCRAPINGANT_API_URL,
                params=params,
                timeout=DEFAULT_TIMEOUT,
            )
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Request error for {url}: {e}")
            return None

    def _parse_listings(self, html: str, make: Optional[str] = None) -> List[CarListing]:
        """Parse car listings from HTML."""
        soup = BeautifulSoup(html, "html.parser")
        listings = []

        # Find listing cards using data-testid="occasion-item"
        cards = soup.find_all("div", {"data-testid": "occasion-item"})

        for card in cards:
            try:
                listing = self._parse_listing_card(card, make)
                if listing:
                    listings.append(listing)
            except Exception as e:
                continue

        return listings

    def _parse_listing_card(self, card, make: Optional[str] = None) -> Optional[CarListing]:
        """Parse a single listing card into CarListing."""
        # Get listing ID from the card
        listing_id = card.get("id", "")

        # Find the title (h2 element with class isOccTitle)
        h2 = card.find("h2")
        if not h2:
            return None

        title = clean_text(h2.get_text())
        if not title or len(title) < 5:
            return None

        # Extract make and model from title
        extracted_make = make
        model = None

        if title:
            # Title format: "Volkswagen T-Roc - 1.0 TSI Style..."
            parts = title.split(" - ", 1)
            if parts:
                make_model = parts[0].split()
                if make_model:
                    if not extracted_make:
                        extracted_make = make_model[0]
                    if len(make_model) > 1:
                        model = make_model[1]

        # Find price using data-testid="price"
        price = None
        price_div = card.find("div", {"data-testid": "price"})
        if price_div:
            price = parse_price(price_div.get_text(strip=True))

        # Get all text content from the card for parsing other fields
        card_text = card.get_text(" ", strip=True)

        # Parse year from "Bouwjaar: 2018" or just the year in span
        year = None
        year_match = re.search(r"Bouwjaar:?\s*(\d{4})", card_text)
        if year_match:
            year = int(year_match.group(1))

        # Parse mileage from "Km.stand: 77.634 km"
        mileage = None
        mileage_match = re.search(r"Km\.?stand:?\s*([\d.]+)\s*km", card_text, re.IGNORECASE)
        if mileage_match:
            mileage = parse_mileage(mileage_match.group(0))

        # Parse specs from card text
        fuel_type = extract_fuel_type(card_text)
        transmission = extract_transmission(card_text)
        body_type = extract_body_type(card_text)
        engine_size = extract_engine_size(card_text)
        power = extract_power(card_text)
        doors = extract_doors(card_text)

        # Parse location - format: "Winsum (GR)" - find pattern before "Bekijk deze auto"
        location = None
        # Look for city (province) pattern - city names start with capital letter
        location_match = re.search(r"(?:deurs\s+)?([A-Z][a-z]+(?:[\s-][A-Za-z]+)*)\s*\(([A-Z]{2})\)(?:\s*Bekijk|\s*$)", card_text)
        if location_match:
            location = f"{location_match.group(1).strip()} ({location_match.group(2)})"

        # Parse color - Dutch colors
        color = None
        colors = ["Rood", "Blauw", "Zwart", "Wit", "Grijs", "Zilver", "Groen", "Geel", "Oranje", "Bruin", "Beige"]
        for c in colors:
            if re.search(rf"\b{c}\b", card_text):
                color = c
                break

        # Find image URL
        image_url = None
        img = card.find("img")
        if img:
            src = img.get("src") or img.get("data-src")
            if src and "placeholder" not in src:
                image_url = src if src.startswith("http") else f"https://www.gaspedaal.nl{src}"

        # Find sources - "Bekijk deze auto op: Dealersite, AutoTrack..."
        sources = None
        sources_match = re.search(r"Bekijk deze auto op:\s*([^F]+?)(?:\s*Favoriet|$)", card_text)
        if sources_match:
            sources = sources_match.group(1).strip().rstrip(",")

        # Only return if we have meaningful data
        if not title or not price:
            return None

        return CarListing(
            title=title,
            make=extracted_make,
            model=model,
            price=price,
            year=year,
            mileage=mileage,
            fuel_type=fuel_type,
            engine_size=engine_size,
            power=power,
            transmission=transmission,
            body_type=body_type,
            color=color,
            doors=doors,
            location=location,
            image_url=image_url,
            sources=sources,
        )

    def scrape(
        self,
        make: Optional[str] = None,
        model: Optional[str] = None,
        pages: int = 1,
        output_format: str = "csv",
    ) -> ListingCollection:
        """Scrape car listings.

        Args:
            make: Car make (e.g., "volkswagen")
            model: Car model (e.g., "golf")
            pages: Number of pages to scrape
            output_format: Output format ("csv" or "json")

        Returns:
            ListingCollection with all scraped listings
        """
        search_term = f"{make or 'all'}" + (f"-{model}" if model else "")
        print(f"Starting scrape: {search_term}, pages={pages}")

        for page in range(1, pages + 1):
            url = build_search_url(make, model, page)
            print(f"Scraping page {page}: {url}")

            html = self._make_request(url)
            if not html:
                print(f"Failed to fetch page {page}")
                continue

            listings = self._parse_listings(html, make)
            added = self.collection.add_many(listings)
            print(f"Page {page}: Found {len(listings)} listings, {added} new")

        # Save results
        if len(self.collection) > 0:
            self._save_results(search_term, output_format)

        print(f"Total: {len(self.collection)} unique listings")
        return self.collection

    def _save_results(self, search_term: str, output_format: str):
        """Save scraped results to file."""
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        if output_format == "json":
            filename = JSON_FILENAME_TEMPLATE.format(
                keyword=search_term.replace(" ", "_"),
                timestamp=timestamp,
            )
            filepath = os.path.join(OUTPUT_DIR, filename)

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(self.collection.to_dicts(), f, ensure_ascii=False, indent=2)
        else:
            filename = CSV_FILENAME_TEMPLATE.format(
                keyword=search_term.replace(" ", "_"),
                timestamp=timestamp,
            )
            filepath = os.path.join(OUTPUT_DIR, filename)

            if self.collection.listings:
                fieldnames = list(self.collection.listings[0].to_dict().keys())

                with open(filepath, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(self.collection.to_dicts())

        print(f"Saved results to {filepath}")

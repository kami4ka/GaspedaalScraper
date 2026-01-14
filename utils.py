"""Utility functions for Gaspedaal.nl scraper."""

import re
from typing import Optional

from config import BASE_URL


def build_search_url(make: Optional[str] = None, model: Optional[str] = None, page: int = 1) -> str:
    """Build search URL for Gaspedaal.nl.

    URL patterns:
    - All cars: /
    - By make: /volkswagen
    - By make and model: /volkswagen/golf
    - Pagination: ?page=N
    """
    if make:
        make_slug = make.lower().replace(" ", "-")
        if model:
            model_slug = model.lower().replace(" ", "-")
            url = f"{BASE_URL}/{make_slug}/{model_slug}"
        else:
            url = f"{BASE_URL}/{make_slug}"
    else:
        url = BASE_URL

    if page > 1:
        url = f"{url}?page={page}"

    return url


def build_full_url(path: str) -> str:
    """Build full URL from relative path."""
    if path.startswith("http"):
        return path
    return f"{BASE_URL}{path}"


def parse_price(text: str) -> Optional[int]:
    """Parse price from text like '17.750' or '€ 17.750'."""
    if not text:
        return None
    # Remove currency symbols, spaces, dots as thousand separators
    cleaned = re.sub(r"[€\s]", "", text)
    # Handle Dutch format: 17.750 -> 17750
    cleaned = cleaned.replace(".", "")
    try:
        return int(cleaned)
    except (ValueError, TypeError):
        return None


def parse_mileage(text: str) -> Optional[int]:
    """Parse mileage from text like '77.634 km'."""
    if not text:
        return None
    # Extract numbers, remove dots
    match = re.search(r"([\d.]+)\s*km", text, re.IGNORECASE)
    if match:
        mileage_str = match.group(1).replace(".", "")
        try:
            return int(mileage_str)
        except (ValueError, TypeError):
            return None
    return None


def parse_year(text: str) -> Optional[int]:
    """Parse year from text."""
    if not text:
        return None
    match = re.search(r"(\d{4})", text)
    if match:
        year = int(match.group(1))
        if 1900 <= year <= 2030:
            return year
    return None


def clean_text(text: str) -> str:
    """Clean and normalize text."""
    if not text:
        return ""
    # Remove extra whitespace
    return " ".join(text.split()).strip()


def extract_fuel_type(text: str) -> Optional[str]:
    """Extract fuel type from text."""
    text_lower = text.lower()
    fuel_types = {
        "benzine": "Benzine",
        "diesel": "Diesel",
        "elektrisch": "Elektrisch",
        "hybride": "Hybride",
        "lpg": "LPG",
        "cng": "CNG",
        "waterstof": "Waterstof",
    }
    for key, value in fuel_types.items():
        if key in text_lower:
            return value
    return None


def extract_transmission(text: str) -> Optional[str]:
    """Extract transmission type from text."""
    text_lower = text.lower()
    if "automaat" in text_lower:
        return "Automaat"
    if "handgeschakeld" in text_lower:
        return "Handgeschakeld"
    return None


def extract_body_type(text: str) -> Optional[str]:
    """Extract body type from text."""
    body_types = [
        "SUV",
        "Terreinwagen",
        "Hatchback",
        "Sedan",
        "Stationwagen",
        "Cabriolet",
        "Coupe",
        "MPV",
        "Pick-up",
        "Bestelwagen",
    ]
    for body_type in body_types:
        if body_type.lower() in text.lower():
            return body_type
    return None


def extract_engine_size(text: str) -> Optional[str]:
    """Extract engine size like '999cc' or '2.0'."""
    # Match patterns like 999cc or 2000cc
    match = re.search(r"(\d+)cc", text)
    if match:
        return f"{match.group(1)}cc"
    return None


def extract_power(text: str) -> Optional[str]:
    """Extract power like '85kW' or '115pk'."""
    # Match patterns like 85kW or 115pk
    match = re.search(r"(\d+)\s*(kW|pk)", text, re.IGNORECASE)
    if match:
        return f"{match.group(1)}{match.group(2)}"
    return None


def extract_doors(text: str) -> Optional[str]:
    """Extract door count like '5-deurs' or '5 -deurs'."""
    # Match patterns like "5-deurs" or "5 -deurs" (with optional space)
    match = re.search(r"(\d+)\s*-deurs", text, re.IGNORECASE)
    if match:
        return f"{match.group(1)}-deurs"
    return None

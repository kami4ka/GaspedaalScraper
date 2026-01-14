"""Data models for Gaspedaal.nl scraper."""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional, List, Set


@dataclass
class CarListing:
    """Represents a car listing from Gaspedaal.nl."""

    title: str
    make: Optional[str] = None
    model: Optional[str] = None
    price: Optional[int] = None
    year: Optional[int] = None
    mileage: Optional[int] = None
    fuel_type: Optional[str] = None
    engine_size: Optional[str] = None
    power: Optional[str] = None
    transmission: Optional[str] = None
    body_type: Optional[str] = None
    color: Optional[str] = None
    doors: Optional[str] = None
    location: Optional[str] = None
    image_url: Optional[str] = None
    sources: Optional[str] = None
    scraped_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)


class ListingCollection:
    """Collection of car listings with deduplication."""

    def __init__(self):
        self.listings: List[CarListing] = []
        self._seen_titles: Set[str] = set()

    def add(self, listing: CarListing) -> bool:
        """Add listing if not duplicate. Returns True if added."""
        key = f"{listing.title}_{listing.price}"
        if key in self._seen_titles:
            return False
        self._seen_titles.add(key)
        self.listings.append(listing)
        return True

    def add_many(self, listings: List[CarListing]) -> int:
        """Add multiple listings. Returns count of new listings added."""
        return sum(1 for listing in listings if self.add(listing))

    def to_dicts(self) -> List[dict]:
        """Convert all listings to dictionaries."""
        return [listing.to_dict() for listing in self.listings]

    def __len__(self) -> int:
        return len(self.listings)

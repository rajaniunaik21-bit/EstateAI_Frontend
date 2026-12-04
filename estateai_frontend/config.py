"""Central configuration for EstateAI: paths, theme colours and demo locality data."""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
APP_NAME = "EstateAI"
TAGLINE = "AI-based property valuation and price prediction"

CSS_PATH = BASE_DIR / "assets" / "style.css"


NAVY = "#0B1F3A"
NAVY_2 = "#14305A"
EMERALD = "#10B981"
EMERALD_DARK = "#047857"
AMBER = "#D97706"
GREY = "#64748B"

DEMO_NOTICE = (
    "All listings and predictions in this app are demonstration data generated for a student "
    "project. They are not verified real properties and must not be used for financial decisions."
)

CITY_CODES = {"Bengaluru": "BLR", "Mysuru": "MYS", "Mangaluru": "MNG"}
CITY_CENTERS = {
    "Bengaluru": (12.9716, 77.5946),
    "Mysuru": (12.2958, 76.6394),
    "Mangaluru": (12.9141, 74.8560),
}
KARNATAKA_CENTER = (14.0, 76.0)

# Approximate locality centres and an illustrative base rate (Rs per sq ft) used by the DEMO model.
LOCALITY_PROFILE = {
    "Bengaluru": {
        "Whitefield": {"lat": 12.9698, "lng": 77.7500, "ppsf": 8200},
        "Electronic City": {"lat": 12.8452, "lng": 77.6602, "ppsf": 6200},
        "Indiranagar": {"lat": 12.9784, "lng": 77.6408, "ppsf": 16500},
        "Hebbal": {"lat": 13.0358, "lng": 77.5970, "ppsf": 9500},
        "Sarjapur Road": {"lat": 12.9100, "lng": 77.6870, "ppsf": 7800},
    },
    "Mysuru": {
        "Vijayanagar": {"lat": 12.3367, "lng": 76.6001, "ppsf": 5200},
        "Hebbal": {"lat": 12.3600, "lng": 76.6150, "ppsf": 4800},
        "Jayalakshmipuram": {"lat": 12.3128, "lng": 76.6247, "ppsf": 6800},
    },
    "Mangaluru": {
        "Kadri": {"lat": 12.8890, "lng": 74.8530, "ppsf": 6400},
        "Bejai": {"lat": 12.8850, "lng": 74.8450, "ppsf": 7000},
    },
}

PROPERTY_TYPES = ["Apartment", "Builder Floor", "Independent House", "Villa"]
PARKING_OPTIONS = ["None", "Open", "Covered"]
BHK_OPTIONS = [1, 2, 3, 4, 5]
RENT_YIELD_MONTHLY = 0.0023  # demo: monthly rent ~ 0.23% of sale value

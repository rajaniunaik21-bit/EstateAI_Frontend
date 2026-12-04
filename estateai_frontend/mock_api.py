"""mock_api.py - the ONLY data/logic module of this frontend-only project.

Everything here is DEMONSTRATION data generated in memory (no database, no ML model, no network).
When you build the real backend, replace the bodies of these functions with calls to FastAPI
(requests.get/post) that return the same DataFrames / dicts. The pages and components do not change.

Demo stations/amenities coordinates are approximate. Mysuru and Mangaluru have no metro, so their
"transit" points are railway stations.
"""
from __future__ import annotations

import math
import random

import pandas as pd
import streamlit as st

from config import CITY_CODES, LOCALITY_PROFILE, PARKING_OPTIONS, PROPERTY_TYPES, RENT_YIELD_MONTHLY
from utils.helpers import clamp

# ------------------------------------------------------------------ valuation (mock model)
FEATURE_COLUMNS = [
    "city", "locality", "property_type", "bhk", "area_sqft",
    "bathrooms", "age_years", "floor", "parking",
]

TYPE_MULT = {"Apartment": 1.0, "Builder Floor": 1.05, "Independent House": 1.15, "Villa": 1.35}
BHK_MULT = {1: 1.06, 2: 1.0, 3: 0.97, 4: 0.95, 5: 0.94}
PARKING_MULT = {"None": 0.97, "Open": 1.0, "Covered": 1.03}


def _clamp_unused(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def base_rate(city: str, locality: str) -> float:
    """Illustrative base rate (Rs/sq ft) for a locality; falls back to the city average."""
    profiles = LOCALITY_PROFILE.get(city, {})
    if locality in profiles:
        return float(profiles[locality]["ppsf"])
    if profiles:
        return sum(p["ppsf"] for p in profiles.values()) / len(profiles)
    return 6000.0


class MockValuationModel:
    """Transparent rule-based stand-in for the XGBoost model (DEMO ONLY)."""

    name = "Demo rule-based model (not trained)"
    is_mock = True
    supports_interval = True
    interval_pct = 0.07

    def predict(self, f: dict) -> dict:
        ptype = f.get("property_type", "Apartment")
        bhk = int(f.get("bhk", 2))
        area = float(f.get("area_sqft", 1000))
        baths = int(f.get("bathrooms", bhk))
        age = float(f.get("age_years", 5))
        floor = int(f.get("floor", 1))
        base = base_rate(f.get("city", ""), f.get("locality", ""))

        multi_storey = ptype in ("Apartment", "Builder Floor")
        factors = [
            ("Property type", TYPE_MULT.get(ptype, 1.0)),
            ("BHK configuration", BHK_MULT.get(bhk, 0.94)),
            ("Built-up area", clamp(1 - 0.00004 * (area - 1200), 0.92, 1.05)),
            ("Property age", max(0.65, 1 - 0.012 * age)),
            ("Floor level", 1 + min(max(floor, 0), 15) * 0.006 if multi_storey else 1.0),
            ("Parking", PARKING_MULT.get(f.get("parking", "Open"), 1.0)),
            ("Bathrooms vs BHK", clamp(1 + 0.01 * (baths - bhk), 0.97, 1.03)),
        ]
        mult = 1.0
        for _, m in factors:
            mult *= m
        ppsf = base * mult
        value = ppsf * area
        return {
            "value": value,
            "ppsf": ppsf,
            "base_ppsf": base,
            "factors": factors,
            "low": value * (1 - self.interval_pct),
            "high": value * (1 + self.interval_pct),
            "supports_interval": True,
        }



def mock_predict(features: dict) -> dict:
    return MockValuationModel().predict(features)

# ------------------------------------------------------------------ location





def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi, dlmb = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _with_distance(lat: float, lng: float, frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out["distance_km"] = [haversine_km(lat, lng, a, b) for a, b in zip(out["lat"], out["lng"])]
    return out.sort_values("distance_km")


def nearby_stations(lat: float, lng: float, city: str, stations: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    """Closest n stations in the same city, with a `distance_km` column."""
    city_df = stations[stations["city"] == city]
    if city_df.empty:
        return city_df.assign(distance_km=[])
    return _with_distance(lat, lng, city_df).head(n).reset_index(drop=True)


def nearest_station(lat: float, lng: float, city: str, stations: pd.DataFrame):
    """Return (name, distance_km, kind) or (None, None, None)."""
    near = nearby_stations(lat, lng, city, stations, n=1)
    if near.empty:
        return None, None, None
    r = near.iloc[0]
    return r["name"], float(r["distance_km"]), r["kind"]


def landmark_distances(lat: float, lng: float, city: str, amenities: pd.DataFrame, n: int = 6) -> pd.DataFrame:
    city_df = amenities[amenities["city"] == city]
    if city_df.empty:
        return city_df.assign(distance_km=[])
    return _with_distance(lat, lng, city_df).head(n).reset_index(drop=True)


def geocode(query: str):
    """Optional Geopy hook. Returns (lat, lng) or None. Needs `pip install geopy` and internet."""
    try:
        from geopy.geocoders import Nominatim

        loc = Nominatim(user_agent="estateai-student-project").geocode(query, timeout=8)
        return (loc.latitude, loc.longitude) if loc else None
    except Exception:
        return None
# ------------------------------------------------------------------ sample data





STATIONS = [
    ("Whitefield (Kadugodi)", "Bengaluru", 12.9955, 77.7575, "Metro"),
    ("Baiyappanahalli", "Bengaluru", 12.9907, 77.6525, "Metro"),
    ("Indiranagar", "Bengaluru", 12.9784, 77.6408, "Metro"),
    ("Majestic (Kempegowda)", "Bengaluru", 12.9757, 77.5726, "Metro"),
    ("Nagawara", "Bengaluru", 13.0450, 77.6200, "Metro"),
    ("Silk Board", "Bengaluru", 12.9170, 77.6230, "Metro"),
    ("Electronic City", "Bengaluru", 12.8492, 77.6704, "Metro"),
    ("Mysuru Junction", "Mysuru", 12.3170, 76.6520, "Railway"),
    ("Mangaluru Central", "Mangaluru", 12.8660, 74.8420, "Railway"),
]

AMENITIES = [
    ("Phoenix Marketcity", "Bengaluru", "Mall", 12.9959, 77.6970),
    ("ITPL Tech Park", "Bengaluru", "IT park", 12.9857, 77.7380),
    ("Manipal Hospital (Old Airport Rd)", "Bengaluru", "Hospital", 12.9588, 77.6482),
    ("Manyata Tech Park", "Bengaluru", "IT park", 13.0475, 77.6215),
    ("Forum Mall Koramangala", "Bengaluru", "Mall", 12.9346, 77.6112),
    ("Infosys Electronic City", "Bengaluru", "IT park", 12.8440, 77.6610),
    ("Sarjapur Road Tech Hub", "Bengaluru", "IT park", 12.9115, 77.6870),
    ("Mysore Palace", "Mysuru", "Landmark", 12.3052, 76.6552),
    ("KR Hospital", "Mysuru", "Hospital", 12.3092, 76.6488),
    ("Mysuru Zoo", "Mysuru", "Landmark", 12.3000, 76.6600),
    ("KMC Hospital Attavar", "Mangaluru", "Hospital", 12.8683, 74.8420),
    ("City Centre Mall", "Mangaluru", "Mall", 12.8740, 74.8420),
    ("Panambur Beach", "Mangaluru", "Landmark", 12.9440, 74.8070),
]

NAME_A = ["Lakeview", "Palm Grove", "Green Court", "Skyline", "Orchid", "Maple", "Sunrise",
          "Cedar Park", "Harmony", "Royal", "Silver Oak", "Blue Ridge", "Meadow", "Aster",
          "Jade", "Coral", "Willow", "Summit", "Tulip", "Ivy"]
NAME_B = ["Residency", "Heights", "Enclave", "Towers", "Villas", "Homes", "Gardens", "Court"]
AMENITY_POOL = ["Gym", "Swimming pool", "Clubhouse", "24x7 security", "Power backup", "Lift",
                "Children's play area", "Landscaped garden", "Rainwater harvesting",
                "Jogging track", "Community hall", "Visitor parking"]
AREA_RANGE = {1: (550, 750), 2: (950, 1250), 3: (1350, 1850), 4: (2000, 2800), 5: (3000, 4000)}


def build_stations() -> pd.DataFrame:
    return pd.DataFrame(STATIONS, columns=["name", "city", "lat", "lng", "kind"])


def build_amenities() -> pd.DataFrame:
    return pd.DataFrame(AMENITIES, columns=["name", "city", "category", "lat", "lng"])


def build_properties(seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    stations = build_stations()
    rows, used, pid = [], set(), 1
    per_locality = {"Bengaluru": 5, "Mysuru": 4, "Mangaluru": 4}

    for city, localities in LOCALITY_PROFILE.items():
        for locality, prof in localities.items():
            for _ in range(per_locality[city]):
                ptype = rng.choices(PROPERTY_TYPES, weights=[6, 2, 2, 1])[0]
                bhk = rng.choice([3, 4, 5]) if ptype == "Villa" else rng.choice([1, 2, 2, 3, 3, 4])
                area = rng.randrange(*AREA_RANGE[bhk], 10)
                baths = max(1, bhk - rng.choice([0, 0, 1]))
                age = rng.choice([0, 1, 2, 3, 5, 8, 12, 15])
                multi = ptype in ("Apartment", "Builder Floor")
                floor = rng.randint(0, 14) if multi else 0
                total_floors = floor + rng.randint(1, 6) if multi else rng.randint(1, 3)
                parking = rng.choices(PARKING_OPTIONS, weights=[1, 3, 4])[0]
                furnishing = rng.choice(["Unfurnished", "Semi-furnished", "Fully furnished"])
                lat = prof["lat"] + rng.uniform(-0.008, 0.008)
                lng = prof["lng"] + rng.uniform(-0.008, 0.008)

                feats = dict(city=city, locality=locality, property_type=ptype, bhk=bhk,
                             area_sqft=area, bathrooms=baths, age_years=age, floor=floor, parking=parking)
                value = mock_predict(feats)["value"]

                if rng.random() < 0.22:
                    listing = "Rent"
                    predicted = round(value * RENT_YIELD_MONTHLY / 500) * 500
                    asking = round(predicted * rng.uniform(0.90, 1.15) / 500) * 500
                else:
                    listing = "Buy"
                    predicted = round(value / 10000) * 10000
                    asking = round(value * rng.uniform(0.85, 1.18) / 10000) * 10000

                while True:
                    name = f"{rng.choice(NAME_A)} {rng.choice(NAME_B)}"
                    if name not in used:
                        used.add(name)
                        break

                st_name, st_km, st_kind = nearest_station(lat, lng, city, stations)
                amenities = rng.sample(AMENITY_POOL, rng.randint(5, 8))
                rows.append({
                    "id": pid, "name": name, "city": city, "locality": locality,
                    "address": f"{name}, {locality}, {city}, Karnataka (demo address)",
                    "lat": round(lat, 6), "lng": round(lng, 6),
                    "property_type": ptype, "bhk": bhk, "bathrooms": baths, "area_sqft": area,
                    "age_years": age, "floor": floor, "total_floors": total_floors,
                    "parking": parking, "furnishing": furnishing, "listing_type": listing,
                    "asking_price": float(asking), "predicted_value": float(predicted),
                    "price_per_sqft": round(asking / area, 1),
                    "nearest_station": st_name, "station_kind": st_kind,
                    "metro_distance_km": round(st_km, 2) if st_km is not None else None,
                    "amenities": "|".join(amenities),
                    "description": (
                        f"A {age}-year-old {ptype.lower()} with {bhk} BHK and {baths} bathrooms "
                        f"in {locality}, {city}. {furnishing} with {parking.lower()} parking. "
                        "This is a demonstration listing created for the EstateAI project."
                    ),
                })
                pid += 1
    return pd.DataFrame(rows)
# ------------------------------------------------------------------ valuation service




def estimate_value(features: dict) -> dict:
    model = MockValuationModel()
    out = model.predict(features)
    value = out["value"]
    factors = [(label, m, (m - 1) * 100) for label, m in out.get("factors", [])]
    explanation = []
    if out.get("base_ppsf"):
        explanation.append(
            f"Starting point: demo base rate of ₹{out['base_ppsf']:,.0f}/sq ft for "
            f"{features['locality']}, {features['city']}."
        )
        for label, m, pct in factors:
            if abs(pct) >= 0.5:
                explanation.append(f"{label}: {'+' if pct > 0 else ''}{pct:.1f}% effect on the rate.")
    else:
        explanation.append("Prediction produced by the trained XGBoost model.")
    return {
        "predicted_value": value,
        "price_per_sqft": out["ppsf"],
        "low": out.get("low") if out.get("supports_interval") else None,
        "high": out.get("high") if out.get("supports_interval") else None,
        "model_name": model.name,
        "is_mock": model.is_mock,
        "factors": factors,
        "explanation": explanation,
        "base_ppsf": out.get("base_ppsf"),
    }


def compare_to_asking(asking: float, predicted: float) -> dict:
    """Classify an asking price against the predicted value (within +/-5% counts as fair)."""
    if not predicted:
        return {"diff": 0.0, "pct": 0.0, "verdict": "No estimate", "tone": "fair"}
    diff = asking - predicted
    pct = diff / predicted * 100
    if pct < -5:
        verdict, tone = "Below estimated value", "good"
    elif pct > 5:
        verdict, tone = "Above estimated value", "high"
    else:
        verdict, tone = "Near estimated value", "fair"
    return {"diff": diff, "pct": pct, "verdict": verdict, "tone": tone}
# ------------------------------------------------------------------ recommendations




# Transparent weights for the general suitability score (also shown on the Compare page).
SUITABILITY_WEIGHTS = {"value": 0.50, "transit": 0.30, "space": 0.20}


def suitability_score(row) -> float:
    """0-100. value: asking vs estimate; transit: closeness; space: built-up area per bedroom."""
    value = clamp(50 + 5 * float(row["value_gap_pct"]) if "value_gap_pct" in row else
                  50 + 5 * (row["predicted_value"] - row["asking_price"]) / row["predicted_value"] * 100, 0, 100)
    km = row["metro_distance_km"]
    transit = clamp(100 - 15 * float(km), 0, 100) if pd.notna(km) else 0.0
    space = clamp((row["area_sqft"] / row["bhk"] - 300) / 400 * 100, 0, 100)
    w = SUITABILITY_WEIGHTS
    return round(w["value"] * value + w["transit"] * transit + w["space"] * space, 1)


def recommend(df: pd.DataFrame, prefs: dict, top_n: int = 5) -> pd.DataFrame:
    """Rule-based ranking. Points: budget 25, BHK 20, locality 15, type 10, transit 15, value 15."""
    d = df[df["listing_type"] == prefs.get("listing_type", "Buy")]
    if prefs.get("city") not in (None, "Any"):
        d = d[d["city"] == prefs["city"]]
    budget = prefs.get("budget") or 1e12
    d = d[d["asking_price"] <= budget * 1.10]  # allow a 10% stretch, flagged in the reasons
    if d.empty:
        return d.assign(reco_score=[], reasons=[])

    rows = []
    for _, r in d.iterrows():
        pts, why = 0.0, []
        if r["asking_price"] <= budget:
            pts += 20 + 5 * (1 - r["asking_price"] / budget)
            why.append("Within your budget")
        else:
            pts += 10
            why.append("Slightly above budget (within 10%)")

        pref_bhk = prefs.get("bhk")
        if pref_bhk in (None, "Any"):
            pts += 20
        elif r["bhk"] == pref_bhk:
            pts += 20
            why.append(f"Matches your {pref_bhk} BHK preference")
        elif abs(r["bhk"] - pref_bhk) == 1:
            pts += 8
            why.append(f"{r['bhk']} BHK is one step from your {pref_bhk} BHK preference")

        pref_loc = prefs.get("locality")
        if pref_loc in (None, "Any") or r["locality"] == pref_loc:
            pts += 15
            if pref_loc not in (None, "Any"):
                why.append(f"Located in {pref_loc}")

        pref_type = prefs.get("property_type")
        if pref_type in (None, "Any") or r["property_type"] == pref_type:
            pts += 10
            if pref_type not in (None, "Any"):
                why.append(f"Is a {pref_type.lower()}")

        max_km = prefs.get("max_transit_km")
        km = r["metro_distance_km"]
        if max_km is None or (pd.notna(km) and km <= max_km):
            pts += 10 + (5 * (1 - km / max_km) if max_km and pd.notna(km) else 5)
            if pd.notna(km):
                why.append(f"{km:.1f} km from {r['nearest_station']}")
        else:
            why.append(f"Farther than your preferred transit distance ({km:.1f} km)")

        gap = float(r["value_gap_pct"])
        pts += clamp(7.5 + 0.75 * gap, 0, 15)
        if gap > 5:
            why.append(f"Asking price is {gap:.0f}% below the demo estimate")
        elif gap < -5:
            why.append(f"Asking price is {abs(gap):.0f}% above the demo estimate")

        rows.append((round(pts, 1), why))

    out = d.copy()
    out["reco_score"] = [p for p, _ in rows]
    out["reasons"] = [w for _, w in rows]
    return out.sort_values("reco_score", ascending=False).head(top_n)


def recommend_with_agent(df: pd.DataFrame, prefs: dict, top_n: int = 5) -> pd.DataFrame:
    """Placeholder for the future LangGraph agent. Currently delegates to the rule-based engine."""
    return recommend(df, prefs, top_n)
# ------------------------------------------------------------------ property service





@st.cache_data(show_spinner=False)
def get_properties() -> pd.DataFrame:
    df = build_properties().copy()
    if df.empty:
        return df
    df["amenity_list"] = df["amenities"].fillna("").apply(lambda s: [a for a in s.split("|") if a])
    df["value_gap_pct"] = (df["predicted_value"] - df["asking_price"]) / df["predicted_value"] * 100
    df["predicted_ppsf"] = df["predicted_value"] / df["area_sqft"]
    df["locality_label"] = df["locality"] + " (" + df["city"].map(CITY_CODES).fillna("") + ")"
    df["search_blob"] = (df["name"] + " " + df["city"] + " " + df["locality"] + " "
                         + df["property_type"]).str.lower()
    df["suitability"] = df.apply(suitability_score, axis=1)
    return df


def get_stations() -> pd.DataFrame:
    return build_stations()


def get_amenities() -> pd.DataFrame:
    return build_amenities()


def get_property(df: pd.DataFrame, pid):
    match = df[df["id"] == pid]
    return match.iloc[0] if not match.empty else None


def cities(df: pd.DataFrame) -> list[str]:
    return sorted(df["city"].unique().tolist()) if not df.empty else []


def localities(df: pd.DataFrame, city: str | None = None) -> list[str]:
    d = df if not city or city == "All" else df[df["city"] == city]
    return sorted(d["locality"].unique().tolist())


SORT_OPTIONS = {
    "Best value (biggest discount to estimate)": ("value_gap_pct", False),
    "Asking price: low to high": ("asking_price", True),
    "Asking price: high to low": ("asking_price", False),
    "Estimated value: low to high": ("predicted_value", True),
    "Estimated value: high to low": ("predicted_value", False),
    "Nearest metro / transit": ("metro_distance_km", True),
}


def apply_filters(df: pd.DataFrame, f: dict) -> pd.DataFrame:
    if df.empty:
        return df
    d = df[df["listing_type"] == f.get("listing_type", "Buy")]
    q = (f.get("query") or "").strip().lower()
    if q:
        d = d[d["search_blob"].str.contains(q, regex=False)]
    if f.get("city") not in (None, "All"):
        d = d[d["city"] == f["city"]]
    if f.get("locality") not in (None, "All"):
        d = d[d["locality"] == f["locality"]]
    d = d[(d["asking_price"] >= f.get("budget_min", 0)) & (d["asking_price"] <= f.get("budget_max", 1e12))]
    if f.get("bhk"):
        d = d[d["bhk"].isin(f["bhk"])]
    if f.get("property_type"):
        d = d[d["property_type"].isin(f["property_type"])]
    d = d[(d["area_sqft"] >= f.get("area_min", 0)) & (d["area_sqft"] <= f.get("area_max", 100000))]
    if f.get("max_transit_km") is not None:
        d = d[d["metro_distance_km"].fillna(1e9) <= f["max_transit_km"]]
    col, asc = SORT_OPTIONS.get(f.get("sort_by"), ("value_gap_pct", False))
    return d.sort_values(col, ascending=asc)


def featured(df: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    buy = df[df["listing_type"] == "Buy"]
    return buy.sort_values("suitability", ascending=False).head(n)


def summary_stats(df: pd.DataFrame) -> dict:
    """Headline statistics are computed on sale (Buy) listings only; rents are not comparable."""
    buy = df[df["listing_type"] == "Buy"] if not df.empty else df
    return {
        "total": int(len(df)),
        "buy_count": int(len(buy)),
        "rent_count": int(len(df) - len(buy)),
        "avg_asking": float(buy["asking_price"].mean()) if len(buy) else 0.0,
        "avg_predicted": float(buy["predicted_value"].mean()) if len(buy) else 0.0,
        "city_count": int(df["city"].nunique()) if not df.empty else 0,
    }

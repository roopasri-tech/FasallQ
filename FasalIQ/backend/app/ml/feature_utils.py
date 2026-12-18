"""Shared feature encoding and agronomic helper functions."""

from typing import Dict, List

SOIL_TYPES: List[str] = ["Alluvial", "Black", "Red", "Loamy", "Sandy", "Clay", "Laterite"]
WATER_LEVELS: List[str] = ["Low", "Medium", "High"]
SEASONS: List[str] = ["Kharif", "Rabi", "Zaid", "Annual"]

SOIL_TO_IDX: Dict[str, int] = {s.lower(): i for i, s in enumerate(SOIL_TYPES)}
WATER_TO_IDX: Dict[str, int] = {w.lower(): i for i, w in enumerate(WATER_LEVELS)}
SEASON_TO_IDX: Dict[str, int] = {s.lower(): i for i, s in enumerate(SEASONS)}

FEATURE_COLUMNS = [
    "soil_idx",
    "water_idx",
    "season_idx",
    "soil_ph",
    "budget_per_acre_inr",
    "land_area_acres",
]


def encode_soil(soil_type: str) -> int:
    return SOIL_TO_IDX.get((soil_type or "Loamy").strip().lower(), 3)


def encode_water(water_level: str) -> int:
    return WATER_TO_IDX.get((water_level or "Medium").strip().lower(), 1)


def encode_season(season: str) -> int:
    return SEASON_TO_IDX.get((season or "Kharif").strip().lower(), 0)


def parse_csv_list(raw: str) -> List[str]:
    if not raw:
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]


def water_compatibility_score(crop_req: str, available: str) -> float:
    """Return 0.0-1.0 compatibility score comparing water requirement vs availability."""
    req = encode_water(crop_req)
    avail = encode_water(available)
    if avail >= req:
        return 1.0 if avail == req else 0.92
    if req - avail == 1:
        return 0.45
    return 0.12

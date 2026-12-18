"""Idempotent database seed script populating clearly-labeled SAMPLE_DEMO_DATA.

Run with:
    python -m app.database.seed
"""

from datetime import date
import logging
import math
import random

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.database.init_db import init_db
from app.database.session import SessionLocal
from app.models import (
    AuditLog,
    Crop,
    Dataset,
    FarmDetail,
    FarmerProfile,
    Market,
    MarketArrival,
    MarketPrice,
    ProfitCalculation,
    User,
)

logger = logging.getLogger(__name__)

SAMPLE_CROPS = [
    {
        "name": "Wheat",
        "category": "Cereal",
        "seasons": "Rabi",
        "suitable_soils": "Alluvial,Loamy,Clay",
        "ideal_ph_min": 6.0,
        "ideal_ph_max": 7.5,
        "water_requirement": "Medium",
        "duration_days": 125,
        "avg_yield_quintal_per_acre": 18.0,
        "avg_cost_per_acre_inr": 16500.0,
        "baseline_price_per_quintal_inr": 2450.0,
        "sustainability_score": 7.2,
        "suitable_states": "Punjab,Haryana,Uttar Pradesh,Madhya Pradesh,Rajasthan,Maharashtra",
        "description": "Staple winter cereal with reliable procurement support and moderate water demand.",
    },
    {
        "name": "Rice (Paddy)",
        "category": "Cereal",
        "seasons": "Kharif,Rabi",
        "suitable_soils": "Clay,Alluvial,Loamy",
        "ideal_ph_min": 5.5,
        "ideal_ph_max": 7.0,
        "water_requirement": "High",
        "duration_days": 135,
        "avg_yield_quintal_per_acre": 22.0,
        "avg_cost_per_acre_inr": 23000.0,
        "baseline_price_per_quintal_inr": 2320.0,
        "sustainability_score": 5.4,
        "suitable_states": "Punjab,Andhra Pradesh,West Bengal,Uttar Pradesh,Telangana,Karnataka",
        "description": "High-yielding staple grain suited to high-water irrigated regions.",
    },
    {
        "name": "Maize",
        "category": "Cereal",
        "seasons": "Kharif,Rabi,Zaid",
        "suitable_soils": "Loamy,Alluvial,Red,Sandy",
        "ideal_ph_min": 5.8,
        "ideal_ph_max": 7.5,
        "water_requirement": "Medium",
        "duration_days": 105,
        "avg_yield_quintal_per_acre": 21.0,
        "avg_cost_per_acre_inr": 15000.0,
        "baseline_price_per_quintal_inr": 2180.0,
        "sustainability_score": 7.8,
        "suitable_states": "Karnataka,Madhya Pradesh,Maharashtra,Andhra Pradesh,Uttar Pradesh,Rajasthan",
        "description": "Versatile crop with growing poultry feed and ethanol demand.",
    },
    {
        "name": "Chickpea (Gram)",
        "category": "Pulse",
        "seasons": "Rabi",
        "suitable_soils": "Black,Loamy,Sandy,Alluvial",
        "ideal_ph_min": 6.0,
        "ideal_ph_max": 8.0,
        "water_requirement": "Low",
        "duration_days": 105,
        "avg_yield_quintal_per_acre": 7.5,
        "avg_cost_per_acre_inr": 12000.0,
        "baseline_price_per_quintal_inr": 5650.0,
        "sustainability_score": 9.1,
        "suitable_states": "Madhya Pradesh,Maharashtra,Rajasthan,Karnataka,Uttar Pradesh,Gujarat",
        "description": "Nitrogen-fixing drought-resilient pulse ideal for crop rotation and sustainability.",
    },
    {
        "name": "Pigeon Pea (Tur)",
        "category": "Pulse",
        "seasons": "Kharif",
        "suitable_soils": "Black,Red,Loamy",
        "ideal_ph_min": 5.5,
        "ideal_ph_max": 7.8,
        "water_requirement": "Low",
        "duration_days": 165,
        "avg_yield_quintal_per_acre": 6.5,
        "avg_cost_per_acre_inr": 13500.0,
        "baseline_price_per_quintal_inr": 7600.0,
        "sustainability_score": 9.0,
        "suitable_states": "Maharashtra,Karnataka,Madhya Pradesh,Gujarat,Uttar Pradesh,Andhra Pradesh",
        "description": "High-protein pulse crop with strong domestic demand and soil-enriching roots.",
    },
    {
        "name": "Moong (Green Gram)",
        "category": "Pulse",
        "seasons": "Zaid,Kharif",
        "suitable_soils": "Loamy,Sandy,Alluvial,Red",
        "ideal_ph_min": 6.2,
        "ideal_ph_max": 7.8,
        "water_requirement": "Low",
        "duration_days": 70,
        "avg_yield_quintal_per_acre": 4.8,
        "avg_cost_per_acre_inr": 9500.0,
        "baseline_price_per_quintal_inr": 8100.0,
        "sustainability_score": 9.4,
        "suitable_states": "Rajasthan,Maharashtra,Madhya Pradesh,Andhra Pradesh,Gujarat,Uttar Pradesh",
        "description": "Short-duration summer/kharif pulse that enriches soil nitrogen and saves water.",
    },
    {
        "name": "Soybean",
        "category": "Oilseed",
        "seasons": "Kharif",
        "suitable_soils": "Black,Loamy,Alluvial",
        "ideal_ph_min": 6.0,
        "ideal_ph_max": 7.2,
        "water_requirement": "Medium",
        "duration_days": 100,
        "avg_yield_quintal_per_acre": 8.5,
        "avg_cost_per_acre_inr": 14500.0,
        "baseline_price_per_quintal_inr": 4850.0,
        "sustainability_score": 8.4,
        "suitable_states": "Madhya Pradesh,Maharashtra,Rajasthan,Karnataka,Gujarat",
        "description": "Major oilseed and protein crop suited to central Indian black soils.",
    },
    {
        "name": "Mustard",
        "category": "Oilseed",
        "seasons": "Rabi",
        "suitable_soils": "Alluvial,Loamy,Sandy",
        "ideal_ph_min": 6.0,
        "ideal_ph_max": 7.8,
        "water_requirement": "Low",
        "duration_days": 115,
        "avg_yield_quintal_per_acre": 7.8,
        "avg_cost_per_acre_inr": 11500.0,
        "baseline_price_per_quintal_inr": 5700.0,
        "sustainability_score": 8.6,
        "suitable_states": "Rajasthan,Uttar Pradesh,Haryana,Madhya Pradesh,Gujarat,Punjab",
        "description": "Low-water oilseed crop offering healthy returns with lower input risk.",
    },
    {
        "name": "Groundnut",
        "category": "Oilseed",
        "seasons": "Kharif,Zaid",
        "suitable_soils": "Sandy,Red,Loamy",
        "ideal_ph_min": 5.8,
        "ideal_ph_max": 7.2,
        "water_requirement": "Low",
        "duration_days": 115,
        "avg_yield_quintal_per_acre": 9.2,
        "avg_cost_per_acre_inr": 17500.0,
        "baseline_price_per_quintal_inr": 6350.0,
        "sustainability_score": 8.3,
        "suitable_states": "Gujarat,Andhra Pradesh,Rajasthan,Karnataka,Maharashtra,Tamil Nadu",
        "description": "Oilseed legume thriving in light sandy-loam soils with strong edible oil demand.",
    },
    {
        "name": "Cotton",
        "category": "Cash Crop",
        "seasons": "Kharif",
        "suitable_soils": "Black,Alluvial,Red",
        "ideal_ph_min": 6.0,
        "ideal_ph_max": 8.0,
        "water_requirement": "Medium",
        "duration_days": 170,
        "avg_yield_quintal_per_acre": 8.0,
        "avg_cost_per_acre_inr": 25000.0,
        "baseline_price_per_quintal_inr": 6950.0,
        "sustainability_score": 5.8,
        "suitable_states": "Gujarat,Maharashtra,Telangana,Andhra Pradesh,Punjab,Rajasthan,Karnataka",
        "description": "High-value fibre crop; requires careful pest management and price risk monitoring.",
    },
    {
        "name": "Onion",
        "category": "Vegetable",
        "seasons": "Rabi,Kharif,Zaid",
        "suitable_soils": "Loamy,Alluvial,Black,Red",
        "ideal_ph_min": 6.0,
        "ideal_ph_max": 7.5,
        "water_requirement": "Medium",
        "duration_days": 120,
        "avg_yield_quintal_per_acre": 85.0,
        "avg_cost_per_acre_inr": 34000.0,
        "baseline_price_per_quintal_inr": 1650.0,
        "sustainability_score": 6.5,
        "suitable_states": "Maharashtra,Karnataka,Gujarat,Madhya Pradesh,Rajasthan,Andhra Pradesh",
        "description": "High-return horticultural crop with significant seasonal price volatility.",
    },
    {
        "name": "Tomato",
        "category": "Vegetable",
        "seasons": "Kharif,Rabi,Zaid",
        "suitable_soils": "Loamy,Red,Alluvial,Sandy",
        "ideal_ph_min": 6.0,
        "ideal_ph_max": 7.0,
        "water_requirement": "Medium",
        "duration_days": 100,
        "avg_yield_quintal_per_acre": 110.0,
        "avg_cost_per_acre_inr": 42000.0,
        "baseline_price_per_quintal_inr": 1450.0,
        "sustainability_score": 6.4,
        "suitable_states": "Andhra Pradesh,Karnataka,Madhya Pradesh,Maharashtra,Gujarat,Uttar Pradesh",
        "description": "Fast-cash vegetable crop; sensitive to harvest-time oversupply and gluts.",
    },
    {
        "name": "Potato",
        "category": "Vegetable",
        "seasons": "Rabi",
        "suitable_soils": "Loamy,Alluvial,Sandy",
        "ideal_ph_min": 5.2,
        "ideal_ph_max": 6.8,
        "water_requirement": "Medium",
        "duration_days": 95,
        "avg_yield_quintal_per_acre": 95.0,
        "avg_cost_per_acre_inr": 38000.0,
        "baseline_price_per_quintal_inr": 1350.0,
        "sustainability_score": 6.7,
        "suitable_states": "Uttar Pradesh,West Bengal,Punjab,Gujarat,Madhya Pradesh,Bihar",
        "description": "Cool-season tuber crop with high yield potential and cold-storage opportunity.",
    },
    {
        "name": "Millet (Bajra)",
        "category": "Millet",
        "seasons": "Kharif,Zaid",
        "suitable_soils": "Sandy,Loamy,Red,Laterite",
        "ideal_ph_min": 5.5,
        "ideal_ph_max": 8.2,
        "water_requirement": "Low",
        "duration_days": 85,
        "avg_yield_quintal_per_acre": 10.0,
        "avg_cost_per_acre_inr": 9000.0,
        "baseline_price_per_quintal_inr": 2650.0,
        "sustainability_score": 9.6,
        "suitable_states": "Rajasthan,Uttar Pradesh,Gujarat,Haryana,Maharashtra,Karnataka",
        "description": "Climate-resilient nutri-cereal requiring minimal water and low budget.",
    },
    {
        "name": "Turmeric",
        "category": "Spice",
        "seasons": "Annual,Kharif",
        "suitable_soils": "Loamy,Red,Alluvial,Laterite",
        "ideal_ph_min": 5.5,
        "ideal_ph_max": 7.2,
        "water_requirement": "Medium",
        "duration_days": 240,
        "avg_yield_quintal_per_acre": 24.0,
        "avg_cost_per_acre_inr": 45000.0,
        "baseline_price_per_quintal_inr": 9800.0,
        "sustainability_score": 7.9,
        "suitable_states": "Telangana,Maharashtra,Andhra Pradesh,Karnataka,Tamil Nadu",
        "description": "Long-duration high-value spice with growing export and nutraceutical demand.",
    },
]

SAMPLE_MARKETS = [
    {"name": "Lasalgaon APMC", "district": "Nashik", "state": "Maharashtra", "market_type": "APMC Mandi"},
    {"name": "Azadpur Mandi", "district": "North Delhi", "state": "Uttar Pradesh", "market_type": "Wholesale Hub"},
    {"name": "Ludhiana Grain Market", "district": "Ludhiana", "state": "Punjab", "market_type": "APMC Mandi"},
    {"name": "Indore Mandi", "district": "Indore", "state": "Madhya Pradesh", "market_type": "APMC Mandi"},
    {"name": "Yeshwanthpur APMC", "district": "Bengaluru", "state": "Karnataka", "market_type": "APMC Mandi"},
    {"name": "Guntur Mirchi & Crop Yard", "district": "Guntur", "state": "Andhra Pradesh", "market_type": "APMC Mandi"},
    {"name": "Rajkot Marketing Yard", "district": "Rajkot", "state": "Gujarat", "market_type": "APMC Mandi"},
    {"name": "Jaipur Muhana Mandi", "district": "Jaipur", "state": "Rajasthan", "market_type": "APMC Mandi"},
]

MONTH_TO_SEASON = {
    1: "Rabi",
    2: "Rabi",
    3: "Zaid",
    4: "Zaid",
    5: "Zaid",
    6: "Kharif",
    7: "Kharif",
    8: "Kharif",
    9: "Kharif",
    10: "Rabi",
    11: "Rabi",
    12: "Rabi",
}


def seed_database(db: Session) -> dict:
    """Populate database with demo users, crops, markets, and 12 months of sample data."""
    rng = random.Random(42)  # Deterministic sample data generation
    stats = {"users": 0, "crops": 0, "markets": 0, "prices": 0, "arrivals": 0}

    # 1. Seed Users
    admin_user = db.query(User).filter(User.email == settings.SEED_ADMIN_EMAIL).first()
    if not admin_user:
        admin_user = User(
            full_name="FasalIQ Administrator",
            email=settings.SEED_ADMIN_EMAIL,
            hashed_password=hash_password(settings.SEED_ADMIN_PASSWORD),
            role="admin",
            is_active=True,
        )
        db.add(admin_user)
        db.flush()
        stats["users"] += 1

    farmer_user = db.query(User).filter(User.email == settings.SEED_FARMER_EMAIL).first()
    if not farmer_user:
        farmer_user = User(
            full_name="Ramesh Patil",
            email=settings.SEED_FARMER_EMAIL,
            hashed_password=hash_password(settings.SEED_FARMER_PASSWORD),
            role="farmer",
            is_active=True,
        )
        db.add(farmer_user)
        db.flush()
        stats["users"] += 1

        profile = FarmerProfile(
            user_id=farmer_user.id,
            phone="9876543210",
            village="Niphad",
            district="Nashik",
            state="Maharashtra",
            preferred_language="English",
            experience_years=12,
            farming_type="Sustainable Mixed",
            bio="Smallholder farmer focused on water-efficient crop rotation and better mandi timing.",
        )
        db.add(profile)

        farm = FarmDetail(
            user_id=farmer_user.id,
            farm_name="Green Valley Plot A",
            location="Niphad, Nashik",
            state="Maharashtra",
            land_area_acres=5.0,
            soil_type="Black",
            soil_ph=6.8,
            water_availability="Medium",
            irrigation_source="Drip Irrigation",
            default_budget_inr=90000.0,
            previous_crop="Soybean",
            notes="Well-drained black cotton soil plot suitable for pulses, oilseeds, and onion.",
        )
        db.add(farm)

    # 2. Seed Crops
    crop_map = {}
    for cdata in SAMPLE_CROPS:
        crop = db.query(Crop).filter(Crop.name == cdata["name"]).first()
        if not crop:
            crop = Crop(**cdata, is_active=True)
            db.add(crop)
            db.flush()
            stats["crops"] += 1
        crop_map[crop.name] = crop

    # 3. Seed Markets
    market_list = []
    for mdata in SAMPLE_MARKETS:
        market = (
            db.query(Market)
            .filter(Market.name == mdata["name"], Market.state == mdata["state"])
            .first()
        )
        if not market:
            market = Market(**mdata, is_active=True)
            db.add(market)
            db.flush()
            stats["markets"] += 1
        market_list.append(market)

    # 4. Seed 12 months of sample prices & arrivals (only if empty)
    existing_prices = db.query(MarketPrice).count()
    if existing_prices == 0:
        # Fixed 12-month window ending Dec 2025 for clean historical charts
        months = [
            (2025, m) for m in range(1, 13)
        ]
        # Per-crop volatility profile so risk analysis shows real Low, Medium, and High levels
        volatility_map = {
            "Onion": 0.34,
            "Tomato": 0.42,
            "Potato": 0.24,
            "Cotton": 0.16,
            "Soybean": 0.14,
            "Turmeric": 0.22,
            "Groundnut": 0.12,
            "Pigeon Pea (Tur)": 0.13,
            "Moong (Green Gram)": 0.11,
            "Chickpea (Gram)": 0.08,
            "Mustard": 0.09,
            "Wheat": 0.06,
            "Rice (Paddy)": 0.07,
            "Maize": 0.10,
            "Millet (Bajra)": 0.08,
        }
        # Supply pressure profile (some crops intentionally show oversupply warning in recent months)
        supply_bias_map = {
            "Tomato": 1.28,
            "Onion": 1.22,
            "Potato": 1.12,
            "Rice (Paddy)": 1.05,
            "Cotton": 1.08,
            "Chickpea (Gram)": 0.84,
            "Pigeon Pea (Tur)": 0.80,
            "Moong (Green Gram)": 0.78,
            "Mustard": 0.88,
            "Millet (Bajra)": 0.82,
            "Turmeric": 0.86,
        }

        price_objects = []
        arrival_objects = []

        for crop_name, crop in crop_map.items():
            base_price = crop.baseline_price_per_quintal_inr
            vol = volatility_map.get(crop_name, 0.12)
            supply_bias = supply_bias_map.get(crop_name, 0.96)
            # Pick 3 primary markets per crop for realistic comparison
            chosen_markets = market_list[:4] if crop.category in ("Cereal", "Vegetable") else market_list[2:6]
            for m_idx, market in enumerate(chosen_markets):
                market_factor = 0.95 + (m_idx * 0.035)
                phase = rng.uniform(0, math.pi * 2)
                for year, month in months:
                    rec_date = date(year, month, 15)
                    season = MONTH_TO_SEASON[month]
                    seasonal_wave = math.sin((month / 12.0) * 2 * math.pi + phase)
                    # Inverse relationship: higher arrivals slightly lower price
                    noise = rng.uniform(-vol * 0.35, vol * 0.35)
                    price_multiplier = max(0.62, 1.0 + (seasonal_wave * vol) + noise)
                    modal_price = round(base_price * market_factor * price_multiplier, 2)
                    spread = max(0.04, vol * 0.3)
                    min_price = round(modal_price * (1 - spread), 2)
                    max_price = round(modal_price * (1 + spread), 2)
                    demand_index = round(
                        min(96.0, max(24.0, 62.0 - (seasonal_wave * 18.0) + rng.uniform(-6, 8) + (1.0 - supply_bias) * 35.0)),
                        1,
                    )

                    price_objects.append(
                        MarketPrice(
                            crop_id=crop.id,
                            market_id=market.id,
                            price_date=rec_date,
                            season=season,
                            min_price_inr=min_price,
                            max_price_inr=max_price,
                            modal_price_inr=modal_price,
                            demand_index=demand_index,
                            data_source="SAMPLE_DEMO_DATA",
                        )
                    )

                    base_demand = 420.0 + (m_idx * 90.0) + (crop.avg_yield_quintal_per_acre * 6.0)
                    demand_tonnes = round(base_demand * rng.uniform(0.92, 1.12), 1)
                    arrival_ratio = max(0.55, supply_bias + (seasonal_wave * 0.22) + rng.uniform(-0.1, 0.12))
                    arrival_tonnes = round(demand_tonnes * arrival_ratio, 1)

                    arrival_objects.append(
                        MarketArrival(
                            crop_id=crop.id,
                            market_id=market.id,
                            arrival_date=rec_date,
                            season=season,
                            arrival_tonnes=arrival_tonnes,
                            estimated_demand_tonnes=demand_tonnes,
                            supply_pressure_ratio=round(arrival_tonnes / max(demand_tonnes, 1.0), 3),
                            data_source="SAMPLE_DEMO_DATA",
                        )
                    )

        db.bulk_save_objects(price_objects)
        db.bulk_save_objects(arrival_objects)
        stats["prices"] = len(price_objects)
        stats["arrivals"] = len(arrival_objects)

        # Sample profit calculation for demo farmer
        chickpea = crop_map.get("Chickpea (Gram)")
        if chickpea and db.query(ProfitCalculation).filter(ProfitCalculation.user_id == farmer_user.id).count() == 0:
            land = 5.0
            total_cost = 60000.0
            exp_yield = chickpea.avg_yield_quintal_per_acre * land
            exp_price = chickpea.baseline_price_per_quintal_inr
            exp_rev = exp_yield * exp_price
            exp_profit = exp_rev - total_cost
            db.add(
                ProfitCalculation(
                    user_id=farmer_user.id,
                    crop_id=chickpea.id,
                    crop_name=chickpea.name,
                    land_area_acres=land,
                    seed_cost_inr=12000.0,
                    fertilizer_cost_inr=10000.0,
                    pesticide_cost_inr=5000.0,
                    labor_cost_inr=18000.0,
                    irrigation_cost_inr=6000.0,
                    machinery_cost_inr=7000.0,
                    other_cost_inr=2000.0,
                    total_cost_inr=total_cost,
                    expected_yield_quintals=exp_yield,
                    expected_price_per_quintal_inr=exp_price,
                    expected_revenue_inr=exp_rev,
                    expected_profit_inr=exp_profit,
                    profit_per_acre_inr=exp_profit / land,
                    roi_percent=round((exp_profit / total_cost) * 100, 2),
                    expense_breakdown_json={
                        "Seeds": 12000.0,
                        "Fertilizers": 10000.0,
                        "Pesticides": 5000.0,
                        "Labor": 18000.0,
                        "Irrigation": 6000.0,
                        "Machinery": 7000.0,
                        "Other": 2000.0,
                    },
                    notes="Sample baseline calculation for Rabi Chickpea rotation.",
                )
            )

        # Record initial sample dataset log
        if db.query(Dataset).count() == 0:
            db.add(
                Dataset(
                    filename="initial_sample_seed_2025.csv",
                    dataset_type="market_prices",
                    source_label="SAMPLE_DEMO_DATA",
                    row_count=len(price_objects),
                    imported_count=len(price_objects),
                    skipped_count=0,
                    status="completed",
                    uploaded_by=admin_user.id,
                )
            )
            db.add(
                Dataset(
                    filename="initial_sample_arrivals_2025.csv",
                    dataset_type="market_arrivals",
                    source_label="SAMPLE_DEMO_DATA",
                    row_count=len(arrival_objects),
                    imported_count=len(arrival_objects),
                    skipped_count=0,
                    status="completed",
                    uploaded_by=admin_user.id,
                )
            )

        db.add(
            AuditLog(
                user_id=admin_user.id,
                action="SEED_DATABASE",
                resource_type="system",
                resource_id="initial",
                details=f"Seeded {stats['crops']} crops, {stats['markets']} markets, {stats['prices']} prices, {stats['arrivals']} arrivals (SAMPLE_DEMO_DATA).",
            )
        )

    db.commit()
    return stats


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    init_db()
    with SessionLocal() as db:
        result = seed_database(db)
        logger.info("Seed complete: %s", result)


if __name__ == "__main__":
    main()

"""Hybrid AI + agronomic rule-based crop recommendation engine."""

from typing import Dict, List
from sqlalchemy.orm import Session

from app.ml.feature_utils import parse_csv_list, water_compatibility_score
from app.ml.predictor import predictor
from app.models import Crop, CropRecommendation
from app.schemas.recommendation import RecommendationRequest
from app.services.market_service import compute_crop_market_snapshot

RECOMMENDATION_DISCLAIMER = (
    "Recommendations combine machine learning trained on sample agronomic data with "
    "rule-based agricultural constraints and sample market records. Profit, yield, and "
    "price figures are estimates only and NOT guaranteed future outcomes."
)


def _soil_match_score(suitable_soils: List[str], soil_type: str) -> float:
    lower = [s.lower() for s in suitable_soils]
    target = soil_type.strip().lower()
    if target in lower:
        return 1.0
    # Loamy soil works reasonably across most crops
    if target == "loamy" or "loamy" in lower:
        return 0.65
    return 0.25


def _season_match_score(seasons: List[str], chosen_season: str) -> float:
    lower = [s.lower() for s in seasons]
    target = chosen_season.strip().lower()
    if target in lower or "annual" in lower:
        return 1.0
    return 0.18


def _ph_match_score(ph_min: float, ph_max: float, soil_ph) -> float:
    if soil_ph is None:
        return 0.78
    if ph_min <= soil_ph <= ph_max:
        return 1.0
    dist = min(abs(soil_ph - ph_min), abs(soil_ph - ph_max))
    if dist <= 0.6:
        return 0.72
    if dist <= 1.2:
        return 0.42
    return 0.18


def _state_match_score(suitable_states: str, location: str) -> float:
    states = [s.lower() for s in parse_csv_list(suitable_states)]
    if not states or "all" in states:
        return 0.85
    loc = location.strip().lower()
    if any(s in loc for s in states):
        return 1.0
    return 0.68


def _preference_boost(crop_name: str, category: str, preferences: str) -> float:
    if not preferences:
        return 0.0
    pref = preferences.strip().lower()
    if not pref:
        return 0.0
    tokens = [t.strip() for t in pref.replace("/", ",").split(",") if t.strip()]
    for token in tokens:
        if token in crop_name.lower() or token in category.lower():
            return 8.0
    return 0.0


def generate_top_recommendations(
    db: Session, user_id: int, req: RecommendationRequest
) -> CropRecommendation:
    """Rank all active crops using ML probability + agronomic rules + market intelligence."""
    crops = db.query(Crop).filter(Crop.is_active.is_(True)).all()
    budget_per_acre = req.budget_inr / max(req.land_area_acres, 0.1)

    ml_probs, used_ml = predictor.predict_probabilities(
        soil_type=req.soil_type,
        water_availability=req.water_availability,
        season=req.season,
        soil_ph=req.soil_ph,
        budget_per_acre_inr=budget_per_acre,
        land_area_acres=req.land_area_acres,
    )

    scored_items: List[Dict] = []
    for crop in crops:
        snap = compute_crop_market_snapshot(db, crop.id)

        soils = parse_csv_list(crop.suitable_soils)
        seasons = parse_csv_list(crop.seasons)

        season_score = _season_match_score(seasons, req.season)
        soil_score = _soil_match_score(soils, req.soil_type)
        water_score = water_compatibility_score(crop.water_requirement, req.water_availability)
        ph_score = _ph_match_score(crop.ideal_ph_min, crop.ideal_ph_max, req.soil_ph)
        state_score = _state_match_score(crop.suitable_states, req.location)

        est_cost_total = round(crop.avg_cost_per_acre_inr * req.land_area_acres, 2)
        within_budget = est_cost_total <= req.budget_inr
        if within_budget:
            budget_score = 1.0
        else:
            over_ratio = est_cost_total / max(req.budget_inr, 1.0)
            budget_score = max(0.2, 1.0 - (over_ratio - 1.0) * 0.85)

        # Market & profitability calculation
        # Subtle yield adjustment based on soil/pH/water compatibility
        yield_multiplier = 0.72 + (0.28 * ((soil_score + water_score + ph_score) / 3.0))
        expected_yield_per_acre = round(crop.avg_yield_quintal_per_acre * yield_multiplier, 2)
        expected_yield_total = round(expected_yield_per_acre * req.land_area_acres, 2)
        expected_price = snap["expected_price_inr"]
        expected_revenue = round(expected_yield_total * expected_price, 2)
        expected_profit = round(expected_revenue - est_cost_total, 2)
        profit_per_acre = round(expected_profit / req.land_area_acres, 2)
        roi_pct = round((expected_profit / est_cost_total) * 100, 2) if est_cost_total > 0 else 0.0

        # Market attractiveness & oversupply penalty
        demand_score = min(1.0, max(0.2, snap["avg_demand_index"] / 90.0))
        risk_penalty = {"Low": 0.0, "Medium": 4.5, "High": 11.0}.get(snap["oversupply_risk"], 4.0)
        sustainability_norm = min(1.0, crop.sustainability_score / 10.0)

        # Normalize ML probability cleanly (15-crop softmax can peak around 0.25-0.65)
        raw_ml_prob = ml_probs.get(crop.name, 0.0) if used_ml else 0.0
        ml_component = min(1.0, raw_ml_prob * 3.0) if used_ml else (season_score * 0.5 + soil_score * 0.5)

        # Weighted hybrid suitability score (0 - 100)
        rule_score_100 = (
            season_score * 26.0
            + soil_score * 20.0
            + water_score * 17.0
            + ph_score * 8.0
            + budget_score * 11.0
            + state_score * 5.0
            + demand_score * 7.0
            + sustainability_norm * 6.0
        )
        pref_boost = _preference_boost(crop.name, crop.category, req.crop_preferences or "")

        if used_ml:
            suitability = (rule_score_100 * 0.78) + (ml_component * 22.0) + pref_boost - risk_penalty
        else:
            suitability = rule_score_100 + pref_boost - risk_penalty

        # Penalize strongly out-of-season crops so season match always makes agronomic sense
        if season_score < 0.5:
            suitability -= 20.0
        # Extra caution when a water-intensive crop is requested on a low-water farm
        if crop.water_requirement == "High" and req.water_availability == "Low":
            suitability -= 10.0

        suitability = round(max(12.0, min(98.5, suitability)), 1)

        # Generate clear, explainable rationale
        reasons = []
        if season_score >= 0.9:
            reasons.append(f"well-suited for the {req.season} season")
        else:
            reasons.append(f"typically grown in {crop.seasons} (off-season caution for {req.season})")

        if soil_score >= 0.9:
            reasons.append(f"thrives in {req.soil_type} soil")
        if water_score >= 0.9:
            reasons.append(f"matches {req.water_availability.lower()} water availability")
        elif water_score < 0.5:
            reasons.append(f"needs {crop.water_requirement.lower()} water while plot has {req.water_availability.lower()}")

        if within_budget:
            reasons.append("fits comfortably within your budget")
        else:
            reasons.append(f"estimated cost exceeds budget by ₹{int(est_cost_total - req.budget_inr):,}")

        if snap["oversupply_risk"] == "Low":
            reasons.append("low oversupply risk with steady market demand")
        elif snap["oversupply_risk"] == "High":
            reasons.append("caution: elevated harvest arrival / oversupply risk in sample data")

        if pref_boost > 0:
            reasons.append("aligns with your crop preference")

        explanation = (
            f"Recommended because {crop.name} is "
            + ", ".join(reasons[:4])
            + f". Sustainability rating: {crop.sustainability_score:.1f}/10."
        )

        scored_items.append(
            {
                "crop_id": crop.id,
                "crop_name": crop.name,
                "category": crop.category,
                "suitability_score": suitability,
                "ml_probability_pct": round(raw_ml_prob * 100, 1) if used_ml else round(suitability * 0.65, 1),
                "sustainability_score": crop.sustainability_score,
                "duration_days": crop.duration_days,
                "expected_yield_quintals": expected_yield_total,
                "expected_yield_per_acre": expected_yield_per_acre,
                "estimated_cost_inr": est_cost_total,
                "expected_market_price_inr": expected_price,
                "expected_revenue_inr": expected_revenue,
                "expected_profit_inr": expected_profit,
                "profit_per_acre_inr": profit_per_acre,
                "roi_percent": roi_pct,
                "water_requirement": crop.water_requirement,
                "market_demand": snap["demand_label"],
                "supply_level": snap["supply_status"],
                "oversupply_risk": snap["oversupply_risk"],
                "explanation": explanation,
                "within_budget": within_budget,
            }
        )

    scored_items.sort(key=lambda x: (x["suitability_score"], x["expected_profit_inr"]), reverse=True)
    top5 = []
    for rank, item in enumerate(scored_items[:5], start=1):
        item["rank"] = rank
        top5.append(item)

    top_crop_name = top5[0]["crop_name"] if top5 else "N/A"
    model_ver = predictor.model_version

    record = CropRecommendation(
        user_id=user_id,
        location=req.location,
        land_area_acres=req.land_area_acres,
        soil_type=req.soil_type,
        soil_ph=req.soil_ph,
        water_availability=req.water_availability,
        budget_inr=req.budget_inr,
        season=req.season,
        crop_preferences=req.crop_preferences,
        top_crop_name=top_crop_name,
        model_version=model_ver,
        recommendations_json=top5,
        data_disclaimer=RECOMMENDATION_DISCLAIMER,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

"""Market risk and oversupply analysis service."""

from typing import Dict, List
from sqlalchemy.orm import Session

from app.models import Crop
from app.services.market_service import compute_crop_market_snapshot

DISCLAIMER = (
    "All risk levels, price fluctuations, and oversupply indicators are analytical "
    "estimates derived from sample historical demonstration data. They are NOT "
    "guaranteed future market outcomes."
)


def analyze_all_crop_risks(db: Session) -> Dict:
    """Compute explainable market risk assessments for all active crops."""
    crops = db.query(Crop).filter(Crop.is_active.is_(True)).order_by(Crop.name.asc()).all()
    snapshots = {c.id: compute_crop_market_snapshot(db, c.id) for c in crops}

    # Pre-identify lower-risk alternative names for recommendation fallback
    low_risk_names = [
        c.name for c in crops if snapshots[c.id]["oversupply_risk"] == "Low"
    ]
    medium_risk_names = [
        c.name for c in crops if snapshots[c.id]["oversupply_risk"] == "Medium"
    ]

    items: List[Dict] = []
    low_cnt = med_cnt = high_cnt = 0

    for crop in crops:
        snap = snapshots[crop.id]
        vol = snap["price_volatility_pct"]
        ratio = snap["supply_pressure_ratio"]
        demand = snap["avg_demand_index"]
        min_p = snap["min_price_inr"]
        max_p = snap["max_price_inr"]
        avg_p = max(snap["avg_modal_price_inr"], 1.0)
        seasonal_swing = round(((max_p - min_p) / avg_p) * 100, 1)

        # Compute transparent composite risk score (0-100)
        volatility_component = min(45.0, vol * 1.45)
        supply_component = max(0.0, min(40.0, (ratio - 0.72) * 68.0))
        demand_relief = max(0.0, min(15.0, (demand - 40.0) * 0.25))
        risk_score = round(max(8.0, min(96.0, volatility_component + supply_component - demand_relief + 10.0)), 1)

        if risk_score >= 62 or snap["oversupply_risk"] == "High":
            risk_level = "High"
            high_cnt += 1
        elif risk_score >= 38 or snap["oversupply_risk"] == "Medium":
            risk_level = "Medium"
            med_cnt += 1
        else:
            risk_level = "Low"
            low_cnt += 1

        # Build human-readable explanation
        reasons = []
        if vol >= 20:
            reasons.append(f"high historical price fluctuation ({vol:.1f}% CV)")
        elif vol >= 11:
            reasons.append(f"moderate price movement ({vol:.1f}% CV)")
        else:
            reasons.append(f"relatively stable historical prices ({vol:.1f}% CV)")

        if ratio >= 1.15:
            reasons.append(
                f"elevated market arrivals exceeding estimated demand by {(ratio - 1) * 100:.0f}% (oversupply pressure)"
            )
        elif ratio >= 0.95:
            reasons.append("balanced arrival-to-demand volumes")
        else:
            reasons.append(
                f"supply below estimated demand ({ratio:.2f} ratio), supporting firmer prices"
            )

        explanation = (
            f"{crop.name} currently shows {risk_level.lower()} market risk due to "
            + " and ".join(reasons)
            + f". Average demand index is {demand:.0f}/100 with a seasonal price range swing of {seasonal_swing:.1f}%."
        )

        # Actionable mitigation strategies
        if risk_level == "High":
            tips = [
                "Avoid dedicating 100% of acreage to this single crop; diversify with a low-risk pulse or oilseed.",
                "Plan staggered sowing or explore storage/grading before harvest peak arrivals.",
                "Monitor nearby APMC mandi arrivals weekly before finalizing harvest dispatch.",
            ]
        elif risk_level == "Medium":
            tips = [
                "Compare modal prices across at least 2–3 nearby markets to capture better spreads.",
                "Consider intercropping or rotating with nitrogen-fixing pulses to reduce input cost exposure.",
                "Keep a 10–15% cost buffer for seasonal price softening.",
            ]
        else:
            tips = [
                "Suitable anchor crop for steady farm income and crop rotation stability.",
                "Track sowing trends to avoid sudden regional over-expansion next season.",
                "Evaluate certified seeds to maximize yield efficiency at stable prices.",
            ]

        # Suggest lower-risk alternatives excluding itself
        alt_pool = [name for name in (low_risk_names + medium_risk_names) if name != crop.name]
        alternatives = alt_pool[:3]

        items.append(
            {
                "crop_id": crop.id,
                "crop_name": crop.name,
                "category": crop.category,
                "risk_level": risk_level,
                "risk_score": risk_score,
                "price_volatility_pct": vol,
                "supply_pressure_ratio": ratio,
                "avg_demand_index": demand,
                "seasonal_swing_pct": seasonal_swing,
                "oversupply_status": snap["supply_status"],
                "explanation": explanation,
                "mitigation_tips": tips,
                "suggested_alternatives": alternatives,
                "data_source": snap["data_source"],
            }
        )

    items.sort(key=lambda x: x["risk_score"], reverse=True)
    return {
        "items": items,
        "low_risk_count": low_cnt,
        "medium_risk_count": med_cnt,
        "high_risk_count": high_cnt,
        "disclaimer": DISCLAIMER,
    }

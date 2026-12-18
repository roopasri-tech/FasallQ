"""Market intelligence aggregation and statistics service."""

from collections import defaultdict
from statistics import mean, stdev
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.models import Crop, Market, MarketArrival, MarketPrice


def classify_supply_status(supply_pressure_ratio: float) -> str:
    if supply_pressure_ratio >= 1.15:
        return "High (Oversupply Pressure)"
    if supply_pressure_ratio >= 0.92:
        return "Balanced"
    return "Tight / Deficit"


def classify_demand_label(avg_demand_index: float) -> str:
    if avg_demand_index >= 68:
        return "High"
    if avg_demand_index >= 48:
        return "Medium"
    return "Low"


def classify_risk_from_metrics(price_cv_pct: float, supply_ratio: float) -> str:
    score = 0.0
    if price_cv_pct >= 20:
        score += 48
    elif price_cv_pct >= 11:
        score += 28
    else:
        score += 10

    if supply_ratio >= 1.18:
        score += 44
    elif supply_ratio >= 1.02:
        score += 24
    else:
        score += 8

    if score >= 65:
        return "High"
    if score >= 36:
        return "Medium"
    return "Low"


def compute_crop_market_snapshot(db: Session, crop_id: int) -> Dict:
    """Compute recent market intelligence stats for a single crop."""
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    prices = (
        db.query(MarketPrice)
        .filter(MarketPrice.crop_id == crop_id)
        .order_by(MarketPrice.price_date.asc())
        .all()
    )
    arrivals = (
        db.query(MarketArrival)
        .filter(MarketArrival.crop_id == crop_id)
        .order_by(MarketArrival.arrival_date.asc())
        .all()
    )

    if prices:
        modals = [p.modal_price_inr for p in prices]
        avg_price = round(mean(modals), 2)
        latest_price = round(modals[-1], 2)
        min_price = round(min(p.min_price_inr for p in prices), 2)
        max_price = round(max(p.max_price_inr for p in prices), 2)
        avg_demand = round(mean(p.demand_index for p in prices), 1)
        price_cv = round((stdev(modals) / avg_price) * 100, 2) if len(modals) > 1 and avg_price > 0 else 5.0
        first_price = modals[0]
        change_pct = round(((latest_price - first_price) / first_price) * 100, 2) if first_price > 0 else 0.0
        sources = sorted({p.data_source for p in prices})
        data_source = sources[0] if len(sources) == 1 else "MIXED_SAMPLE_AND_UPLOADED"
    else:
        base = crop.baseline_price_per_quintal_inr if crop else 2500.0
        avg_price = latest_price = base
        min_price = round(base * 0.9, 2)
        max_price = round(base * 1.1, 2)
        avg_demand = 55.0
        price_cv = 8.0
        change_pct = 0.0
        data_source = "BASELINE_ESTIMATE"

    if arrivals:
        total_arrival = round(sum(a.arrival_tonnes for a in arrivals), 1)
        total_demand = round(sum(a.estimated_demand_tonnes for a in arrivals), 1)
        supply_ratio = round(total_arrival / max(total_demand, 1.0), 3)
    else:
        total_arrival = 0.0
        total_demand = 0.0
        supply_ratio = 0.95

    # Weighted expected price slightly favors recent prices while smoothing spikes
    expected_price = round((latest_price * 0.55) + (avg_price * 0.45), 2)
    oversupply_risk = classify_risk_from_metrics(price_cv, supply_ratio)

    return {
        "crop_id": crop_id,
        "avg_modal_price_inr": avg_price,
        "latest_modal_price_inr": latest_price,
        "expected_price_inr": expected_price,
        "min_price_inr": min_price,
        "max_price_inr": max_price,
        "price_change_pct": change_pct,
        "price_volatility_pct": price_cv,
        "avg_demand_index": avg_demand,
        "demand_label": classify_demand_label(avg_demand),
        "total_arrival_tonnes": total_arrival,
        "total_demand_tonnes": total_demand,
        "supply_pressure_ratio": supply_ratio,
        "supply_status": classify_supply_status(supply_ratio),
        "oversupply_risk": oversupply_risk,
        "data_source": data_source,
    }


def get_market_summary(db: Session, season: Optional[str] = None) -> List[Dict]:
    """Return aggregated intelligence summary for every active crop."""
    crops = db.query(Crop).filter(Crop.is_active.is_(True)).order_by(Crop.name.asc()).all()
    summaries = []
    for crop in crops:
        price_q = db.query(MarketPrice).filter(MarketPrice.crop_id == crop.id)
        arrival_q = db.query(MarketArrival).filter(MarketArrival.crop_id == crop.id)
        if season:
            price_q = price_q.filter(MarketPrice.season == season)
            arrival_q = arrival_q.filter(MarketArrival.season == season)
        prices = price_q.order_by(MarketPrice.price_date.asc()).all()
        arrivals = arrival_q.order_by(MarketArrival.arrival_date.asc()).all()

        if prices:
            modals = [p.modal_price_inr for p in prices]
            avg_price = round(mean(modals), 2)
            latest_price = round(modals[-1], 2)
            min_price = round(min(p.min_price_inr for p in prices), 2)
            max_price = round(max(p.max_price_inr for p in prices), 2)
            price_change = round(((latest_price - modals[0]) / modals[0]) * 100, 2) if modals[0] > 0 else 0.0
            avg_demand = round(mean(p.demand_index for p in prices), 1)
            price_cv = round((stdev(modals) / avg_price) * 100, 2) if len(modals) > 1 and avg_price > 0 else 5.0
            data_source = prices[-1].data_source
        else:
            avg_price = latest_price = crop.baseline_price_per_quintal_inr
            min_price = round(avg_price * 0.9, 2)
            max_price = round(avg_price * 1.1, 2)
            price_change = 0.0
            avg_demand = 50.0
            price_cv = 7.0
            data_source = "BASELINE_ESTIMATE"

        total_arrival = round(sum(a.arrival_tonnes for a in arrivals), 1) if arrivals else 0.0
        total_demand = round(sum(a.estimated_demand_tonnes for a in arrivals), 1) if arrivals else 0.0
        supply_ratio = round(total_arrival / max(total_demand, 1.0), 3) if total_demand > 0 else 0.95

        summaries.append(
            {
                "crop_id": crop.id,
                "crop_name": crop.name,
                "category": crop.category,
                "avg_modal_price_inr": avg_price,
                "latest_modal_price_inr": latest_price,
                "min_price_inr": min_price,
                "max_price_inr": max_price,
                "price_change_pct": price_change,
                "avg_demand_index": avg_demand,
                "total_arrival_tonnes": total_arrival,
                "total_demand_tonnes": total_demand,
                "supply_status": classify_supply_status(supply_ratio),
                "oversupply_risk": classify_risk_from_metrics(price_cv, supply_ratio),
                "data_source": data_source,
            }
        )
    return summaries


def get_seasonal_breakdown(db: Session, crop_id: int) -> List[Dict]:
    """Compute average modal price, demand index, and supply ratio grouped by season."""
    prices = db.query(MarketPrice).filter(MarketPrice.crop_id == crop_id).all()
    arrivals = db.query(MarketArrival).filter(MarketArrival.crop_id == crop_id).all()

    by_season: Dict[str, Dict] = defaultdict(lambda: {"prices": [], "demand": [], "arrivals": 0.0, "est_demand": 0.0})
    for p in prices:
        by_season[p.season]["prices"].append(p.modal_price_inr)
        by_season[p.season]["demand"].append(p.demand_index)
    for a in arrivals:
        by_season[a.season]["arrivals"] += a.arrival_tonnes
        by_season[a.season]["est_demand"] += a.estimated_demand_tonnes

    ordered_seasons = ["Kharif", "Rabi", "Zaid", "Annual"]
    result = []
    for s in ordered_seasons:
        if s not in by_season:
            continue
        bucket = by_season[s]
        avg_p = round(mean(bucket["prices"]), 2) if bucket["prices"] else 0.0
        avg_d = round(mean(bucket["demand"]), 1) if bucket["demand"] else 0.0
        arr_t = round(bucket["arrivals"], 1)
        dem_t = round(bucket["est_demand"], 1)
        ratio = round(arr_t / max(dem_t, 1.0), 2) if dem_t > 0 else 0.0
        result.append(
            {
                "season": s,
                "avg_modal_price_inr": avg_p,
                "avg_demand_index": avg_d,
                "total_arrival_tonnes": arr_t,
                "total_demand_tonnes": dem_t,
                "supply_pressure_ratio": ratio,
            }
        )
    return result


def get_market_comparison(db: Session, crop_id: int) -> List[Dict]:
    """Compare average & latest prices across APMC markets for a crop."""
    prices = (
        db.query(MarketPrice, Market)
        .join(Market, MarketPrice.market_id == Market.id)
        .filter(MarketPrice.crop_id == crop_id)
        .order_by(MarketPrice.price_date.asc())
        .all()
    )
    arrivals = db.query(MarketArrival).filter(MarketArrival.crop_id == crop_id).all()
    arrival_by_market: Dict[int, float] = defaultdict(float)
    for a in arrivals:
        arrival_by_market[a.market_id] += a.arrival_tonnes

    grouped: Dict[int, Dict] = {}
    for p, m in prices:
        if m.id not in grouped:
            grouped[m.id] = {
                "market_id": m.id,
                "market_name": m.name,
                "district": m.district,
                "state": m.state,
                "modals": [],
                "demands": [],
            }
        grouped[m.id]["modals"].append(p.modal_price_inr)
        grouped[m.id]["demands"].append(p.demand_index)

    out = []
    for mid, info in grouped.items():
        out.append(
            {
                "market_id": info["market_id"],
                "market_name": info["market_name"],
                "district": info["district"],
                "state": info["state"],
                "avg_modal_price_inr": round(mean(info["modals"]), 2),
                "latest_modal_price_inr": round(info["modals"][-1], 2),
                "min_observed_inr": round(min(info["modals"]), 2),
                "max_observed_inr": round(max(info["modals"]), 2),
                "avg_demand_index": round(mean(info["demands"]), 1),
                "total_arrival_tonnes": round(arrival_by_market.get(mid, 0.0), 1),
            }
        )
    out.sort(key=lambda x: x["avg_modal_price_inr"], reverse=True)
    return out

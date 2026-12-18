"""Market intelligence, price trends, arrivals, comparison, and admin entry endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.database.session import get_db
from app.models import Crop, Market, MarketArrival, MarketPrice, User
from app.schemas.market import (
    MarketArrivalCreate,
    MarketArrivalResponse,
    MarketCreate,
    MarketPriceCreate,
    MarketPriceResponse,
    MarketResponse,
    MarketSummaryItem,
    PaginatedMarketPrices,
)
from app.services.audit_service import log_action
from app.services.market_service import (
    get_market_comparison,
    get_market_summary,
    get_seasonal_breakdown,
)

router = APIRouter(prefix="/markets", tags=["Market Intelligence"])


@router.get("", response_model=List[MarketResponse], summary="List all agricultural markets")
def list_markets(state: Optional[str] = Query(default=None), db: Session = Depends(get_db)):
    query = db.query(Market).filter(Market.is_active.is_(True))
    if state:
        query = query.filter(Market.state.ilike(state.strip()))
    return query.order_by(Market.state.asc(), Market.name.asc()).all()


@router.post("", response_model=MarketResponse, status_code=status.HTTP_201_CREATED, summary="Create market (Admin)")
def create_market(
    payload: MarketCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    market = Market(**payload.model_dump())
    db.add(market)
    db.flush()
    log_action(db, "CREATE_MARKET", "market", admin.id, str(market.id), f"Added {market.name}")
    db.commit()
    db.refresh(market)
    return market


@router.get("/summary", response_model=List[MarketSummaryItem], summary="Aggregated market intelligence summary")
def market_summary(season: Optional[str] = Query(default=None), db: Session = Depends(get_db)):
    return get_market_summary(db, season=season)


@router.get("/prices", response_model=PaginatedMarketPrices, summary="Paginated historical market prices")
def list_market_prices(
    crop_id: Optional[int] = Query(default=None),
    market_id: Optional[int] = Query(default=None),
    season: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=200),
    db: Session = Depends(get_db),
):
    query = (
        db.query(MarketPrice, Crop.name, Market.name, Market.state)
        .join(Crop, MarketPrice.crop_id == Crop.id)
        .join(Market, MarketPrice.market_id == Market.id)
    )
    if crop_id:
        query = query.filter(MarketPrice.crop_id == crop_id)
    if market_id:
        query = query.filter(MarketPrice.market_id == market_id)
    if season:
        query = query.filter(MarketPrice.season == season)

    total = query.count()
    rows = (
        query.order_by(MarketPrice.price_date.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    items = [
        MarketPriceResponse(
            id=p.id,
            crop_id=p.crop_id,
            crop_name=cname,
            market_id=p.market_id,
            market_name=mname,
            state=state,
            price_date=p.price_date,
            season=p.season,
            min_price_inr=p.min_price_inr,
            max_price_inr=p.max_price_inr,
            modal_price_inr=p.modal_price_inr,
            demand_index=p.demand_index,
            data_source=p.data_source,
            created_at=p.created_at,
        )
        for p, cname, mname, state in rows
    ]
    return PaginatedMarketPrices(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        data_label="SAMPLE_DEMO_DATA",
    )


@router.get("/trends/{crop_id}", summary="Historical monthly price trends for a crop")
def get_crop_price_trends(
    crop_id: int,
    market_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found.")

    query = (
        db.query(MarketPrice, Market.name)
        .join(Market, MarketPrice.market_id == Market.id)
        .filter(MarketPrice.crop_id == crop_id)
    )
    if market_id:
        query = query.filter(MarketPrice.market_id == market_id)
    rows = query.order_by(MarketPrice.price_date.asc()).all()

    # Aggregate by date when viewing across all markets
    if market_id:
        series = [
            {
                "date": p.price_date.isoformat(),
                "season": p.season,
                "min_price": p.min_price_inr,
                "max_price": p.max_price_inr,
                "modal_price": p.modal_price_inr,
                "demand_index": p.demand_index,
                "market_name": mname,
            }
            for p, mname in rows
        ]
    else:
        buckets = {}
        for p, _ in rows:
            key = p.price_date.isoformat()
            if key not in buckets:
                buckets[key] = {"season": p.season, "mins": [], "maxs": [], "modals": [], "demands": []}
            buckets[key]["mins"].append(p.min_price_inr)
            buckets[key]["maxs"].append(p.max_price_inr)
            buckets[key]["modals"].append(p.modal_price_inr)
            buckets[key]["demands"].append(p.demand_index)
        series = [
            {
                "date": dt,
                "season": v["season"],
                "min_price": round(min(v["mins"]), 2),
                "max_price": round(max(v["maxs"]), 2),
                "modal_price": round(sum(v["modals"]) / len(v["modals"]), 2),
                "demand_index": round(sum(v["demands"]) / len(v["demands"]), 1),
            }
            for dt, v in sorted(buckets.items())
        ]

    return {
        "crop_id": crop.id,
        "crop_name": crop.name,
        "category": crop.category,
        "series": series,
        "seasonal_breakdown": get_seasonal_breakdown(db, crop_id),
        "market_comparison": get_market_comparison(db, crop_id),
        "data_disclaimer": "Historical trends use clearly-labeled SAMPLE_DEMO_DATA unless replaced with verified CSV/API feeds.",
    }


@router.get("/arrivals/{crop_id}", summary="Demand vs supply arrivals time series")
def get_crop_arrivals(
    crop_id: int,
    market_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    crop = db.query(Crop).filter(Crop.id == crop_id).first()
    if not crop:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop not found.")

    query = db.query(MarketArrival).filter(MarketArrival.crop_id == crop_id)
    if market_id:
        query = query.filter(MarketArrival.market_id == market_id)
    rows = query.order_by(MarketArrival.arrival_date.asc()).all()

    buckets = {}
    for a in rows:
        key = a.arrival_date.isoformat()
        if key not in buckets:
            buckets[key] = {"season": a.season, "arrival": 0.0, "demand": 0.0}
        buckets[key]["arrival"] += a.arrival_tonnes
        buckets[key]["demand"] += a.estimated_demand_tonnes

    series = [
        {
            "date": dt,
            "season": v["season"],
            "arrival_tonnes": round(v["arrival"], 1),
            "estimated_demand_tonnes": round(v["demand"], 1),
            "supply_pressure_ratio": round(v["arrival"] / max(v["demand"], 1.0), 2),
        }
        for dt, v in sorted(buckets.items())
    ]

    return {
        "crop_id": crop.id,
        "crop_name": crop.name,
        "series": series,
        "data_source": "SAMPLE_DEMO_DATA",
    }


@router.post(
    "/prices",
    response_model=MarketPriceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add market price entry (Admin only)",
)
def add_market_price(
    payload: MarketPriceCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    crop = db.query(Crop).filter(Crop.id == payload.crop_id).first()
    market = db.query(Market).filter(Market.id == payload.market_id).first()
    if not crop or not market:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop or market not found.")
    if payload.max_price_inr < payload.min_price_inr:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="max_price_inr must be >= min_price_inr.")

    record = MarketPrice(**payload.model_dump())
    db.add(record)
    db.flush()
    log_action(db, "ADD_MARKET_PRICE", "market_price", admin.id, str(record.id), f"{crop.name} @ {market.name}")
    db.commit()
    db.refresh(record)

    return MarketPriceResponse(
        id=record.id,
        crop_id=record.crop_id,
        crop_name=crop.name,
        market_id=record.market_id,
        market_name=market.name,
        state=market.state,
        price_date=record.price_date,
        season=record.season,
        min_price_inr=record.min_price_inr,
        max_price_inr=record.max_price_inr,
        modal_price_inr=record.modal_price_inr,
        demand_index=record.demand_index,
        data_source=record.data_source,
        created_at=record.created_at,
    )


@router.delete("/prices/{price_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete price record (Admin)")
def delete_market_price(
    price_id: int,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    record = db.query(MarketPrice).filter(MarketPrice.id == price_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Price record not found.")
    db.delete(record)
    log_action(db, "DELETE_MARKET_PRICE", "market_price", admin.id, str(price_id))
    db.commit()
    return None


@router.post(
    "/arrivals",
    response_model=MarketArrivalResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add market arrival entry (Admin only)",
)
def add_market_arrival(
    payload: MarketArrivalCreate,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    crop = db.query(Crop).filter(Crop.id == payload.crop_id).first()
    market = db.query(Market).filter(Market.id == payload.market_id).first()
    if not crop or not market:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Crop or market not found.")

    ratio = round(payload.arrival_tonnes / max(payload.estimated_demand_tonnes, 1.0), 3)
    record = MarketArrival(**payload.model_dump(), supply_pressure_ratio=ratio)
    db.add(record)
    db.flush()
    log_action(db, "ADD_MARKET_ARRIVAL", "market_arrival", admin.id, str(record.id), f"{crop.name} @ {market.name}")
    db.commit()
    db.refresh(record)

    return MarketArrivalResponse(
        id=record.id,
        crop_id=record.crop_id,
        crop_name=crop.name,
        market_id=record.market_id,
        market_name=market.name,
        state=market.state,
        arrival_date=record.arrival_date,
        season=record.season,
        arrival_tonnes=record.arrival_tonnes,
        estimated_demand_tonnes=record.estimated_demand_tonnes,
        supply_pressure_ratio=record.supply_pressure_ratio,
        data_source=record.data_source,
        created_at=record.created_at,
    )

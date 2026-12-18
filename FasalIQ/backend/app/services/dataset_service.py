"""CSV dataset validation and ingestion service."""

import csv
from datetime import datetime
import io
from pathlib import Path
from typing import Dict, List, Tuple

from sqlalchemy.orm import Session

from app.models import Crop, Dataset, Market, MarketArrival, MarketPrice

REQUIRED_PRICE_COLUMNS = {
    "crop_name",
    "market_name",
    "state",
    "price_date",
    "season",
    "min_price_inr",
    "max_price_inr",
    "modal_price_inr",
}

REQUIRED_ARRIVAL_COLUMNS = {
    "crop_name",
    "market_name",
    "state",
    "arrival_date",
    "season",
    "arrival_tonnes",
    "estimated_demand_tonnes",
}


def sanitize_filename(filename: str) -> str:
    """Prevent path traversal and keep a safe basename."""
    return Path(filename or "upload.csv").name.replace(" ", "_")[:180]


def _get_or_create_market(db: Session, name: str, state: str, district: str = "") -> Market:
    market = (
        db.query(Market)
        .filter(Market.name.ilike(name.strip()), Market.state.ilike(state.strip()))
        .first()
    )
    if market:
        return market
    market = Market(
        name=name.strip(),
        state=state.strip(),
        district=(district or name).strip(),
        market_type="APMC Mandi",
        is_active=True,
    )
    db.add(market)
    db.flush()
    return market


def _parse_date(raw: str):
    text = (raw or "").strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Invalid date format: '{text}' (expected YYYY-MM-DD)")


def import_csv_dataset(
    db: Session,
    content_bytes: bytes,
    filename: str,
    dataset_type: str,
    source_label: str,
    uploaded_by: int,
) -> Tuple[Dataset, List[str]]:
    """Parse, validate, and import a CSV file of market prices or arrivals."""
    safe_name = sanitize_filename(filename)
    try:
        decoded = content_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("CSV file must be UTF-8 encoded.")

    reader = csv.DictReader(io.StringIO(decoded))
    if not reader.fieldnames:
        raise ValueError("CSV file appears empty or missing header row.")

    headers = {h.strip().lower() for h in reader.fieldnames if h}
    required = REQUIRED_PRICE_COLUMNS if dataset_type == "market_prices" else REQUIRED_ARRIVAL_COLUMNS
    missing = sorted(required - headers)
    if missing:
        raise ValueError(f"Missing required CSV columns: {', '.join(missing)}")

    # Build lookup map for fast matching
    crop_lookup: Dict[str, Crop] = {c.name.lower(): c for c in db.query(Crop).all()}

    row_count = 0
    imported = 0
    skipped = 0
    errors: List[str] = []

    for idx, raw_row in enumerate(reader, start=2):
        row = {k.strip().lower(): (v.strip() if isinstance(v, str) else "") for k, v in raw_row.items() if k}
        if not any(row.values()):
            continue
        row_count += 1

        try:
            crop_name = row.get("crop_name", "")
            crop = crop_lookup.get(crop_name.lower())
            if not crop:
                raise ValueError(f"Unknown crop '{crop_name}'. Add it in Crop Management first.")

            market = _get_or_create_market(
                db,
                row.get("market_name", ""),
                row.get("state", ""),
                row.get("district", ""),
            )
            season = row.get("season", "Kharif").title()

            if dataset_type == "market_prices":
                p_date = _parse_date(row.get("price_date", ""))
                min_p = float(row["min_price_inr"])
                max_p = float(row["max_price_inr"])
                modal_p = float(row["modal_price_inr"])
                demand_idx = float(row.get("demand_index") or 55.0)
                if min_p <= 0 or max_p <= 0 or modal_p <= 0:
                    raise ValueError("Prices must be greater than zero.")
                if max_p < min_p:
                    raise ValueError("max_price_inr cannot be less than min_price_inr.")

                db.add(
                    MarketPrice(
                        crop_id=crop.id,
                        market_id=market.id,
                        price_date=p_date,
                        season=season,
                        min_price_inr=min_p,
                        max_price_inr=max_p,
                        modal_price_inr=modal_p,
                        demand_index=max(0.0, min(100.0, demand_idx)),
                        data_source=source_label or "ADMIN_UPLOAD_CSV",
                    )
                )
            else:
                a_date = _parse_date(row.get("arrival_date", ""))
                arr_t = float(row["arrival_tonnes"])
                dem_t = float(row["estimated_demand_tonnes"])
                if arr_t < 0 or dem_t <= 0:
                    raise ValueError("arrival_tonnes must be >= 0 and estimated_demand_tonnes > 0.")

                db.add(
                    MarketArrival(
                        crop_id=crop.id,
                        market_id=market.id,
                        arrival_date=a_date,
                        season=season,
                        arrival_tonnes=arr_t,
                        estimated_demand_tonnes=dem_t,
                        supply_pressure_ratio=round(arr_t / max(dem_t, 1.0), 3),
                        data_source=source_label or "ADMIN_UPLOAD_CSV",
                    )
                )
            imported += 1
        except Exception as exc:
            skipped += 1
            if len(errors) < 15:
                errors.append(f"Row {idx}: {exc}")

    status = "completed" if skipped == 0 and imported > 0 else ("partial" if imported > 0 else "failed")
    dataset_record = Dataset(
        filename=safe_name,
        dataset_type=dataset_type,
        source_label=source_label or "ADMIN_UPLOAD_CSV",
        row_count=row_count,
        imported_count=imported,
        skipped_count=skipped,
        status=status,
        error_summary="; ".join(errors[:5]) if errors else None,
        uploaded_by=uploaded_by,
    )
    db.add(dataset_record)
    db.commit()
    db.refresh(dataset_record)
    return dataset_record, errors

"""Train FasalIQ's RandomForest crop suitability model on sample agronomic data.

Usage:
    python -m app.ml.train_model
"""

from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import random

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from app.core.config import settings
from app.database.seed import SAMPLE_CROPS
from app.ml.feature_utils import (
    FEATURE_COLUMNS,
    SEASONS,
    SOIL_TYPES,
    WATER_LEVELS,
    encode_season,
    encode_soil,
    encode_water,
    parse_csv_list,
    water_compatibility_score,
)

logger = logging.getLogger(__name__)


def generate_training_dataset(output_csv: Path, samples_per_crop: int = 120, seed: int = 42) -> pd.DataFrame:
    """Generate a deterministic, clearly-labeled sample training CSV from agronomic profiles."""
    rng = random.Random(seed)
    rows = []

    for crop in SAMPLE_CROPS:
        soils = parse_csv_list(crop["suitable_soils"])
        seasons = parse_csv_list(crop["seasons"])
        ph_min = crop["ideal_ph_min"]
        ph_max = crop["ideal_ph_max"]
        water_req = crop["water_requirement"]
        cost_acre = crop["avg_cost_per_acre_inr"]

        for _ in range(samples_per_crop):
            # 80% drawn from optimal profile, 20% slightly broadened for generalization
            if rng.random() < 0.8:
                soil = rng.choice(soils)
                season = rng.choice(seasons)
                water = water_req if rng.random() < 0.7 else rng.choice(
                    [w for w in WATER_LEVELS if water_compatibility_score(water_req, w) >= 0.9]
                )
                soil_ph = round(rng.uniform(ph_min, ph_max), 2)
                budget_acre = round(cost_acre * rng.uniform(1.0, 2.2), 0)
            else:
                soil = rng.choice(soils)
                season = rng.choice(seasons)
                water = rng.choice(WATER_LEVELS)
                soil_ph = round(rng.uniform(max(4.5, ph_min - 0.6), min(8.8, ph_max + 0.6)), 2)
                budget_acre = round(cost_acre * rng.uniform(0.85, 2.8), 0)

            land_acres = round(rng.uniform(1.0, 25.0), 1)
            rows.append(
                {
                    "crop_name": crop["name"],
                    "soil_type": soil,
                    "water_availability": water,
                    "season": season,
                    "soil_ph": soil_ph,
                    "budget_per_acre_inr": budget_acre,
                    "land_area_acres": land_acres,
                    "data_source": "SAMPLE_SYNTHETIC_AGRONOMIC_DATA",
                }
            )

    df = pd.DataFrame(rows)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_csv, index=False)
    logger.info("Saved %d synthetic agronomic training rows to %s", len(df), output_csv)
    return df


def train_and_save_model() -> dict:
    """Train RandomForestClassifier and persist model artifact + metadata."""
    training_csv = settings.DATASETS_DIR / "sample_crop_training_data.csv"
    df = generate_training_dataset(training_csv, samples_per_crop=140, seed=42)

    df["soil_idx"] = df["soil_type"].apply(encode_soil)
    df["water_idx"] = df["water_availability"].apply(encode_water)
    df["season_idx"] = df["season"].apply(encode_season)

    X = df[FEATURE_COLUMNS].values
    y = df["crop_name"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=180,
        max_depth=14,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)
    top1_acc = float(accuracy_score(y_test, preds))

    # Top-3 recall / hit-rate is particularly meaningful for ranked recommendations
    classes = list(model.classes_)
    top3_hits = 0
    for idx, true_label in enumerate(y_test):
        top3_indices = np.argsort(probs[idx])[-3:][::-1]
        top3_labels = [classes[i] for i in top3_indices]
        if true_label in top3_labels:
            top3_hits += 1
    top3_acc = top3_hits / max(len(y_test), 1)

    settings.MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model_path = settings.MODEL_DIR / "crop_suitability_model.joblib"
    metadata_path = settings.MODEL_DIR / "model_metadata.json"

    joblib.dump(model, model_path)

    metadata = {
        "model_version": "hybrid-rf-v1.0",
        "algorithm": "RandomForestClassifier",
        "n_estimators": 180,
        "features": FEATURE_COLUMNS,
        "classes": classes,
        "training_rows": int(len(df)),
        "top1_accuracy": round(top1_acc, 4),
        "top3_hit_rate": round(top3_acc, 4),
        "data_source": "SAMPLE_SYNTHETIC_AGRONOMIC_DATA",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "disclaimer": (
            "Model trained on clearly-labeled synthetic agronomic sample data for academic "
            "demonstration. Predictions are combined with domain rules and are estimates, "
            "not guaranteed future outcomes."
        ),
    }

    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    logger.info(
        "Model trained & saved to %s (top1=%.3f, top3=%.3f)",
        model_path,
        top1_acc,
        top3_acc,
    )
    return metadata


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    result = train_and_save_model()
    print(json.dumps(result, indent=2))

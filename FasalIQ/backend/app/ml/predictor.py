"""Runtime predictor loading persisted scikit-learn artifacts safely."""

import json
import logging
from typing import Dict, Optional, Tuple

from app.core.config import settings
from app.ml.feature_utils import encode_season, encode_soil, encode_water

logger = logging.getLogger(__name__)


class CropSuitabilityPredictor:
    """Lazy-loading wrapper around the trained RandomForest crop model."""

    def __init__(self) -> None:
        self._model = None
        self._metadata: Dict = {}
        self._load_attempted = False

    def _load(self) -> None:
        if self._load_attempted:
            return
        self._load_attempted = True

        model_path = settings.MODEL_DIR / "crop_suitability_model.joblib"
        metadata_path = settings.MODEL_DIR / "model_metadata.json"

        if metadata_path.exists():
            try:
                self._metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
            except Exception as exc:
                logger.warning("Could not read model metadata: %s", exc)

        if model_path.exists():
            try:
                import joblib
                self._model = joblib.load(model_path)
                logger.info("Loaded trained ML model from %s", model_path)
            except Exception as exc:
                logger.warning("Failed to load ML model artifact (%s); using rule-based scorer.", exc)
                self._model = None
        else:
            logger.info("No trained ML artifact found at %s; using hybrid rule-based scorer.", model_path)

    @property
    def model_version(self) -> str:
        self._load()
        if self._model is not None:
            return self._metadata.get("model_version", "hybrid-rf-v1.0")
        return "agronomic-rules-v1.0"

    @property
    def metadata(self) -> Dict:
        self._load()
        return self._metadata

    def predict_probabilities(
        self,
        soil_type: str,
        water_availability: str,
        season: str,
        soil_ph: Optional[float],
        budget_per_acre_inr: float,
        land_area_acres: float,
    ) -> Tuple[Dict[str, float], bool]:
        """Return (crop_name -> probability [0..1], used_ml_model)."""
        self._load()
        if self._model is None:
            return {}, False

        try:
            ph_val = float(soil_ph) if soil_ph is not None else 6.8
            features = [
                [
                    encode_soil(soil_type),
                    encode_water(water_availability),
                    encode_season(season),
                    ph_val,
                    float(budget_per_acre_inr),
                    float(land_area_acres),
                ]
            ]
            probs = self._model.predict_proba(features)[0]
            classes = self._model.classes_
            return {str(c): float(p) for c, p in zip(classes, probs)}, True
        except Exception as exc:
            logger.warning("ML inference error (%s); falling back to rule scores.", exc)
            return {}, False


predictor = CropSuitabilityPredictor()

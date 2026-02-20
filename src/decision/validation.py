from __future__ import annotations

from typing import Any, Dict, Tuple

from src.decision.schemas import LogisticsContext, ProductContext


CATEGORY_FRAGILITY_DEFAULTS = {
    "electronics": 80.0,
    "food": 40.0,
    "pharma": 85.0,
    "pharmaceuticals": 85.0,
    "cosmetics": 60.0,
    "beverages": 35.0,
    "general": 50.0,
}


class FeatureValidator:
    @staticmethod
    def _bounded(value: Any, low: float, high: float, default: float) -> float:
        try:
            parsed = float(value)
        except (TypeError, ValueError):
            return default
        return max(low, min(high, parsed))

    def validate_product(self, raw: Dict[str, Any]) -> Tuple[ProductContext, Dict[str, Any]]:
        errors = []
        product_id = str(raw.get("product_id", "")).strip()
        category = str(raw.get("category", "general")).strip().lower() or "general"

        weight = self._bounded(raw.get("weight"), 0.001, 1000.0, -1)
        if not product_id:
            errors.append("product_id is required")
        if weight <= 0:
            errors.append("weight must be greater than 0")

        fragility_default = CATEGORY_FRAGILITY_DEFAULTS.get(category, 50.0)
        product = ProductContext(
            product_id=product_id,
            category=category,
            weight=weight,
            strength=self._bounded(raw.get("strength"), 0, 100, 50.0),
            biodegradability=self._bounded(raw.get("biodegradability"), 0, 100, 50.0),
            recyclability=self._bounded(raw.get("recyclability"), 0, 100, 50.0),
            fragility_index=self._bounded(raw.get("fragility_index"), 0, 100, fragility_default),
            volume_cm3=self._bounded(raw.get("volume_cm3"), 0, 1e8, 0.0),
            temperature_sensitivity=self._bounded(raw.get("temperature_sensitivity"), 0, 100, 50.0),
            moisture_sensitivity=self._bounded(raw.get("moisture_sensitivity"), 0, 100, 50.0),
            required_protection_level=self._bounded(raw.get("required_protection_level"), 0, 100, 50.0),
        )
        return product, {"errors": errors}

    def validate_logistics(self, raw: Dict[str, Any] | None) -> LogisticsContext:
        raw = raw or {}
        mode = str(raw.get("transport_mode", "ground")).lower()
        if mode not in {"ground", "air", "sea"}:
            mode = "ground"

        return LogisticsContext(
            shipping_distance_km=self._bounded(raw.get("shipping_distance_km"), 0, 50000, 500.0),
            transport_mode=mode,
            handling_risk=self._bounded(raw.get("handling_risk"), 0, 100, 50.0),
            climate_exposure=self._bounded(raw.get("climate_exposure"), 0, 100, 50.0),
        )

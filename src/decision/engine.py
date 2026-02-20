from __future__ import annotations

from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor

from src.decision.constraints import ConstraintEngine
from src.decision.optimization import MultiObjectiveOptimizer
from src.decision.schemas import (
    BusinessConstraints,
    DecisionReport,
    MaterialEvaluation,
    MaterialRecord,
    ObjectiveWeights,
    ProductContext,
)
from src.decision.uncertainty import UncertaintyEstimator
from src.decision.validation import FeatureValidator


class DecisionIntelligenceEngine:
    def __init__(self, db_config: Dict[str, Any], base_dir: Path):
        self.db_config = db_config
        self.base_dir = base_dir
        self.validator = FeatureValidator()
        self.constraint_engine = ConstraintEngine()
        self.optimizer = MultiObjectiveOptimizer()
        self.uncertainty = UncertaintyEstimator(base_dir)

        self.rf_model = None
        self.xgb_model = None
        self.model_feature_names: List[str] = []
        self.material_types: List[str] = []
        self._load_models()

    def _load_models(self) -> None:
        rf_path = self.base_dir / "models" / "rf_cost_model.pkl"
        xgb_path = self.base_dir / "models" / "xgb_co2_model.pkl"

        if rf_path.exists():
            self.rf_model = joblib.load(rf_path)
        if xgb_path.exists():
            self.xgb_model = joblib.load(xgb_path)

        if self.rf_model is not None and hasattr(self.rf_model, "feature_names_in_"):
            self.model_feature_names = list(self.rf_model.feature_names_in_)
            self.material_types = [
                col.replace("material_type_", "")
                for col in self.model_feature_names
                if col.startswith("material_type_")
            ]

    def _get_db_connection(self):
        return psycopg2.connect(**self.db_config)

    def _parse_list_value(self, value: Any) -> Optional[List[str]]:
        if value is None:
            return None
        if isinstance(value, list):
            return [str(v).strip() for v in value if str(v).strip()]
        text = str(value).strip()
        if not text:
            return None
        if text.startswith("[") and text.endswith("]"):
            text = text[1:-1]
        return [part.strip() for part in text.split(",") if part.strip()]

    def _normalize_biodegradability(self, value: Any) -> float:
        numeric = float(value or 0.0)
        if numeric > 1.0:
            numeric = numeric / 100.0
        return max(0.0, min(1.0, numeric))

    def _materials_from_db(self) -> List[MaterialRecord]:
        conn = self._get_db_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("SELECT * FROM materials")
            rows = cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

        if not rows:
            return []

        frame = pd.DataFrame([dict(r) for r in rows])
        numeric_cols = [
            "strength",
            "weight_capacity",
            "cost_per_unit",
            "biodegradability_score",
            "recyclability_percentage",
            "density",
            "compression_strength",
            "moisture_resistance",
            "thermal_resistance",
            "carbon_footprint",
            "supplier_availability",
            "lead_time_days",
            "stock_units",
        ]
        medians: Dict[str, float] = {}
        for col in numeric_cols:
            if col in frame.columns:
                coerced = pd.to_numeric(frame[col], errors="coerce")
                medians[col] = float(coerced.median()) if coerced.notna().any() else 0.0
            else:
                medians[col] = 0.0

        materials: List[MaterialRecord] = []
        for raw in rows:
            data = dict(raw)
            material_type = str(data.get("material_type", data.get("material_name", "unknown"))).strip().lower()
            if not material_type:
                material_type = "unknown"

            materials.append(
                MaterialRecord(
                    material_id=str(data.get("material_id", material_type)),
                    material_type=material_type,
                    strength=float(data.get("strength") or medians["strength"]),
                    weight_capacity=float(data.get("weight_capacity") or medians["weight_capacity"]),
                    cost_per_unit=float(data.get("cost_per_unit") or medians["cost_per_unit"]),
                    biodegradability_score=self._normalize_biodegradability(
                        data.get("biodegradability_score") or medians["biodegradability_score"]
                    ),
                    recyclability_percentage=float(data.get("recyclability_percentage") or medians["recyclability_percentage"]),
                    density=float(data.get("density") or medians["density"]) if (data.get("density") is not None or medians["density"] > 0) else None,
                    compression_strength=float(data.get("compression_strength") or medians["compression_strength"]) if (data.get("compression_strength") is not None or medians["compression_strength"] > 0) else None,
                    moisture_resistance=float(data.get("moisture_resistance") or medians["moisture_resistance"]) if (data.get("moisture_resistance") is not None or medians["moisture_resistance"] > 0) else None,
                    thermal_resistance=float(data.get("thermal_resistance") or medians["thermal_resistance"]) if (data.get("thermal_resistance") is not None or medians["thermal_resistance"] > 0) else None,
                    carbon_footprint=float(data.get("carbon_footprint") or medians["carbon_footprint"]) if (data.get("carbon_footprint") is not None or medians["carbon_footprint"] > 0) else None,
                    supplier_availability=float(data.get("supplier_availability") or medians["supplier_availability"]) if (data.get("supplier_availability") is not None or medians["supplier_availability"] > 0) else None,
                    lead_time_days=int(data.get("lead_time_days") or medians["lead_time_days"]) if (data.get("lead_time_days") is not None or medians["lead_time_days"] > 0) else None,
                    region_availability=self._parse_list_value(data.get("region_availability")),
                    certifications=self._parse_list_value(data.get("certifications")),
                    stock_units=int(data.get("stock_units") or medians["stock_units"]) if (data.get("stock_units") is not None or medians["stock_units"] > 0) else None,
                )
            )
        return materials

    def _materials_from_dataset(self) -> List[MaterialRecord]:
        data_path = self.base_dir / "data" / "processed" / "ecopackai_feature_engineered.csv"
        if not data_path.exists():
            return []

        frame = pd.read_csv(data_path)
        required = {
            "material_type",
            "strength",
            "weight_capacity",
            "cost_per_unit",
            "biodegradability_score",
            "recyclability_percentage",
        }
        if not required.issubset(set(frame.columns)):
            return []

        grouped = (
            frame.groupby("material_type", dropna=True)
            .agg(
                strength=("strength", "median"),
                weight_capacity=("weight_capacity", "median"),
                cost_per_unit=("cost_per_unit", "median"),
                biodegradability_score=("biodegradability_score", "median"),
                recyclability_percentage=("recyclability_percentage", "median"),
                co2_emission_score=("co2_emission_score", "median") if "co2_emission_score" in frame.columns else ("strength", "median"),
            )
            .reset_index()
        )

        materials: List[MaterialRecord] = []
        for _, row in grouped.iterrows():
            materials.append(
                MaterialRecord(
                    material_id=str(row["material_type"]),
                    material_type=str(row["material_type"]),
                    strength=float(row["strength"]),
                    weight_capacity=float(row["weight_capacity"]),
                    cost_per_unit=float(row["cost_per_unit"]),
                    biodegradability_score=self._normalize_biodegradability(row["biodegradability_score"]),
                    recyclability_percentage=float(row["recyclability_percentage"]),
                    carbon_footprint=float(row["co2_emission_score"]) if "co2_emission_score" in row else None,
                    supplier_availability=75.0,
                    lead_time_days=7,
                    region_availability=["global"],
                    certifications=[],
                    stock_units=10000,
                )
            )
        return materials

    def load_materials(self) -> List[MaterialRecord]:
        try:
            from_db = self._materials_from_db()
            if from_db:
                return from_db
        except Exception:
            pass
        return self._materials_from_dataset()

    def _shipping_feature(self, mode: str) -> float:
        return 1.0 if mode == "ground" else 0.0

    def _material_one_hot(self, material_type: str) -> Dict[str, float]:
        values: Dict[str, float] = {}
        normalized = material_type.lower().strip()
        for mat in self.material_types:
            values[f"material_type_{mat}"] = 1.0 if mat == normalized else 0.0
        return values

    def _feature_vector(self, product: ProductContext, material: MaterialRecord, logistics_mode: str) -> Tuple[np.ndarray, Dict[str, float]]:
        biodegradability = material.biodegradability_score
        recyclability = material.recyclability_percentage
        fragility = float(product.fragility_index or 50.0)
        fragility_bucket = max(1.0, min(3.0, np.ceil(fragility / 33.33)))

        base = {
            "strength": float(material.strength),
            "weight_capacity": float(material.weight_capacity),
            "biodegradability_score": float(biodegradability),
            "recyclability_percentage": float(recyclability),
            "fragility_level": float(fragility_bucket),
            "shipping_type_ground": self._shipping_feature(logistics_mode),
        }
        base.update(self._material_one_hot(material.material_type))

        strength_weight_product = base["strength"] * base["weight_capacity"]
        strength_weight_normalized = base["strength"] / max(base["weight_capacity"], 1e-6)
        eco_quality_score = (base["biodegradability_score"] + (base["recyclability_percentage"] / 100.0)) / 2.0
        strength_ratio = base["strength"] / max(product.strength, 1e-6)
        weight_capacity_ratio = base["weight_capacity"] / max(product.weight, 1e-6)

        engineered = {
            "strength_weight_product": strength_weight_product,
            "strength_weight_normalized": strength_weight_normalized,
            "eco_quality_score": eco_quality_score,
            "strength_ratio": strength_ratio,
            "weight_capacity_ratio": weight_capacity_ratio,
            "biodegradability_squared": base["biodegradability_score"] ** 2,
            "biodegradability_cubed": base["biodegradability_score"] ** 3,
            "recyclability_squared": (base["recyclability_percentage"] / 100.0) ** 2,
            "material_diversity": float(max(len(self.material_types), 1)),
        }
        feature_map = {**base, **engineered}

        ordered_features = []
        for feature_name in self.model_feature_names:
            ordered_features.append(float(feature_map.get(feature_name, 0.0)))
        return np.asarray(ordered_features, dtype=float).reshape(1, -1), feature_map

    def _predict_metrics(self, feature_vector: np.ndarray, material: MaterialRecord) -> Tuple[float, float, Optional[np.ndarray]]:
        fallback_cost_efficiency = 1.0 / max(material.cost_per_unit, 1e-6)
        fallback_co2 = material.carbon_footprint if material.carbon_footprint is not None else 0.5

        rf_tree_preds = None
        if self.rf_model is not None and feature_vector.shape[1] == getattr(self.rf_model, "n_features_in_", feature_vector.shape[1]):
            cost_pred = float(self.rf_model.predict(feature_vector)[0])
            if hasattr(self.rf_model, "estimators_"):
                rf_tree_preds = np.asarray([tree.predict(feature_vector)[0] for tree in self.rf_model.estimators_], dtype=float)
        else:
            cost_pred = float(fallback_cost_efficiency)

        if self.xgb_model is not None and feature_vector.shape[1] == getattr(self.xgb_model, "n_features_in_", feature_vector.shape[1]):
            co2_pred = float(self.xgb_model.predict(feature_vector)[0])
        else:
            co2_pred = float(fallback_co2)

        return cost_pred, co2_pred, rf_tree_preds

    def _to_constraints(self, constraints: Optional[Dict[str, Any]]) -> BusinessConstraints:
        constraints = constraints or {}
        return BusinessConstraints(
            max_cost_per_unit=constraints.get("max_cost_per_unit"),
            min_recyclability_pct=constraints.get("min_recyclability_pct"),
            min_strength=constraints.get("min_strength"),
            max_material_density=constraints.get("max_material_density"),
            max_lead_time_days=constraints.get("max_lead_time_days"),
            min_supplier_availability=constraints.get("min_supplier_availability"),
            max_co2_impact=constraints.get("max_co2_impact"),
            required_region=constraints.get("required_region"),
            required_certifications=constraints.get("required_certifications", []),
            max_package_weight=constraints.get("max_package_weight"),
            required_stock_units=constraints.get("required_stock_units"),
            regulatory_excluded_materials=constraints.get("regulatory_excluded_materials", []),
        )

    def _to_objectives(self, objectives: Optional[Dict[str, Any]]) -> Optional[ObjectiveWeights]:
        if not objectives:
            return None
        return ObjectiveWeights(
            cost_efficiency=float(objectives.get("cost_efficiency", 0.0)),
            co2_impact=float(objectives.get("co2_impact", 0.0)),
            durability=float(objectives.get("durability", 0.0)),
            recyclability=float(objectives.get("recyclability", 0.0)),
            supplier_reliability=float(objectives.get("supplier_reliability", 0.0)),
            logistics_efficiency=float(objectives.get("logistics_efficiency", 0.0)),
            regulatory_compliance=float(objectives.get("regulatory_compliance", 0.0)),
        )

    def recommend(
        self,
        product_payload: Dict[str, Any],
        constraints_payload: Optional[Dict[str, Any]] = None,
        objectives_payload: Optional[Dict[str, Any]] = None,
        logistics_payload: Optional[Dict[str, Any]] = None,
        top_n: int = 6,
    ) -> DecisionReport:
        product, validation_report = self.validator.validate_product(product_payload)
        if validation_report["errors"]:
            raise ValueError("; ".join(validation_report["errors"]))

        logistics = self.validator.validate_logistics(logistics_payload)
        constraints = self._to_constraints(constraints_payload)
        objective_request = self._to_objectives(objectives_payload)

        materials = self.load_materials()
        feasible, rejected, constraint_summary = self.constraint_engine.evaluate(materials, product, constraints)
        if not feasible:
            raise ValueError("No feasible materials after applying constraints")

        criteria_rows: List[Dict[str, float]] = []
        feature_vectors: List[np.ndarray] = []
        rf_uncertainties: List[Optional[np.ndarray]] = []
        predicted_pairs: List[Tuple[float, float]] = []

        for material in feasible:
            fv, _ = self._feature_vector(product, material, logistics.transport_mode)
            feature_vectors.append(fv)
            predicted_cost_efficiency, predicted_co2_impact, rf_tree_preds = self._predict_metrics(fv, material)
            predicted_pairs.append((predicted_cost_efficiency, predicted_co2_impact))
            rf_uncertainties.append(rf_tree_preds)

            compliance_score = 100.0
            if constraints.required_region and material.region_availability:
                compliance_score = 100.0 if constraints.required_region in material.region_availability else 0.0

            row = self.optimizer.build_criteria_row(
                material=material,
                logistics=logistics,
                predicted_cost_efficiency=predicted_cost_efficiency,
                predicted_co2_impact=predicted_co2_impact,
                compliance_score=compliance_score,
            )
            criteria_rows.append(row)

        criteria_matrix = np.array(
            [[row[c] for c in self.optimizer.CRITERIA_ORDER] for row in criteria_rows],
            dtype=float,
        )
        weights = self.optimizer.resolve_weights(criteria_matrix, objective_request)
        closeness, normalized = self.optimizer.topsis_rank(criteria_rows, weights)

        order = np.argsort(closeness)[::-1]
        evaluations: List[MaterialEvaluation] = []

        for rank_idx, idx in enumerate(order[:top_n], start=1):
            material = feasible[idx]
            row = criteria_rows[idx]
            predicted_cost_efficiency, predicted_co2_impact = predicted_pairs[idx]

            ood = self.uncertainty.ood_score(feature_vectors[idx])
            margin = 1.0 if not rejected.get(material.material_id) else 0.0
            uncertainty_info = self.uncertainty.confidence_from_uncertainty(
                rf_tree_preds=rf_uncertainties[idx],
                ood_score=ood,
                constraint_margin=margin,
            )

            factor_list = self.optimizer.key_factor_attribution(row, normalized[idx], weights)
            tradeoff = (
                f"Top trade-off: higher durability and recyclability versus cost/co2 profile "
                f"for {material.material_type}."
            )

            evaluations.append(
                MaterialEvaluation(
                    material_id=material.material_id,
                    material=material.material_type,
                    rank=rank_idx,
                    decision_score=float(closeness[idx] * 100.0),
                    confidence_score=float(uncertainty_info["confidence"]),
                    objective_breakdown={k: float(row[k]) for k in self.optimizer.CRITERIA_ORDER},
                    normalized_criteria={k: float(normalized[idx, i]) for i, k in enumerate(self.optimizer.CRITERIA_ORDER)},
                    predicted_metrics={
                        "cost_efficiency": float(predicted_cost_efficiency),
                        "co2_impact": float(predicted_co2_impact),
                        "cost_per_unit": float(material.cost_per_unit),
                        "strength": float(material.strength),
                        "recyclability": float(material.recyclability_percentage),
                        "biodegradability": float(material.biodegradability_score),
                    },
                    constraints_satisfied=True,
                    rejection_reasons=[],
                    key_factors=factor_list,
                    tradeoff_summary=tradeoff,
                    uncertainty=uncertainty_info,
                )
            )

        alternatives = []
        for idx in order[top_n:]:
            alternatives.append(
                {
                    "material": feasible[idx].material_type,
                    "decision_score": float(closeness[idx] * 100.0),
                }
            )

        ood_flags = [ev.uncertainty["ood_uncertainty"] for ev in evaluations]
        warning = None
        if ood_flags and max(ood_flags) > 0.7:
            warning = "Input characteristics are outside historical training distribution; review recommendation confidence."

        return DecisionReport(
            product_id=product.product_id,
            generated_at=datetime.utcnow().isoformat(),
            feasible_count=len(feasible),
            filtered_out_count=constraint_summary["filtered_out"],
            ranked_recommendations=evaluations,
            alternatives=alternatives,
            constraint_summary=constraint_summary,
            objective_weights=weights,
            ood_warning=warning,
        )

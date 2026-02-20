from __future__ import annotations

from dataclasses import asdict
from typing import Dict, List, Tuple

import numpy as np

from src.decision.schemas import LogisticsContext, MaterialRecord, ObjectiveWeights, ProductContext


class MultiObjectiveOptimizer:
    CRITERIA_ORDER = [
        "cost_efficiency",
        "co2_impact",
        "durability",
        "recyclability",
        "supplier_reliability",
        "logistics_efficiency",
        "regulatory_compliance",
    ]

    BENEFIT_FLAGS = {
        "cost_efficiency": True,
        "co2_impact": False,
        "durability": True,
        "recyclability": True,
        "supplier_reliability": True,
        "logistics_efficiency": True,
        "regulatory_compliance": True,
    }

    def _entropy_weights(self, matrix: np.ndarray) -> Dict[str, float]:
        adjusted = np.clip(matrix.astype(float), 1e-9, None)
        col_sum = adjusted.sum(axis=0, keepdims=True)
        probability = adjusted / np.clip(col_sum, 1e-9, None)
        n = probability.shape[0]
        entropy = -np.sum(probability * np.log(probability), axis=0) / np.log(max(n, 2))
        diversification = 1 - entropy
        if diversification.sum() <= 1e-9:
            diversification = np.ones_like(diversification)
        weights = diversification / diversification.sum()
        return {k: float(v) for k, v in zip(self.CRITERIA_ORDER, weights)}

    def resolve_weights(self, matrix: np.ndarray, requested: ObjectiveWeights | None) -> Dict[str, float]:
        learned = self._entropy_weights(matrix)
        if requested is None:
            return learned

        req_dict = requested.as_dict()
        req_sum = sum(max(0.0, float(v)) for v in req_dict.values())
        if req_sum <= 1e-12:
            return learned

        req_norm = {k: max(0.0, float(v)) / req_sum for k, v in req_dict.items()}
        merged = {k: (0.6 * learned[k]) + (0.4 * req_norm.get(k, 0.0)) for k in self.CRITERIA_ORDER}
        merged_sum = sum(merged.values())
        return {k: v / merged_sum for k, v in merged.items()}

    def build_criteria_row(
        self,
        material: MaterialRecord,
        logistics: LogisticsContext,
        predicted_cost_efficiency: float,
        predicted_co2_impact: float,
        compliance_score: float,
    ) -> Dict[str, float]:
        supplier = material.supplier_availability if material.supplier_availability is not None else 75.0
        lead_time = float(material.lead_time_days if material.lead_time_days is not None else 7)

        mode_multiplier = {"ground": 1.0, "sea": 0.85, "air": 0.65}.get(logistics.transport_mode, 1.0)
        distance_penalty = min(logistics.shipping_distance_km / 3000.0, 1.0)
        risk_penalty = logistics.handling_risk / 100.0
        logistics_efficiency = max(0.0, 100.0 * mode_multiplier * (1 - 0.5 * distance_penalty) * (1 - 0.35 * risk_penalty))

        return {
            "cost_efficiency": float(predicted_cost_efficiency),
            "co2_impact": float(predicted_co2_impact),
            "durability": float(material.strength),
            "recyclability": float(material.recyclability_percentage),
            "supplier_reliability": float(supplier),
            "logistics_efficiency": float(logistics_efficiency),
            "regulatory_compliance": float(compliance_score),
            "_lead_time_days": lead_time,
        }

    def topsis_rank(self, criteria_rows: List[Dict[str, float]], weights: Dict[str, float]) -> Tuple[np.ndarray, np.ndarray]:
        matrix = np.array([[row[c] for c in self.CRITERIA_ORDER] for row in criteria_rows], dtype=float)
        norm = np.linalg.norm(matrix, axis=0)
        norm[norm == 0] = 1.0
        normalized = matrix / norm

        w = np.array([weights[c] for c in self.CRITERIA_ORDER], dtype=float)
        weighted = normalized * w

        ideal_best = np.zeros(weighted.shape[1])
        ideal_worst = np.zeros(weighted.shape[1])
        for i, c in enumerate(self.CRITERIA_ORDER):
            if self.BENEFIT_FLAGS[c]:
                ideal_best[i] = weighted[:, i].max()
                ideal_worst[i] = weighted[:, i].min()
            else:
                ideal_best[i] = weighted[:, i].min()
                ideal_worst[i] = weighted[:, i].max()

        dist_best = np.linalg.norm(weighted - ideal_best, axis=1)
        dist_worst = np.linalg.norm(weighted - ideal_worst, axis=1)
        closeness = dist_worst / np.clip(dist_best + dist_worst, 1e-9, None)
        return closeness, normalized

    def key_factor_attribution(self, row: Dict[str, float], normalized_row: np.ndarray, weights: Dict[str, float]) -> List[Dict[str, float]]:
        contributions = []
        for idx, c in enumerate(self.CRITERIA_ORDER):
            signed = normalized_row[idx] if self.BENEFIT_FLAGS[c] else (1 - normalized_row[idx])
            contributions.append({"factor": c, "contribution": float(weights[c] * signed)})

        contributions.sort(key=lambda x: x["contribution"], reverse=True)
        return contributions[:4]

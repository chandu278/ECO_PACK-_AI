"""
Production Recommendation Engine facade.

This module preserves the existing API contract used by src/api.py while routing
all decisioning through the modular enterprise decision intelligence stack.
"""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.decision.engine import DecisionIntelligenceEngine

BASE_DIR = Path(__file__).resolve().parent.parent


class RecommendationEngine:
    """Compatibility facade around enterprise decision intelligence engine."""

    def __init__(self, db_config: Dict[str, Any]):
        self.db_config = db_config
        self.engine = DecisionIntelligenceEngine(db_config=db_config, base_dir=BASE_DIR)
        self.last_report = None
        print("✓ Decision Intelligence Engine initialized")

    def get_recommendations(
        self,
        product_data: Dict[str, Any],
        top_n: int = 6,
        constraints: Optional[Dict[str, Any]] = None,
        objectives: Optional[Dict[str, Any]] = None,
        logistics_context: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        report = self.engine.recommend(
            product_payload=product_data,
            constraints_payload=constraints,
            objectives_payload=objectives,
            logistics_payload=logistics_context,
            top_n=top_n,
        )
        self.last_report = report

        response: List[Dict[str, Any]] = []
        for rec in report.ranked_recommendations:
            explanation = {
                "key_factors": rec.key_factors,
                "tradeoff_summary": rec.tradeoff_summary,
                "objective_breakdown": rec.objective_breakdown,
                "weights": report.objective_weights,
                "ood_warning": report.ood_warning,
            }

            response.append(
                {
                    "material": rec.material,
                    "material_id": rec.material_id,
                    "rank": rec.rank,
                    "eco_score": round(rec.decision_score, 2),
                    "co2_impact": round(rec.predicted_metrics.get("co2_impact", 0.0), 4),
                    "cost_efficiency": round(rec.predicted_metrics.get("cost_efficiency", 0.0), 4),
                    "recyclability": round(rec.predicted_metrics.get("recyclability", 0.0), 2),
                    "biodegradability": round(rec.predicted_metrics.get("biodegradability", 0.0), 3),
                    "cost_per_unit": round(rec.predicted_metrics.get("cost_per_unit", 0.0), 4),
                    "strength": round(rec.predicted_metrics.get("strength", 0.0), 2),
                    "suitability": round(rec.normalized_criteria.get("durability", 0.0), 4),
                    "confidence": round(rec.confidence_score, 4),
                    "explanation": explanation,
                    "uncertainty": rec.uncertainty,
                }
            )

        return response

    def get_detailed_analysis(self, product_data: Dict[str, Any], material_name: str) -> Optional[Dict[str, Any]]:
        if self.last_report is None or self.last_report.product_id != str(product_data.get("product_id", "")):
            self.get_recommendations(product_data=product_data, top_n=10)

        if self.last_report is None:
            return None

        target = material_name.lower().strip()
        match = next(
            (r for r in self.last_report.ranked_recommendations if r.material.lower() == target),
            None,
        )
        if match is None:
            return None

        overall = round(match.decision_score, 2)
        if overall >= 80:
            rating = "Excellent ✓"
        elif overall >= 65:
            rating = "Good ✓"
        elif overall >= 50:
            rating = "Fair ⚠"
        else:
            rating = "Poor ✗"

        pros = [f"Strong on {entry['factor']}" for entry in match.key_factors[:2]]
        cons = []
        if match.predicted_metrics.get("co2_impact", 0.0) > 0.6:
            cons.append("Higher carbon intensity relative to alternatives")
        if match.predicted_metrics.get("cost_per_unit", 0.0) > 1.0:
            cons.append("Cost per unit is above low-cost band")
        if not cons:
            cons.append("Trade-off required against top-ranked option in at least one objective")

        return {
            "material": match.material,
            "eco_score": overall,
            "rating": rating,
            "co2_impact": round(match.predicted_metrics.get("co2_impact", 0.0), 4),
            "cost_efficiency": round(match.predicted_metrics.get("cost_efficiency", 0.0), 4),
            "biodegradability": round(match.predicted_metrics.get("biodegradability", 0.0), 3),
            "recyclability": round(match.predicted_metrics.get("recyclability", 0.0), 2),
            "suitability": round(match.normalized_criteria.get("durability", 0.0), 4),
            "cost_per_unit": round(match.predicted_metrics.get("cost_per_unit", 0.0), 4),
            "strength": round(match.predicted_metrics.get("strength", 0.0), 2),
            "confidence": round(match.confidence_score, 4),
            "pros": pros,
            "cons": cons,
            "decision_explanation": {
                "key_factors": match.key_factors,
                "tradeoff_summary": match.tradeoff_summary,
                "uncertainty": match.uncertainty,
                "weights": self.last_report.objective_weights,
            },
        }

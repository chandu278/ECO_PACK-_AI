from __future__ import annotations

from dataclasses import asdict
from typing import Dict, List, Tuple

from src.decision.schemas import BusinessConstraints, MaterialRecord, ProductContext


class ConstraintEngine:
    def evaluate(
        self,
        materials: List[MaterialRecord],
        product: ProductContext,
        constraints: BusinessConstraints,
    ) -> Tuple[List[MaterialRecord], Dict[str, List[str]], Dict[str, int]]:
        feasible: List[MaterialRecord] = []
        rejected: Dict[str, List[str]] = {}

        for material in materials:
            reasons: List[str] = []

            if constraints.max_cost_per_unit is not None and material.cost_per_unit > constraints.max_cost_per_unit:
                reasons.append("cost above max_cost_per_unit")

            required_strength = constraints.min_strength if constraints.min_strength is not None else product.strength
            if material.strength < required_strength:
                reasons.append("strength below required threshold")

            if (
                constraints.min_recyclability_pct is not None
                and material.recyclability_percentage < constraints.min_recyclability_pct
            ):
                reasons.append("recyclability below policy target")

            if constraints.max_material_density is not None and material.density is not None:
                if material.density > constraints.max_material_density:
                    reasons.append("density exceeds logistics limit")

            if constraints.max_lead_time_days is not None and material.lead_time_days is not None:
                if material.lead_time_days > constraints.max_lead_time_days:
                    reasons.append("lead time exceeds SLA")

            if (
                constraints.min_supplier_availability is not None
                and material.supplier_availability is not None
                and material.supplier_availability < constraints.min_supplier_availability
            ):
                reasons.append("supplier availability below threshold")

            if constraints.max_co2_impact is not None and material.carbon_footprint is not None:
                if material.carbon_footprint > constraints.max_co2_impact:
                    reasons.append("carbon footprint above cap")

            if constraints.required_region and material.region_availability:
                if constraints.required_region not in material.region_availability:
                    reasons.append("material not available in required region")

            if constraints.required_certifications:
                certs = set((material.certifications or []))
                missing = [c for c in constraints.required_certifications if c not in certs]
                if missing:
                    reasons.append(f"missing certifications: {', '.join(missing)}")

            if constraints.required_stock_units is not None and material.stock_units is not None:
                if material.stock_units < constraints.required_stock_units:
                    reasons.append("supplier stock below required quantity")

            if material.material_type.lower() in {m.lower() for m in constraints.regulatory_excluded_materials}:
                reasons.append("excluded by regulatory policy")

            if reasons:
                rejected[material.material_id] = reasons
            else:
                feasible.append(material)

        summary = {
            "total_candidates": len(materials),
            "feasible_candidates": len(feasible),
            "filtered_out": len(materials) - len(feasible),
            "active_constraints": len([v for v in asdict(constraints).values() if v not in (None, [], False)]),
        }
        return feasible, rejected, summary

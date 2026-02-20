from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ProductContext:
    product_id: str
    category: str
    weight: float
    strength: float = 50.0
    biodegradability: float = 50.0
    recyclability: float = 50.0
    fragility_index: Optional[float] = None
    volume_cm3: Optional[float] = None
    temperature_sensitivity: Optional[float] = None
    moisture_sensitivity: Optional[float] = None
    required_protection_level: Optional[float] = None


@dataclass
class LogisticsContext:
    shipping_distance_km: float = 500.0
    transport_mode: str = "ground"
    handling_risk: float = 50.0
    climate_exposure: float = 50.0


@dataclass
class BusinessConstraints:
    max_cost_per_unit: Optional[float] = None
    min_recyclability_pct: Optional[float] = None
    min_strength: Optional[float] = None
    max_material_density: Optional[float] = None
    max_lead_time_days: Optional[int] = None
    min_supplier_availability: Optional[float] = None
    max_co2_impact: Optional[float] = None
    required_region: Optional[str] = None
    required_certifications: List[str] = field(default_factory=list)
    max_package_weight: Optional[float] = None
    required_stock_units: Optional[int] = None
    regulatory_excluded_materials: List[str] = field(default_factory=list)


@dataclass
class ObjectiveWeights:
    cost_efficiency: float = 0.0
    co2_impact: float = 0.0
    durability: float = 0.0
    recyclability: float = 0.0
    supplier_reliability: float = 0.0
    logistics_efficiency: float = 0.0
    regulatory_compliance: float = 0.0

    def as_dict(self) -> Dict[str, float]:
        return {
            "cost_efficiency": float(self.cost_efficiency),
            "co2_impact": float(self.co2_impact),
            "durability": float(self.durability),
            "recyclability": float(self.recyclability),
            "supplier_reliability": float(self.supplier_reliability),
            "logistics_efficiency": float(self.logistics_efficiency),
            "regulatory_compliance": float(self.regulatory_compliance),
        }


@dataclass
class MaterialRecord:
    material_id: str
    material_type: str
    strength: float
    weight_capacity: float
    cost_per_unit: float
    biodegradability_score: float
    recyclability_percentage: float
    density: Optional[float] = None
    compression_strength: Optional[float] = None
    moisture_resistance: Optional[float] = None
    thermal_resistance: Optional[float] = None
    carbon_footprint: Optional[float] = None
    supplier_availability: Optional[float] = None
    lead_time_days: Optional[int] = None
    region_availability: Optional[List[str]] = None
    certifications: Optional[List[str]] = None
    stock_units: Optional[int] = None


@dataclass
class MaterialEvaluation:
    material_id: str
    material: str
    rank: int
    decision_score: float
    confidence_score: float
    objective_breakdown: Dict[str, float]
    normalized_criteria: Dict[str, float]
    predicted_metrics: Dict[str, float]
    constraints_satisfied: bool
    rejection_reasons: List[str]
    key_factors: List[Dict[str, Any]]
    tradeoff_summary: str
    uncertainty: Dict[str, Any]


@dataclass
class DecisionReport:
    product_id: str
    generated_at: str
    feasible_count: int
    filtered_out_count: int
    ranked_recommendations: List[MaterialEvaluation]
    alternatives: List[Dict[str, Any]]
    constraint_summary: Dict[str, Any]
    objective_weights: Dict[str, float]
    ood_warning: Optional[str] = None

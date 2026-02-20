"""
D
import json
from datetime import datetime
ecision Intelligence Engine for EcoPackAI
Multi-objective optimization framework for sustainable packaging recommendations
Supports weighted scoring, constraint-based optimization, and trade-off analysis
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Tuple, Optional, Any
import numpy as np
import pandas as pd
from enum import Enum

class ObjectiveType(str, Enum):
    """Multi-objective optimization types"""
    COST_EFFICIENCY = "cost_efficiency"
    CARBON_FOOTPRINT = "carbon_footprint"
    DURABILITY = "durability"
    RECYCLABILITY = "recyclability"
    SUPPLIER_AVAILABILITY = "supplier_availability"
    REGULATORY_COMPLIANCE = "regulatory_compliance"
    LOGISTICS_EFFICIENCY = "logistics_efficiency"


class ConstraintType(str, Enum):
    """Business constraint types"""
    MAX_COST = "max_cost"
    MIN_SUSTAINABILITY = "min_sustainability"
    MAX_WEIGHT = "max_weight"
    MIN_STRENGTH = "min_strength"
    SHIPPING_DISTANCE = "shipping_distance"
    TEMPERATURE_RANGE = "temperature_range"
    HUMIDITY_RANGE = "humidity_range"
    SUPPLIER_REGION = "supplier_region"
    REGULATORY_REGION = "regulatory_region"


@dataclass
class PackagingMaterial:
    """Enterprise packaging material definition"""
    material_id: str
    material_name: str
    material_type: str  # cardboard, plastic, foam, paper, etc.
    
    # Physical Properties
    unit_cost: float  # USD per unit
    weight_per_unit: float  # kg
    strength_rating: float  # 0-100 scale
    
    # Environmental Properties
    carbon_footprint: float  # kg CO2 per unit
    recyclability_percentage: float  # 0-100
    biodegradability_score: float  # 0-100
    recycled_content_percentage: float  # 0-100
    
    # Logistical Properties
    moisture_resistance: float  # 0-100
    thermal_resistance: float  # -30 to +60 Celsius range capability
    compression_strength: float  # PSI rating
    
    # Supply Chain
    supplier_id: str
    supplier_region: str  # US, EU, CHINA, etc.
    supplier_availability: float  # 0-100 (% stock availability)
    lead_time_days: int
    min_order_quantity: int
    
    # Regulatory
    region_supported: List[str]  # ["US", "EU", "CHINA"]
    certifications: List[str]  # ["FSC", "PEFC", "ISO9001"]
    banned_regions: List[str] = field(default_factory=list)
    
    data_quality_score: float = 1.0  # confidence in data


@dataclass
class BusinessConstraints:
    """Organization-specific business constraints"""
    
    # Cost Constraints
    max_cost_per_unit: Optional[float] = None
    budget_limit_monthly: Optional[float] = None
    
    # Sustainability Targets
    min_recyclability_percentage: Optional[float] = None
    min_carbon_reduction_target: Optional[float] = None
    prefer_recycled_content: bool = False
    
    # Product Requirements
    min_strength_required: Optional[float] = None
    max_weight_allowed: Optional[float] = None
    product_fragility_level: str = "medium"  # low, medium, high
    
    # Logistical Constraints
    max_shipping_distance_km: Optional[float] = None
    climate_sensitivity: str = "moderate"  # low, moderate, high
    temperature_range_min: float = -10
    temperature_range_max: float = 50
    humidity_range_min: float = 20
    humidity_range_max: float = 80
    
    # Geographic & Regulatory
    required_region: str = "US"
    required_certifications: List[str] = field(default_factory=list)
    avoid_suppliers: List[str] = field(default_factory=list)
    
    # Strategic Preferences
    sustainability_importance: float = 0.5  # 0-1, higher = more important
    cost_importance: float = 0.5  # 0-1
    supplier_priority: str = "domestic"  # domestic, regional, global


@dataclass
class OptimizationObjectives:
    """Weighted objectives for multi-objective optimization"""
    
    # Objective Weights (must sum to 1.0 or be normalized)
    cost_weight: float = 0.25
    carbon_weight: float = 0.25
    durability_weight: float = 0.20
    recyclability_weight: float = 0.20
    supplier_availability_weight: float = 0.05
    compliance_weight: float = 0.05


@dataclass
class MaterialScore:
    """Scored recommendation for a material"""
    material: PackagingMaterial
    
    # Objective Scores (0-100)
    cost_score: float
    carbon_score: float
    durability_score: float
    recyclability_score: float
    supplier_score: float
    compliance_score: float
    
    # Overall Score
    overall_score: float  # weighted average
    confidence_score: float  # 0-1 confidence in recommendation
    
    # Why this material
    decision_factors: Dict[str, Any]  # explanation
    trade_offs: Dict[str, Any]  # trade-off analysis
    
    # Ranking
    rank: int = 0
    vs_baseline_improvement_pct: float = 0.0


@dataclass
class DecisionExplanation:
    """Explainable decision rationale"""
    
    primary_reason: str
    key_factors: List[Dict[str, Any]]  # [{"factor": "cost", "contribution": 0.35}]
    constraints_satisfied: List[str]
    constraints_violated: List[str]
    trade_offs: Dict[str, str]  # {"cost": "20% higher", "durability": "30% better"}
    confidence_level: str  # low, medium, high
    confidence_score: float  # 0-1
    rankings: List[Tuple[int, str, float]]  # (rank, material_name, score)
    environmental_impact: Dict[str, float]  # CO2 saved, waste reduced, etc.
    cost_impact: Dict[str, float]  # total cost, cost per unit, etc.
    next_steps: List[str]


class DecisionIntelligenceEngine:
    """
    Production-grade decision intelligence engine
    Implements multi-objective optimization with explainability
    """
    
    def __init__(self):
        self.materials_db: List[PackagingMaterial] = []
        self.evaluation_history: List[Dict] = []
        
    def load_materials_database(self, materials: List[PackagingMaterial]):
        """Load or update materials database"""
        self.materials_db = materials
        
    def optimize(
        self,
        product_properties: Dict[str, Any],
        constraints: BusinessConstraints,
        objectives: OptimizationObjectives,
        num_recommendations: int = 5,
    ) -> Tuple[List[MaterialScore], DecisionExplanation]:
        """
        Multi-objective optimization with constraint satisfaction
        
        Args:
            product_properties: Input product specifications
            constraints: Business constraints and requirements
            objectives: Optimization objectives and weights
            num_recommendations: Number of top recommendations to return
            
        Returns:
            Tuple of (recommended materials, explanation)
        """
        
        # Step 1: Filter materials based on hard constraints
        feasible_materials = self._apply_hard_constraints(
            self.materials_db, product_properties, constraints
        )
        
        if not feasible_materials:
            raise ValueError(
                "No materials satisfy the specified constraints. "
                "Please relax constraints or modify requirements."
            )
        
        # Step 2: Score each material across objectives
        scored_materials = []
        for material in feasible_materials:
            score = self._calculate_material_score(
                material, product_properties, constraints, objectives
            )
            scored_materials.append(score)
        
        # Step 3: Rank by overall score
        scored_materials.sort(key=lambda x: x.overall_score, reverse=True)
        
        # Step 4: Assign ranks and calculate improvements
        baseline_score = scored_materials[-1].overall_score if scored_materials else 0
        for idx, score in enumerate(scored_materials):
            score.rank = idx + 1
            if baseline_score > 0:
                score.vs_baseline_improvement_pct = (
                    (score.overall_score - baseline_score) / baseline_score * 100
                )
        
        # Step 5: Generate explainable decision rationale
        top_recommendations = scored_materials[:num_recommendations]
        explanation = self._generate_explanation(
            top_recommendations, constraints, objectives, product_properties
        )
        
        # Log decision for audit trail
        self._log_decision(
            product_properties, constraints, objectives, top_recommendations
        )
        
        return top_recommendations, explanation
    
    def scenario_analysis(
        self,
        product_properties: Dict[str, Any],
        constraints: BusinessConstraints,
        scenarios: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """
        Analyze how recommendations change across different scenarios
        
        Scenarios could modify:
        - Cost targets
        - Sustainability weights
        - Supplier availability
        - Regulatory requirements
        """
        
        results = []
        
        for scenario in scenarios:
            modified_constraints = self._apply_scenario_to_constraints(
                constraints, scenario
            )
            modified_objectives = self._apply_scenario_to_objectives(
                OptimizationObjectives(), scenario
            )
            
            recommendations, explanation = self.optimize(
                product_properties,
                modified_constraints,
                modified_objectives,
                num_recommendations=3
            )
            
            results.append({
                "scenario_name": scenario.get("name", "Unnamed"),
                "scenario_params": scenario,
                "top_material": recommendations[0].material.material_name,
                "recommendations": recommendations,
                "explanation": explanation,
            })
        
        return results
    
    # Private helper methods
    
    def _apply_hard_constraints(
        self,
        materials: List[PackagingMaterial],
        product_properties: Dict,
        constraints: BusinessConstraints,
    ) -> List[PackagingMaterial]:
        """Filter materials that violate hard constraints"""
        
        feasible = []
        
        for material in materials:
            # Cost constraint
            if (
                constraints.max_cost_per_unit is not None
                and material.unit_cost > constraints.max_cost_per_unit
            ):
                continue
            
            # Weight constraint
            if (
                constraints.max_weight_allowed is not None
                and material.weight_per_unit > constraints.max_weight_allowed
            ):
                continue
            
            # Strength constraint
            if (
                constraints.min_strength_required is not None
                and material.strength_rating < constraints.min_strength_required
            ):
                continue
            
            # Sustainability constraint
            if (
                constraints.min_recyclability_percentage is not None
                and material.recyclability_percentage
                < constraints.min_recyclability_percentage
            ):
                continue
            
            # Regional constraint
            if constraints.required_region not in material.region_supported:
                continue
            
            # Supplier constraint
            if material.supplier_id in constraints.avoid_suppliers:
                continue
            
            # Certification constraint
            if constraints.required_certifications:
                if not all(
                    cert in material.certifications
                    for cert in constraints.required_certifications
                ):
                    continue
            
            feasible.append(material)
        
        return feasible
    
    def _calculate_material_score(
        self,
        material: PackagingMaterial,
        product_properties: Dict,
        constraints: BusinessConstraints,
        objectives: OptimizationObjectives,
    ) -> MaterialScore:
        """Calculate multi-objective score for a material"""
        
        # Normalize scores to 0-100 scale
        cost_score = self._score_cost(material, constraints, product_properties)
        carbon_score = self._score_carbon(material, constraints, product_properties)
        durability_score = self._score_durability(material, constraints.min_strength_required or 50)
        recyclability_score = material.recyclability_percentage
        supplier_score = self._score_supplier(material, constraints, product_properties)
        compliance_score = self._score_compliance(material, constraints)
        
        # Calculate weighted overall score
        overall_score = (
            cost_score * objectives.cost_weight
            + carbon_score * objectives.carbon_weight
            + durability_score * objectives.durability_weight
            + recyclability_score * objectives.recyclability_weight
            + supplier_score * objectives.supplier_availability_weight
            + compliance_score * objectives.compliance_weight
        )
        
        # Calculate confidence
        confidence = (material.data_quality_score * 0.7 +
                     (supplier_score / 100) * 0.3)
        
        # Prepare decision factors
        decision_factors = {
            "cost_score": cost_score,
            "carbon_score": carbon_score,
            "durability_score": durability_score,
            "recyclability_score": recyclability_score,
            "supplier_score": supplier_score,
            "compliance_score": compliance_score,
        }
        
        # Calculate trade-offs
        trade_offs = self._calculate_trade_offs(
            material, decision_factors, objectives
        )
        
        return MaterialScore(
            material=material,
            cost_score=cost_score,
            carbon_score=carbon_score,
            durability_score=durability_score,
            recyclability_score=recyclability_score,
            supplier_score=supplier_score,
            compliance_score=compliance_score,
            overall_score=overall_score,
            confidence_score=confidence,
            decision_factors=decision_factors,
            trade_offs=trade_offs,
        )
    
    def _score_cost(
        self, material: PackagingMaterial, constraints: BusinessConstraints, product_props
    ) -> float:
        """Score material on cost efficiency (0-100, higher is better/lower cost)"""
        
        if constraints.max_cost_per_unit is None:
            return max(0, 100 - (material.unit_cost / 10 * 100))  # Heuristic
        
        # Normalize to constraint
        if material.unit_cost <= constraints.max_cost_per_unit * 0.7:
            return 100
        elif material.unit_cost <= constraints.max_cost_per_unit:
            return 70 + (30 * (1 - (material.unit_cost - constraints.max_cost_per_unit * 0.7) /
                               (constraints.max_cost_per_unit * 0.3)))
        else:
            return 0
    
    def _score_carbon(
        self, material: PackagingMaterial, constraints: BusinessConstraints, product_props
    ) -> float:
        """Score material on carbon efficiency (0-100, higher is better/lower carbon)"""
        
        # Lower carbon is better
        # Normalize: assume 0 kg CO2 = 100 score, 10 kg CO2 = 0 score
        if material.carbon_footprint <= 0:
            return 100
        elif material.carbon_footprint >= 10:
            return 0
        else:
            return 100 * (1 - material.carbon_footprint / 10)
    
    def _score_durability(self, material: PackagingMaterial, min_strength: float) -> float:
        """Score material on durability (0-100)"""
        
        # If it meets minimum, scale from min to 100
        if material.strength_rating >= min_strength:
            return min(100, 100 * (material.strength_rating / 100))
        else:
            return 0
    
    def _score_supplier(
        self, material: PackagingMaterial, constraints: BusinessConstraints, product_props
    ) -> float:
        """Score supplier reliability (0-100)"""
        
        # Lead time penalty
        lead_time_score = max(0, 100 - material.lead_time_days * 2)
        
        # Availability score
        availability_score = material.supplier_availability
        
        # Regional preference
        regional_bonus = (
            10 if material.supplier_region == constraints.required_region else 0
        )
        
        return min(100, (lead_time_score + availability_score) / 2 + regional_bonus)
    
    def _score_compliance(
        self, material: PackagingMaterial, constraints: BusinessConstraints
    ) -> float:
        """Score regulatory compliance (0-100)"""
        
        score = 50  # base score
        
        # Certifications match
        if constraints.required_certifications:
            matching = sum(
                1 for cert in constraints.required_certifications
                if cert in material.certifications
            )
            cert_score = (matching / len(constraints.required_certifications)) * 50
            score += cert_score
        
        # Region supported
        if constraints.required_region in material.region_supported:
            score += 25
        
        return min(100, score)
    
    def _calculate_trade_offs(
        self,
        material: PackagingMaterial,
        scores: Dict[str, float],
        objectives: OptimizationObjectives,
    ) -> Dict[str, str]:
        """Identify key trade-offs for this material"""
        
        trade_offs = {}
        
        # Cost vs Sustainability
        if scores["cost_score"] > 75 and scores["carbon_score"] < 50:
            trade_offs["cost_sustainability"] = "Lower cost but higher carbon footprint"
        elif scores["carbon_score"] > 75 and scores["cost_score"] < 50:
            trade_offs["cost_sustainability"] = "Eco-friendly but at premium cost"
        
        # Durability vs Environmental
        if scores["durability_score"] > 80 and scores["carbon_score"] < 40:
            trade_offs["durability_environmental"] = "Highly durable but carbon-intensive"
        
        # Supplier availability
        if scores["supplier_score"] < 60:
            trade_offs["supply_chain"] = "Limited supplier availability or longer lead times"
        
        return trade_offs
    
    def _generate_explanation(
        self,
        recommendations: List[MaterialScore],
        constraints: BusinessConstraints,
        objectives: OptimizationObjectives,
        product_properties: Dict,
    ) -> DecisionExplanation:
        """Generate human-readable decision explanation"""
        
        if not recommendations:
            raise ValueError("No recommendations to explain")
        
        top_material = recommendations[0]
        
        # Primary reason
        primary_reason = (
            f"'{top_material.material.material_name}' provides the best balance "
            f"of cost ({top_material.cost_score:.0f}/100), sustainability "
            f"({top_material.carbon_score:.0f}/100), and durability "
            f"({top_material.durability_score:.0f}/100) for your requirements."
        )
        
        # Key factors (sorted by importance)
        key_factors = [
            {
                "factor": "Cost Efficiency",
                "score": top_material.cost_score,
                "weight": objectives.cost_weight,
                "contribution": top_material.cost_score * objectives.cost_weight / 100
            },
            {
                "factor": "Carbon Footprint",
                "score": top_material.carbon_score,
                "weight": objectives.carbon_weight,
                "contribution": top_material.carbon_score * objectives.carbon_weight / 100
            },
            {
                "factor": "Durability",
                "score": top_material.durability_score,
                "weight": objectives.durability_weight,
                "contribution": top_material.durability_score * objectives.durability_weight / 100
            },
            {
                "factor": "Recyclability",
                "score": top_material.recyclability_score,
                "weight": objectives.recyclability_weight,
                "contribution": top_material.recyclability_score * objectives.recyclability_weight / 100
            },
        ]
        
        key_factors.sort(key=lambda x: x["contribution"], reverse=True)
        
        # Constraints satisfied
        constraints_satisfied = []
        if top_material.material.unit_cost <= (constraints.max_cost_per_unit or float('inf')):
            constraints_satisfied.append(f"✓ Cost within budget (${top_material.material.unit_cost:.2f})")
        if top_material.material.strength_rating >= (constraints.min_strength_required or 0):
            constraints_satisfied.append(f"✓ Meets strength requirement ({top_material.material.strength_rating:.0f})")
        if top_material.material.recyclability_percentage >= (constraints.min_recyclability_percentage or 0):
            constraints_satisfied.append(f"✓ Recyclability exceeds target ({top_material.material.recyclability_percentage:.0f}%)")
        
        # Rankings
        rankings = [
            (score.rank, score.material.material_name, score.overall_score)
            for score in recommendations
        ]
        
        # Environmental impact
        environmental_impact = {
            "carbon_per_unit_kg": top_material.material.carbon_footprint,
            "recyclability_pct": top_material.material.recyclability_percentage,
            "recycled_content_pct": top_material.material.recycled_content_percentage,
        }
        
        # Cost impact
        cost_impact = {
            "cost_per_unit_usd": top_material.material.unit_cost,
            "supplier": top_material.material.supplier_id,
            "lead_time_days": top_material.material.lead_time_days,
        }
        
        # Next steps
        next_steps = [
            f"Request quote from {top_material.material.supplier_region} supplier",
            "Verify compliance with regional packaging regulations",
            "Test material with sample shipment",
            f"Plan inventory for {top_material.material.lead_time_days}-day lead time",
        ]
        
        return DecisionExplanation(
            primary_reason=primary_reason,
            key_factors=key_factors,
            constraints_satisfied=constraints_satisfied,
            constraints_violated=[],
            trade_offs=top_material.trade_offs,
            confidence_level="high" if top_material.confidence_score >= 0.7 else "medium",
            confidence_score=top_material.confidence_score,
            rankings=rankings,
            environmental_impact=environmental_impact,
            cost_impact=cost_impact,
            next_steps=next_steps,
        )
    
    def _apply_scenario_to_constraints(
        self, constraints: BusinessConstraints, scenario: Dict
    ) -> BusinessConstraints:
        """Modify constraints based on scenario"""
        
        # Create a copy and update with scenario parameters
        import copy
        modified = copy.deepcopy(constraints)
        
        if "cost_multiplier" in scenario:
            modified.max_cost_per_unit = (
                (modified.max_cost_per_unit or 10) * scenario["cost_multiplier"]
            )
        
        if "sustainability_multiplier" in scenario:
            modified.min_recyclability_percentage = (
                (modified.min_recyclability_percentage or 50)
                * scenario["sustainability_multiplier"]
            )
        
        return modified
    
    def _apply_scenario_to_objectives(
        self, objectives: OptimizationObjectives, scenario: Dict
    ) -> OptimizationObjectives:
        """Modify objectives based on scenario"""
        
        import copy
        modified = copy.deepcopy(objectives)
        
        if "cost_weight" in scenario:
            modified.cost_weight = scenario["cost_weight"]
        if "carbon_weight" in scenario:
            modified.carbon_weight = scenario["carbon_weight"]
        
        # Renormalize
        total = (
            modified.cost_weight
            + modified.carbon_weight
            + modified.durability_weight
            + modified.recyclability_weight
        )
        
        modified.cost_weight /= total
        modified.carbon_weight /= total
        modified.durability_weight /= total
        modified.recyclability_weight /= total
        
        return modified
    
    def _log_decision(
        self,
        product_properties: Dict,
        constraints: BusinessConstraints,
        objectives: OptimizationObjectives,
        recommendations: List[MaterialScore],
    ):
        """Log decision for audit trail and drift detection"""
        
        self.evaluation_history.append({
            "timestamp": datetime.now().isoformat(),
            "product_properties": product_properties,
            "constraints": asdict(constraints),
            "objectives": asdict(objectives),
            "top_recommendation": {
                "material_id": recommendations[0].material.material_id,
                "material_name": recommendations[0].material.material_name,
                "score": recommendations[0].overall_score,
            },
        })

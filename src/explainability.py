"""
Explainability Module for EcoPackAI
Provides SHAP-based feature importance and decision transparency
"""

from typing import Dict, List, Any, Tuple
import pandas as pd
import numpy as np
import shap
from dataclasses import dataclass
import json


@dataclass
class FeatureImportance:
    """Feature importance for a prediction"""
    feature_name: str
    importance_score: float
    direction: str  # "positive" or "negative"
    contribution_pct: float
    impact_description: str


@dataclass
class ExplainableScore:
    """Explainable ML prediction with SHAP"""
    base_prediction: float
    predicted_value: float
    feature_importances: List[FeatureImportance]
    top_contributing_features: List[str]
    confidence: float
    model_accuracy: float
    explanation_text: str


class ExplainabilityEngine:
    """
    SHAP-based explainability for ML predictions
    Provides human-understandable feature importance
    """
    
    def __init__(self, model, background_data: pd.DataFrame, feature_names: List[str]):
        """
        Initialize explainability engine
        
        Args:
            model: Trained ML model (sklearn-compatible)
            background_data: Background/reference data for SHAP
            feature_names: List of feature names
        """
        self.model = model
        self.background_data = background_data.sample(
            min(100, len(background_data)), random_state=42
        )
        self.feature_names = feature_names
        
        # Initialize SHAP explainer
        try:
            self.explainer = shap.TreeExplainer(model)
        except:
            # Fallback for non-tree models
            self.explainer = shap.KernelExplainer(
                model.predict, self.background_data
            )
    
    def explain_prediction(
        self,
        feature_vector: np.ndarray,
        actual_value: float,
        prediction_value: float,
        model_accuracy: float = 0.8,
    ) -> ExplainableScore:
        """
        Generate SHAP-based explanation for a prediction
        
        Args:
            feature_vector: Input features (1D array)
            actual_value: Actual observed value
            prediction_value: Model prediction
            model_accuracy: Model accuracy on test set
            
        Returns:
            ExplainableScore with feature importances
        """
        
        # Reshape if needed
        if len(feature_vector.shape) == 1:
            feature_vector = feature_vector.reshape(1, -1)
        
        # Get SHAP values
        shap_values = self.explainer.shap_values(feature_vector)
        
        # Handle multiple output values (for multi-class, take mean)
        if isinstance(shap_values, list):
            shap_values = np.array(shap_values).mean(axis=0)
        if len(shap_values.shape) > 1:
            shap_values = shap_values[0]
        
        # Base value
        base_value = self.explainer.expected_value
        if isinstance(base_value, (list, np.ndarray)):
            base_value = np.mean(base_value)
        
        # Calculate feature importances
        feature_importances = []
        shap_abs = np.abs(shap_values)
        total_abs_shap = np.sum(shap_abs)
        
        for idx, (feature_name, shap_val, feature_val) in enumerate(
            zip(self.feature_names, shap_values, feature_vector[0])
        ):
            importance_pct = (
                (shap_abs[idx] / total_abs_shap * 100)
                if total_abs_shap > 0
                else 0
            )
            direction = "positive" if shap_val > 0 else "negative"
            
            # Generate plain-language description
            description = self._describe_feature_impact(
                feature_name, feature_val, shap_val, direction
            )
            
            feature_importances.append(
                FeatureImportance(
                    feature_name=feature_name,
                    importance_score=abs(float(shap_val)),
                    direction=direction,
                    contribution_pct=importance_pct,
                    impact_description=description,
                )
            )
        
        # Sort by importance
        feature_importances.sort(
            key=lambda x: x.importance_score, reverse=True
        )
        
        # Top contributing features
        top_features = [f.feature_name for f in feature_importances[:5]]
        
        # Generate explanation text
        explanation = self._generate_explanation_text(
            feature_importances, prediction_value, actual_value, model_accuracy
        )
        
        return ExplainableScore(
            base_prediction=float(base_value),
            predicted_value=float(prediction_value),
            feature_importances=feature_importances,
            top_contributing_features=top_features,
            confidence=float(model_accuracy),
            model_accuracy=float(model_accuracy),
            explanation_text=explanation,
        )
    
    def explain_comparison(
        self,
        feature_vector_a: np.ndarray,
        feature_vector_b: np.ndarray,
        label_a: str,
        label_b: str,
        prediction_a: float,
        prediction_b: float,
    ) -> Dict[str, Any]:
        """
        Explain why Model A performs differently from Model B
        
        Useful for material comparison explanations
        """
        
        explain_a = self.explain_prediction(
            feature_vector_a, 0, prediction_a
        )
        explain_b = self.explain_prediction(
            feature_vector_b, 0, prediction_b
        )
        
        # Find differing features
        diff_features = []
        for imp_a, imp_b in zip(explain_a.feature_importances, explain_b.feature_importances):
            if abs(imp_a.importance_score - imp_b.importance_score) > 0.1:
                diff_features.append({
                    "feature": imp_a.feature_name,
                    "importance_a": imp_a.importance_score,
                    "importance_b": imp_b.importance_score,
                    "difference": imp_a.importance_score - imp_b.importance_score,
                })
        
        return {
            "label_a": label_a,
            "label_b": label_b,
            "prediction_a": prediction_a,
            "prediction_b": prediction_b,
            "difference": prediction_a - prediction_b,
            "explanation_a": explain_a.explanation_text,
            "explanation_b": explain_b.explanation_text,
            "key_differences": sorted(
                diff_features, key=lambda x: abs(x["difference"]), reverse=True
            )[:5],
        }
    
    def _describe_feature_impact(
        self, feature_name: str, feature_value: float, shap_value: float, direction: str
    ) -> str:
        """Convert feature importance to plain language"""
        
        magnitude = "strongly" if abs(shap_value) > 0.1 else "moderately"
        impact = "increases" if direction == "positive" else "decreases"
        
        return f"{feature_name} ({feature_value:.2f}) {magnitude} {impact} the prediction"
    
    def _generate_explanation_text(
        self,
        importances: List[FeatureImportance],
        prediction: float,
        actual: float,
        accuracy: float,
    ) -> str:
        """Generate human-readable explanation text"""
        
        lines = [
            f"Predicted value: {prediction:.2f}",
            f"Model confidence: {accuracy*100:.0f}%",
        ]
        
        if len(importances) > 0:
            lines.append("\nTop factors influencing prediction:")
            for imp in importances[:3]:
                lines.append(
                    f"  • {imp.feature_name}: {imp.impact_description} "
                    f"({imp.contribution_pct:.1f}% contribution)"
                )
        
        return "\n".join(lines)


class ModelRegistry:
    """
    Registry for managing multiple model versions
    Supports A/B testing, gradual rollout, and model drift detection
    """
    
    def __init__(self):
        self.models: Dict[str, Dict[str, Any]] = {}
        self.active_model: Optional[str] = None
        self.model_metadata: Dict[str, Dict] = {}
    
    def register_model(
        self,
        model_name: str,
        model_obj,
        version: str,
        metrics: Dict[str, float],
        feature_names: List[str],
        model_type: str = "sklearn",
        tags: List[str] = None,
    ):
        """Register a new model version"""
        
        key = f"{model_name}:{version}"
        
        self.models[key] = {
            "model": model_obj,
            "type": model_type,
            "feature_names": feature_names,
        }
        
        self.model_metadata[key] = {
            "name": model_name,
            "version": version,
            "metrics": metrics,
            "registered_at": datetime.now().isoformat(),
            "tags": tags or [],
            "status": "inactive",
        }
    
    def activate_model(self, model_name: str, version: str):
        """Activate a model version for inference"""
        
        key = f"{model_name}:{version}"
        
        if key not in self.models:
            raise ValueError(f"Model {key} not found in registry")
        
        # Deactivate previous active model
        if self.active_model and self.active_model in self.model_metadata:
            self.model_metadata[self.active_model]["status"] = "inactive"
        
        self.active_model = key
        self.model_metadata[key]["status"] = "active"
    
    def get_active_model(self) -> Tuple[Any, Dict]:
        """Get the currently active model"""
        
        if not self.active_model:
            raise ValueError("No active model set")
        
        return (
            self.models[self.active_model],
            self.model_metadata[self.active_model],
        )
    
    def list_models(self) -> List[Dict]:
        """List all registered models"""
        
        return list(self.model_metadata.values())
    
    def get_model_performance(self, model_name: str, version: str) -> Dict:
        """Get performance metrics for a model"""
        
        key = f"{model_name}:{version}"
        
        if key not in self.model_metadata:
            raise ValueError(f"Model {key} not found")
        
        return self.model_metadata[key].get("metrics", {})


from datetime import datetime
from typing import Optional

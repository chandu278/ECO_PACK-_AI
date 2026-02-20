from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional

import numpy as np
import pandas as pd


@dataclass
class DistributionProfile:
    mean: np.ndarray
    std: np.ndarray


class UncertaintyEstimator:
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.profile: Optional[DistributionProfile] = None
        self._load_profile()

    def _load_profile(self) -> None:
        try:
            raw_path = self.base_dir / "data" / "processed" / "ecopackai_final_base.csv"
            if not raw_path.exists():
                return
            data = pd.read_csv(raw_path)
            selected = [
                "strength",
                "weight_capacity",
                "biodegradability_score",
                "recyclability_percentage",
                "fragility_level",
            ]
            if not all(col in data.columns for col in selected):
                return
            numeric = data[selected].to_numpy(dtype=float)
            if numeric.size == 0:
                return
            std = numeric.std(axis=0)
            std[std == 0] = 1.0
            self.profile = DistributionProfile(mean=numeric.mean(axis=0), std=std)
        except Exception:
            self.profile = None

    def ood_score(self, feature_vector: np.ndarray) -> float:
        if self.profile is None:
            return 0.0

        fv = np.asarray(feature_vector, dtype=float).reshape(1, -1)
        cols = min(5, fv.shape[1], self.profile.mean.shape[0])
        z = (fv[:, :cols] - self.profile.mean[:cols]) / self.profile.std[:cols]
        distance = float(np.sqrt(np.mean(np.square(z))))
        return max(0.0, min(1.0, distance / 8.0))

    def confidence_from_uncertainty(
        self,
        rf_tree_preds: Optional[np.ndarray],
        ood_score: float,
        constraint_margin: float,
    ) -> Dict[str, float]:
        rf_uncertainty = 0.25
        if rf_tree_preds is not None and rf_tree_preds.size > 0:
            std = float(np.std(rf_tree_preds))
            scale = max(1e-6, abs(float(np.mean(rf_tree_preds))))
            rf_uncertainty = min(1.0, std / (scale + std + 1e-6))

        ood_uncertainty = float(max(0.0, min(1.0, ood_score)))
        constraint_uncertainty = float(max(0.0, min(1.0, 1.0 - constraint_margin)))

        combined_uncertainty = 1.0 - ((1 - rf_uncertainty) * (1 - ood_uncertainty) * (1 - constraint_uncertainty))
        confidence = max(0.0, min(1.0, 1.0 - combined_uncertainty))

        return {
            "confidence": confidence,
            "rf_model_uncertainty": rf_uncertainty,
            "ood_uncertainty": ood_uncertainty,
            "constraint_uncertainty": constraint_uncertainty,
        }

# ECO_PACK_AI Enterprise Decision Architecture

## Overview
The recommendation layer has been upgraded from single-score heuristics to a modular decision intelligence system designed for production business workflows.

## Implemented Components

### 1. Feature Validation Layer
- File: `src/decision/validation.py`
- Validates and standardizes product/logistics payloads.
- Handles missing values using bounded defaults and category-aware fragility priors.
- Rejects invalid inputs with deterministic error messages.

### 2. Constraint Evaluation Engine
- File: `src/decision/constraints.py`
- Applies hard filters before scoring.
- Supports cost, strength, recyclability, supplier, lead-time, region, stock, and regulatory exclusions.
- Returns reject reasons for auditability.

### 3. Multi-Objective Optimizer
- File: `src/decision/optimization.py`
- Uses TOPSIS ranking for objective trade-off resolution.
- Uses entropy-based data-driven default weighting (avoids arbitrary constants).
- Merges user objective preferences with learned weights.

### 4. Uncertainty & OOD Module
- File: `src/decision/uncertainty.py`
- Uses training feature distribution (`data/processed/X_train.csv`) for OOD scoring.
- Estimates model uncertainty from RandomForest tree variance.
- Combines uncertainty sources into confidence score.

### 5. Decision Orchestrator
- File: `src/decision/engine.py`
- Loads materials from PostgreSQL `materials` table; falls back to processed dataset aggregate if DB is empty.
- Builds model-compatible feature vectors for trained RF/XGBoost artifacts.
- Produces ranked recommendations, alternatives, objective breakdowns, and explanation signals.

### 6. API-Compatible Facade
- File: `src/recommendation.py`
- Preserves existing API method signatures used by `src/api.py`.
- Returns backward-compatible fields plus enterprise explanation/uncertainty blocks.

## API Behavior Changes

### `POST /api/recommend/material`
Now accepts optional payload sections:
- `constraints`
- `objectives`
- `logistics_context`

Response now includes:
- `recommendations` (ranked, explainable)
- `decision_context` containing:
  - feasible candidate count
  - filtered candidate count
  - objective weights
  - alternatives
  - constraint summary
  - OOD warning

### `POST /api/score/environmental`
- Uses enterprise decision outputs only.
- No heuristic fallback path.

## Production Notes
- Objective weighting defaults are data-driven (entropy), not fixed heuristic blends.
- Hard constraints are evaluated before optimization.
- Every recommendation includes confidence and trade-off explanation.
- Model outputs remain compatible with existing frontend integrations.

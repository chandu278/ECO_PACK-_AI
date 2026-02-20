-- ============================================================================
-- EcoPackAI Enterprise Database Schema
-- Production-grade sustainable packaging recommendation system
-- ============================================================================

-- Drop existing objects to start fresh
DROP SCHEMA IF EXISTS ecopack CASCADE;
CREATE SCHEMA ecopack;

-- ============================================================================
-- CORE ENTITIES
-- ============================================================================

-- Organizations (SaaS multi-tenancy)
CREATE TABLE ecopack.organizations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    slug VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    industry VARCHAR(50),  -- logistics, ecommerce, manufacturing, etc.
    country VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Users for organizations
CREATE TABLE ecopack.users (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES ecopack.organizations(id),
    email VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50),  -- admin, analyst, planner, viewer
    password_hash VARCHAR(255),
    api_key_hash VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    UNIQUE(org_id, email)
);

-- ============================================================================
-- PRODUCTS & MATERIALS
-- ============================================================================

-- Products catalog
CREATE TABLE ecopack.products (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES ecopack.organizations(id),
    product_id VARCHAR(100) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100),  -- electronics, fragile, food, hazardous, etc.
    description TEXT,
    
    -- Physical specifications
    weight_kg FLOAT,
    length_cm FLOAT,
    width_cm FLOAT,
    height_cm FLOAT,
    fragility_level VARCHAR(20),  -- low, medium, high
    
    -- Shipping characteristics
    typical_shipping_distance_km INT,
    typical_shipping_method VARCHAR(50),  -- air, sea, ground
    temperature_sensitive BOOLEAN DEFAULT FALSE,
    temperature_min_celsius FLOAT DEFAULT -10,
    temperature_max_celsius FLOAT DEFAULT 50,
    humidity_sensitive BOOLEAN DEFAULT FALSE,
    humidity_min_pct FLOAT DEFAULT 20,
    humidity_max_pct FLOAT DEFAULT 80,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, product_id)
);

-- Suppliers/Vendors
CREATE TABLE ecopack.suppliers (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES ecopack.organizations(id),
    supplier_id VARCHAR(100) NOT NULL,
    supplier_name VARCHAR(255) NOT NULL,
    region VARCHAR(50),  -- US, EU, CHINA, INDIA, etc.
    country VARCHAR(50),
    confidence_score FLOAT DEFAULT 0.8,  -- 0-1 data quality confidence
    average_lead_time_days INT,
    reliability_percentage FLOAT,  -- historical on-time delivery %
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(org_id, supplier_id)
);

-- Packaging Materials Master Catalog
CREATE TABLE ecopack.packaging_materials (
    id SERIAL PRIMARY KEY,
    material_id VARCHAR(50) NOT NULL UNIQUE,
    material_name VARCHAR(255) NOT NULL,
    material_type VARCHAR(100),  -- cardboard, plastic, foam, paper, bioplastic, etc.
    material_description TEXT,
    
    -- Physical Properties
    unit_cost_usd FLOAT NOT NULL,
    weight_per_unit_kg FLOAT NOT NULL,
    strength_rating FLOAT,  -- 0-100 compression strength rating
    compression_strength_psi FLOAT,
    
    -- Environmental Properties
    carbon_footprint_kg_co2 FLOAT NOT NULL,
    recyclability_percentage FLOAT DEFAULT 0,  -- 0-100
    biodegradability_score FLOAT DEFAULT 0,  -- 0-100
    recycled_content_percentage FLOAT DEFAULT 0,  -- 0-100
    certifications TEXT,  -- JSON array: ["FSC", "PEFC", "ISO9001"]
    
    -- Durability & Protection
    moisture_resistance FLOAT DEFAULT 50,  -- 0-100
    thermal_resistance_celsius_range INT,  -- range capability
    crush_strength_rating FLOAT,
    puncture_resistance_rating FLOAT,
    
    -- Supply Chain
    supplier_id INTEGER NOT NULL REFERENCES ecopack.suppliers(id),
    supplier_region VARCHAR(50),
    supplier_availability_percentage FLOAT DEFAULT 80,
    average_lead_time_days INT,
    minimum_order_quantity INT DEFAULT 100,
    
    -- Regulatory
    regions_supported TEXT,  -- JSON array: ["US", "EU", "CHINA"]
    banned_regions TEXT,
    regulatory_compliance_score FLOAT DEFAULT 0.9,
    
    -- Data Quality
    data_last_verified TIMESTAMP,
    data_quality_score FLOAT DEFAULT 0.8,  -- confidence in data
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- ============================================================================
-- BUSINESS CONSTRAINTS & CONFIGURATIONS
-- ============================================================================

-- Organization Business Constraints
CREATE TABLE ecopack.business_constraints (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL UNIQUE REFERENCES ecopack.organizations(id),
    
    -- Cost Constraints
    max_cost_per_unit_usd FLOAT,
    monthly_packaging_budget_usd FLOAT,
    cost_importance_weight FLOAT DEFAULT 0.5,
    
    -- Sustainability Targets
    min_recyclability_percentage FLOAT DEFAULT 50,
    min_carbon_reduction_target_pct FLOAT DEFAULT 10,
    prefer_recycled_content BOOLEAN DEFAULT TRUE,
    sustainability_importance_weight FLOAT DEFAULT 0.5,
    
    -- Supplier Preferences
    supplier_priority VARCHAR(50),  -- domestic, regional, global
    preferred_supplier_ids TEXT,  -- JSON array
    avoid_supplier_ids TEXT,  -- JSON array
    
    -- Geographic & Regulatory
    required_region VARCHAR(50),
    required_certifications TEXT,  -- JSON array
    compliance_strictness VARCHAR(20),  -- lenient, moderate, strict
    
    -- Product Handling
    min_strength_required FLOAT DEFAULT 50,
    max_weight_allowed_kg FLOAT,
    climate_sensitivity VARCHAR(20),  -- low, moderate, high
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Optimization Objectives (per organization)
CREATE TABLE ecopack.optimization_objectives (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL UNIQUE REFERENCES ecopack.organizations(id),
    
    -- Weights (should sum to 1.0)
    cost_weight FLOAT DEFAULT 0.25,
    carbon_weight FLOAT DEFAULT 0.25,
    durability_weight FLOAT DEFAULT 0.20,
    recyclability_weight FLOAT DEFAULT 0.20,
    supplier_availability_weight FLOAT DEFAULT 0.05,
    compliance_weight FLOAT DEFAULT 0.05,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- OPTIMIZATION RUNS & RECOMMENDATIONS
-- ============================================================================

-- Optimization Runs (audit trail)
CREATE TABLE ecopack.optimization_runs (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES ecopack.organizations(id),
    user_id INTEGER REFERENCES ecopack.users(id),
    product_id INTEGER NOT NULL REFERENCES ecopack.products(id),
    
    -- Input parameters
    constraints_snapshot JSONB,  -- snapshot of constraints used
    objectives_snapshot JSONB,  -- snapshot of objectives used
    input_parameters JSONB,  -- product specs for this run
    
    -- Results
    top_recommendation_material_id VARCHAR(50),
    recommendation_status VARCHAR(50),  -- success, partial, failed
    error_message TEXT,
    
    -- Metadata
    execution_time_ms FLOAT,
    num_materials_evaluated INT,
    num_materials_feasible INT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Material Recommendations (detailed results)
CREATE TABLE ecopack.recommendations (
    id SERIAL PRIMARY KEY,
    optimization_run_id INTEGER NOT NULL REFERENCES ecopack.optimization_runs(id),
    material_id VARCHAR(50) NOT NULL REFERENCES ecopack.packaging_materials(material_id),
    
    -- Scores
    cost_score FLOAT,
    carbon_score FLOAT,
    durability_score FLOAT,
    recyclability_score FLOAT,
    supplier_score FLOAT,
    compliance_score FLOAT,
    overall_score FLOAT,
    
    -- Metadata
    rank INT,
    confidence_score FLOAT,
    decision_factors JSONB,
    trade_offs JSONB,
    explanation_text TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Recommendation Explanations
CREATE TABLE ecopack.explanation_details (
    id SERIAL PRIMARY KEY,
    recommendation_id INTEGER NOT NULL REFERENCES ecopack.recommendations(id),
    
    -- Explainability data
    key_features JSONB,  -- feature importance breakdown
    feature_contributions JSONB,
    constraints_satisfied TEXT[],
    constraints_violated TEXT[],
    shap_values JSONB,  -- raw SHAP values for debugging
    model_version VARCHAR(50),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- SCENARIO SIMULATION
-- ============================================================================

-- Saved Scenarios
CREATE TABLE ecopack.scenarios (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES ecopack.organizations(id),
    created_by_user_id INTEGER REFERENCES ecopack.users(id),
    
    scenario_name VARCHAR(255) NOT NULL,
    scenario_description TEXT,
    scenario_type VARCHAR(50),  -- cost_reduction, sustainability_increase, etc.
    
    -- Scenario parameters (modifications to constraints/objectives)
    cost_multiplier FLOAT,  -- multiply cost constraint
    sustainability_multiplier FLOAT,  -- multiply sustainability targets
    weight_multiplier FLOAT,
    supplier_changes JSONB,
    regulatory_changes JSONB,
    
    -- Results
    results_summary JSONB,  -- cached results
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_favorite BOOLEAN DEFAULT FALSE
);

-- Scenario Comparison Results
CREATE TABLE ecopack.scenario_results (
    id SERIAL PRIMARY KEY,
    scenario_id INTEGER NOT NULL REFERENCES ecopack.scenarios(id),
    product_id INTEGER NOT NULL REFERENCES ecopack.products(id),
    
    top_material_id VARCHAR(50),
    top_material_score FLOAT,
    cost_impact FLOAT,
    co2_impact FLOAT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- ANALYTICS & INSIGHTS
-- ============================================================================

-- Material Usage Analytics
CREATE TABLE ecopack.material_usage_analytics (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES ecopack.organizations(id),
    material_id VARCHAR(50) NOT NULL REFERENCES ecopack.packaging_materials(material_id),
    
    -- Usage metrics
    times_recommended INT DEFAULT 0,
    times_actually_used INT DEFAULT 0,
    adoption_rate FLOAT,  -- % of recommendations that were used
    
    -- Performance metrics
    avg_cost_per_unit FLOAT,
    total_cost_invested FLOAT,
    estimated_co2_saved_kg FLOAT,
    estimated_cost_savings_usd FLOAT,
    
    analytics_period_start DATE,
    analytics_period_end DATE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Organization-level Sustainability Report
CREATE TABLE ecopack.sustainability_reports (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES ecopack.organizations(id),
    report_period VARCHAR(20),  -- monthly, quarterly, annual
    report_year_month VARCHAR(7),  -- YYYY-MM format
    
    -- Aggregate metrics
    total_units_packaged INT,
    total_co2_footprint_kg FLOAT,
    avg_co2_per_unit_kg FLOAT,
    total_waste_avoided_kg FLOAT,
    total_recycled_material_kg FLOAT,
    total_cost_usd FLOAT,
    avg_cost_per_unit FLOAT,
    
    -- Trends
    co2_reduction_vs_previous_pct FLOAT,
    cost_reduction_vs_previous_pct FLOAT,
    
    -- Recommendations impact
    recommendations_implemented INT,
    estimated_impact JSONB,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- MODEL & SYSTEM TRACKING
-- ============================================================================

-- Model Registry
CREATE TABLE ecopack.model_registry (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    model_type VARCHAR(50),  -- ensemble, xgboost, random_forest, etc.
    
    -- Metrics
    accuracy_score FLOAT,
    precision_score FLOAT,
    recall_score FLOAT,
    f1_score FLOAT,
    custom_metrics JSONB,
    
    -- Metadata
    training_data_size INT,
    training_date TIMESTAMP,
    is_active BOOLEAN DEFAULT FALSE,
    deployed_date TIMESTAMP,
    
    feature_importance JSONB,
    model_path VARCHAR(255),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(model_name, model_version)
);

-- Data Drift & Model Performance Monitoring
CREATE TABLE ecopack.model_drift_monitoring (
    id SERIAL PRIMARY KEY,
    model_id INTEGER REFERENCES ecopack.model_registry(id),
    
    -- Drift metrics
    prediction_drift_detected BOOLEAN DEFAULT FALSE,
    feature_drift_detected BOOLEAN DEFAULT FALSE,
    performance_degradation_pct FLOAT,
    
    -- Details
    drift_score FLOAT,
    affected_features TEXT[],
    recommendations TEXT,
    
    monitoring_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- API Usage & Audit Log
CREATE TABLE ecopack.api_audit_log (
    id SERIAL PRIMARY KEY,
    org_id INTEGER NOT NULL REFERENCES ecopack.organizations(id),
    user_id INTEGER REFERENCES ecopack.users(id),
    
    endpoint VARCHAR(255),
    method VARCHAR(10),  -- GET, POST, etc.
    request_params JSONB,
    response_status INT,
    error_message TEXT,
    
    execution_time_ms FLOAT,
    ip_address VARCHAR(45),
    user_agent VARCHAR(500),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

CREATE INDEX idx_products_org_id ON ecopack.products(org_id);
CREATE INDEX idx_products_category ON ecopack.products(category);
CREATE INDEX idx_suppliers_org_id ON ecopack.suppliers(org_id);
CREATE INDEX idx_suppliers_region ON ecopack.suppliers(region);
CREATE INDEX idx_materials_type ON ecopack.packaging_materials(material_type);
CREATE INDEX idx_materials_supplier ON ecopack.packaging_materials(supplier_id);
CREATE INDEX idx_materials_cost ON ecopack.packaging_materials(unit_cost_usd);
CREATE INDEX idx_materials_carbon ON ecopack.packaging_materials(carbon_footprint_kg_co2);
CREATE INDEX idx_optimization_runs_org_id ON ecopack.optimization_runs(org_id);
CREATE INDEX idx_optimization_runs_product ON ecopack.optimization_runs(product_id);
CREATE INDEX idx_optimization_runs_created ON ecopack.optimization_runs(created_at DESC);
CREATE INDEX idx_recommendations_run_id ON ecopack.recommendations(optimization_run_id);
CREATE INDEX idx_recommendations_material ON ecopack.recommendations(material_id);
CREATE INDEX idx_scenarios_org_id ON ecopack.scenarios(org_id);
CREATE INDEX idx_audit_log_org_id ON ecopack.api_audit_log(org_id);
CREATE INDEX idx_audit_log_created ON ecopack.api_audit_log(created_at DESC);

-- ============================================================================
-- SAMPLE DATA INSERTION
-- ============================================================================

-- Insert sample organization
INSERT INTO ecopack.organizations (name, slug, industry, country) 
VALUES ('TechShip Logistics', 'techship-logistics', 'logistics', 'US');

-- Get organization ID
DO $$
DECLARE
    org_id INT;
BEGIN
    SELECT id INTO org_id FROM ecopack.organizations WHERE slug = 'techship-logistics';
    
    -- Insert sample users
    INSERT INTO ecopack.users (org_id, email, full_name, role) VALUES
    (org_id, 'admin@techship.com', 'Sarah Johnson', 'admin'),
    (org_id, 'analyst@techship.com', 'Mike Chen', 'analyst');
    
    -- Insert sample suppliers
    INSERT INTO ecopack.suppliers (org_id, supplier_id, supplier_name, region, average_lead_time_days, reliability_percentage) VALUES
    (org_id, 'SUPP001', 'Sustainable Materials Co.', 'US', 14, 95),
    (org_id, 'SUPP002', 'EcoBox International', 'EU', 21, 92),
    (org_id, 'SUPP003', 'Green Packaging Ltd', 'US', 7, 98);
    
END $$;

CREATE OR REPLACE FUNCTION insert_sample_materials() RETURNS void AS $$
DECLARE
    org_id INT;
    supp_id INT;
BEGIN
    SELECT id INTO org_id FROM ecopack.organizations WHERE slug = 'techship-logistics';
    SELECT id INTO supp_id FROM ecopack.suppliers WHERE supplier_id = 'SUPP001' LIMIT 1;
    
    INSERT INTO ecopack.packaging_materials (
        material_id, material_name, material_type, unit_cost_usd,
        weight_per_unit_kg, strength_rating, carbon_footprint_kg_co2,
        recyclability_percentage, recycled_content_percentage, supplier_id,
        supplier_region, certifications, regions_supported
    ) VALUES
    ('MAT001', 'Recycled Cardboard Box Standard', 'cardboard', 2.50, 0.5, 85, 0.8, 95, 80, supp_id, 'US', '["FSC","ISO9001"]', '["US","EU"]'),
    ('MAT002', 'Premium Kraft Cardboard', 'cardboard', 3.20, 0.6, 92, 1.2, 85, 60, supp_id, 'US', '["FSC","PEFC"]', '["US","EU","CHINA"]'),
    ('MAT003', 'Bioplastic Padding', 'bioplastic', 1.80, 0.2, 70, 0.5, 100, 0, supp_id, 'EU', '["ISO9001"]', '["EU","US"]'),
    ('MAT004', 'Recycled Plastic Mailer', 'plastic', 0.95, 0.15, 65, 2.1, 75, 100, supp_id, 'US', '[]', '["US"]'),
    ('MAT005', 'Mushroom Foam Protective', 'biodegradable', 4.50, 0.3, 75, 0.2, 100, 0, supp_id, 'US', '["PEFC"]', '["US","EU"]');
    
END;
$$ LANGUAGE plpgsql;

SELECT insert_sample_materials();

DO $$
DECLARE
    org_id INT;
BEGIN
    SELECT id INTO org_id FROM ecopack.organizations WHERE slug = 'techship-logistics';
    
    -- Insert sample products
    INSERT INTO ecopack.products (
        org_id, product_id, product_name, category, weight_kg,
        fragility_level, temperature_sensitive
    ) VALUES
    (org_id, 'PROD001', 'Electronics Device Package', 'electronics', 2.5, 'high', TRUE),
    (org_id, 'PROD002', 'Food Container Set', 'food', 1.2, 'medium', TRUE),
    (org_id, 'PROD003', 'Textiles Bundle', 'textiles', 5.0, 'low', FALSE);
    
    -- Insert constraints
    INSERT INTO ecopack.business_constraints (
        org_id, max_cost_per_unit_usd, min_recyclability_percentage,
        cost_importance_weight, sustainability_importance_weight,
        required_region, compliance_strictness
    ) VALUES
    (org_id, 5.0, 75, 0.4, 0.6, 'US', 'moderate');
    
    -- Insert objectives
    INSERT INTO ecopack.optimization_objectives (
        org_id, cost_weight, carbon_weight, durability_weight,
        recyclability_weight, supplier_availability_weight, compliance_weight
    ) VALUES
    (org_id, 0.25, 0.30, 0.20, 0.15, 0.05, 0.05);
    
END $$;

-- Investor-Ready Nutritional Analytics Table
-- Create this table directly in your Supabase SQL Editor

CREATE TABLE IF NOT EXISTS nutritional_assessments (
    -- Primary identifiers
    id VARCHAR PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id VARCHAR NOT NULL DEFAULT gen_random_uuid(),
    
    -- User Demographics (Research Segments)
    age VARCHAR(10),
    biological_sex VARCHAR(20),
    race_ethnicity VARCHAR(50),
    region VARCHAR(30),
    goal VARCHAR(30),
    
    -- Dietary Profile (Key Research Variables)
    diet_type VARCHAR(30),
    red_meat_frequency VARCHAR(30),
    oyster_consumption VARCHAR(30),
    phytate_rich_diet VARCHAR(30),
    alcohol_use VARCHAR(20),
    smoking VARCHAR(20),
    
    -- Female-Specific Health Data (Critical for Iron Analysis)
    pregnancy_status VARCHAR(20),
    postpartum_12mo VARCHAR(10),
    menses_flow VARCHAR(20),
    menses_duration_days VARCHAR(10),
    lactation VARCHAR(10),
    
    -- Lifestyle & Health Factors
    exercise_level VARCHAR(30),
    sleep_quality VARCHAR(20),
    stress_level VARCHAR(20),
    time_outside VARCHAR(20),
    hydration VARCHAR(30),
    sugar_intake VARCHAR(20),
    
    -- Medical History (Risk Multipliers)
    celiac_or_ibd BOOLEAN DEFAULT false,
    chronic_diarrhea BOOLEAN DEFAULT false,
    bariatric_surgery BOOLEAN DEFAULT false,
    gi_bleed_history BOOLEAN DEFAULT false,
    blood_donation_12mo BOOLEAN DEFAULT false,
    ppi_use BOOLEAN DEFAULT false,
    
    -- Physical Symptoms & Arrays (Multi-select data)
    physical_symptoms JSONB,
    medical_history JSONB,
    medication_use JSONB,
    favorite_foods JSONB,
    cravings JSONB,
    fruit_intake JSONB,
    vegetable_intake JSONB,
    supplement_use JSONB,
    nutrient_guess JSONB,
    
    -- AI Analysis Results (Core Business Metrics)
    iron_deficiency_probability DECIMAL(5,4),
    zinc_deficiency_probability DECIMAL(5,4),
    vitamin_d_deficiency_probability DECIMAL(5,4),
    b12_deficiency_probability DECIMAL(5,4),
    magnesium_deficiency_probability DECIMAL(5,4),
    calcium_deficiency_probability DECIMAL(5,4),
    folate_deficiency_probability DECIMAL(5,4),
    vitamin_c_deficiency_probability DECIMAL(5,4),
    
    -- Risk Categorization (Business Intelligence)
    high_risk_nutrients JSONB, -- >70% probability
    moderate_risk_nutrients JSONB, -- 30-70%
    low_risk_nutrients JSONB, -- <30%
    
    -- Activated Risk Factors (Research Gold Mine)
    iron_risk_factors JSONB,
    zinc_risk_factors JSONB,
    vitamin_d_risk_factors JSONB,
    b12_risk_factors JSONB,
    
    -- User Journey Analytics
    total_questions_answered INTEGER,
    questions_skipped INTEGER,
    completion_time_minutes DECIMAL(5,2),
    
    -- Metadata
    raw_quiz_responses JSONB NOT NULL, -- Backup of full form
    analysis_version VARCHAR(10) DEFAULT 'v1.0',
    created_at TIMESTAMP DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP DEFAULT NOW() NOT NULL
);

-- Create indexes for investor analytics queries
CREATE INDEX idx_nutritional_assessments_created_at ON nutritional_assessments(created_at);
CREATE INDEX idx_nutritional_assessments_demographics ON nutritional_assessments(age, biological_sex, region);
CREATE INDEX idx_nutritional_assessments_iron_risk ON nutritional_assessments(iron_deficiency_probability);
CREATE INDEX idx_nutritional_assessments_session_id ON nutritional_assessments(session_id);

-- Success message
SELECT 'Investor-ready nutritional analytics table created successfully! 🚀' as status;
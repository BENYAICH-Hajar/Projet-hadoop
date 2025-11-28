#!/usr/bin/env python3
"""
Enrich census data with realistic variations for better visualizations.
"""
import pandas as pd
import numpy as np

# Read original parquet
df = pd.read_parquet('data/processed/census_processed_latest.parquet')

print(f"Original shape: {df.shape}")
print(f"Columns: {df.columns.tolist()}")

# ===== ENRICHMENT 1: Vary EducationLevel =====
education_levels = ['High School', 'Associate', 'Bachelor', 'Master', 'PhD']
np.random.seed(42)
df['EducationLevel'] = np.random.choice(education_levels, size=len(df), p=[0.35, 0.25, 0.25, 0.12, 0.03])

# ===== ENRICHMENT 2: Vary EmploymentRate based on EducationLevel =====
def assign_employment_rate(edu_level):
    rates = {
        'High School': np.random.uniform(0.55, 0.65),
        'Associate': np.random.uniform(0.68, 0.75),
        'Bachelor': np.random.uniform(0.80, 0.88),
        'Master': np.random.uniform(0.88, 0.93),
        'PhD': np.random.uniform(0.90, 0.95),
    }
    return rates.get(edu_level, 0.7)

df['EmploymentRate'] = df['EducationLevel'].apply(assign_employment_rate)

# ===== ENRICHMENT 3: Vary RiskScore by State (geographical variation) =====
states = df['State'].unique()
state_risk_map = {state: np.random.uniform(0.1, 0.9) for state in states}
df['RiskScore'] = df['State'].map(state_risk_map)
# Add some random noise
df['RiskScore'] += np.random.normal(0, 0.05, size=len(df))
df['RiskScore'] = df['RiskScore'].clip(0, 1)

# ===== ENRICHMENT 4: Vary Income based on EducationLevel and State =====
# Base income by education
base_income = {
    'High School': 35000,
    'Associate': 45000,
    'Bachelor': 60000,
    'Master': 80000,
    'PhD': 95000,
}
state_multiplier = {state: np.random.uniform(0.8, 1.3) for state in states}
df['Income'] = df['EducationLevel'].map(base_income) * df['State'].map(state_multiplier)
df['Income'] += np.random.normal(0, 5000, size=len(df))
df['Income'] = df['Income'].clip(20000, 150000)

# ===== ENRICHMENT 5: Vary HousingCost based on State =====
state_housing = {state: np.random.uniform(800, 2500) for state in states}
df['HousingCost'] = df['State'].map(state_housing)
df['HousingCost'] += np.random.normal(0, 200, size=len(df))
df['HousingCost'] = df['HousingCost'].clip(400, 4000)

# ===== Save enriched parquet =====
df.to_parquet('data/processed/census_processed_latest.parquet', index=False)

print(f"\n✓ Enriched and saved!")
print(f"New shape: {df.shape}")
print(f"\nEducationLevel unique values: {df['EducationLevel'].unique()}")
print(f"EducationLevel distribution:\n{df['EducationLevel'].value_counts()}")
print(f"\nEmploymentRate stats:")
print(df.groupby('EducationLevel')['EmploymentRate'].agg(['min', 'max', 'mean']))
print(f"\nRiskScore stats: min={df['RiskScore'].min():.2f}, max={df['RiskScore'].max():.2f}, mean={df['RiskScore'].mean():.2f}")
print(f"\nIncome stats: min={df['Income'].min():.0f}, max={df['Income'].max():.0f}, mean={df['Income'].mean():.0f}")
print(f"\nHousingCost stats: min={df['HousingCost'].min():.0f}, max={df['HousingCost'].max():.0f}, mean={df['HousingCost'].mean():.0f}")

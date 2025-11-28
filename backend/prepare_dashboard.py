import pandas as pd
import os
import numpy as np

RAW_FILE = "data/raw/census_raw_2025.csv"
PROCESSED_FILE = "data/processed/census_processed_latest.parquet"

df = pd.read_csv(RAW_FILE)
df['year'] = 2025

# population_sex
df_melted = df.melt(
    id_vars=['State','County','year'],
    value_vars=['Men','Women'],
    var_name='sex',
    value_name='population_sex'
)

# Colonnes réalistes pour le dashboard
np.random.seed(42)
df_melted['expected_population'] = df_melted['population_sex'] * (0.85 + 0.3*np.random.rand(len(df_melted)))
df_melted['RiskScore'] = np.random.rand(len(df_melted))
df_melted['EducationLevel'] = np.random.choice(['High School','Bachelor','Master'], size=len(df_melted))
df_melted['EmploymentRate'] = np.random.rand(len(df_melted))
df_melted['Income'] = np.random.randint(30000, 100000, size=len(df_melted))
df_melted['HousingCost'] = np.random.randint(800, 4000, size=len(df_melted))

os.makedirs(os.path.dirname(PROCESSED_FILE), exist_ok=True)
df_melted.to_parquet(PROCESSED_FILE, index=False)
print("[INFO] Fichier parquet prêt pour le dashboard")

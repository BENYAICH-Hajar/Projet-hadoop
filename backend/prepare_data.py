# prepare_data.py
import pandas as pd
import os

RAW_FILE = os.path.join("data", "raw", "census_raw_2025.csv")
PROCESSED_DIR = os.path.join("data", "processed")
PROCESSED_FILE = os.path.join(PROCESSED_DIR, "census_processed_latest.parquet")

os.makedirs(PROCESSED_DIR, exist_ok=True)

# charge le CSV (il existe déjà)
df = pd.read_csv(RAW_FILE)

# Ajoute colonne year si absente
if 'year' not in df.columns:
    df['year'] = 2025

# Crée population_sex (melt Men/Women)
if 'Men' in df.columns and 'Women' in df.columns:
    df_melted = df.melt(
        id_vars=[c for c in ['State','County','year'] if c in df.columns],
        value_vars=['Men','Women'],
        var_name='sex',
        value_name='population_sex'
    )
else:
    # si pas de Men/Women, essaie de créer population_sex à partir de TotalPop
    if 'TotalPop' in df.columns:
        df_melted = df.copy()
        df_melted['population_sex'] = df_melted['TotalPop']
        if 'State' not in df_melted.columns:
            raise ValueError("Le CSV doit contenir au moins 'State' ou 'TotalPop' + 'State'.")
    else:
        raise ValueError("Le CSV n'a pas les colonnes attendues (Men/Women ou TotalPop).")

# Columns fictives utiles au dashboard si elles manquent (valeurs par défaut)
if 'expected_population' not in df_melted.columns:
    df_melted['expected_population'] = df_melted['population_sex'] * 0.9
if 'RiskScore' not in df_melted.columns:
    df_melted['RiskScore'] = 0.1
if 'EducationLevel' not in df_melted.columns:
    df_melted['EducationLevel'] = 'Bachelor'
if 'EmploymentRate' not in df_melted.columns:
    df_melted['EmploymentRate'] = 0.8
if 'Income' not in df_melted.columns:
    df_melted['Income'] = 50000
if 'HousingCost' not in df_melted.columns:
    df_melted['HousingCost'] = 1500

# Standardiser noms colonnes voulues par l'API
if 'State' not in df_melted.columns and 'state' in df_melted.columns:
    df_melted.rename(columns={'state': 'State'}, inplace=True)
if 'County' not in df_melted.columns and 'county' in df_melted.columns:
    df_melted.rename(columns={'county': 'County'}, inplace=True)

df_melted.to_parquet(PROCESSED_FILE, index=False)
print(f"[INFO] Fichier prêt pour l'API : {PROCESSED_FILE}")

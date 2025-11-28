#!/usr/bin/env python3
import pandas as pd

df = pd.read_parquet('data/processed/census_processed_latest.parquet')

print("=== RAW PARQUET DATA ===")
print("Columns:", df.columns.tolist())
print("\nFirst 5 rows:")
print(df[['State', 'EducationLevel', 'EmploymentRate']].head())

print("\n=== EMPLOYMENT RATE DATA ===")
print(df[['EducationLevel', 'EmploymentRate']].head(20))

print("\n=== GROUPED BY EDUCATION LEVEL ===")
grouped = df.groupby('EducationLevel', as_index=False)['EmploymentRate'].mean()
print(grouped)

print("\n=== STATS ===")
print("EmploymentRate min:", df['EmploymentRate'].min())
print("EmploymentRate max:", df['EmploymentRate'].max())
print("EmploymentRate mean:", df['EmploymentRate'].mean())


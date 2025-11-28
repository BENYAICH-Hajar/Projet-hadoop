import pandas as pd

df = pd.read_parquet("data/processed/census_processed_latest.parquet")
print(df.head())

import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_parquet("data/processed/census_processed_latest.parquet")

summary = df.groupby(["sex"])["population_sex"].sum().reset_index()

plt.bar(summary["sex"], summary["population_sex"], color=["blue","pink"])
plt.title("Population par sexe en 2025")
plt.ylabel("Population")
plt.show()

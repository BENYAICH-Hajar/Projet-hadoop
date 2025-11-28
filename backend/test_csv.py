import pandas as pd

# Charger ton CSV
df = pd.read_csv("data/raw/census_raw_2025.csv")

# Ajouter la colonne year
df['year'] = 2025

# Créer une colonne population totale
df['population'] = df['TotalPop']

# Transformer Men/Women en colonne sex (optionnel)
df_melted = df.melt(
    id_vars=['State','County','year'],   # <-- utiliser la casse exacte
    value_vars=['Men','Women'],
    var_name='sex',
    value_name='population_sex'
)

print(df_melted.head())

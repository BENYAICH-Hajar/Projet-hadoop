import pandas as pd
import os
from glob import glob
from storage import PROCESSED_DIR  # assure-toi que ce dossier existe

class TrendsAnalyzer:
    def __init__(self, df):
        self.df = df

    def population_change(self, state=None, county=None):
        data = self.df.copy()
        if state:
            data = data[data["State"] == state]   # colonne avec majuscule
        if county:
            data = data[data["County"] == county]
        # Regrouper par année et sexe
        trend = data.groupby(["year", "sex"])["population_sex"].sum().reset_index()
        return trend.to_dict(orient="records")

    def percent_change(self, state=None, county=None):
        data = self.df.copy()
        if state:
            data = data[data["State"] == state]
        if county:
            data = data[data["County"] == county]
        yearly = data.groupby("year")["population_sex"].sum().pct_change().fillna(0)
        return yearly.to_dict()


# Fonction exportable pour FastAPI
def get_population_trends(state=None, county=None):
    # Récupère le dernier fichier traité dans PROCESSED_DIR
    files = glob(os.path.join(PROCESSED_DIR, "*.parquet"))
    if not files:
        raise FileNotFoundError("Aucun fichier traité trouvé. Exécutez d'abord prepare_data.py.")
    
    latest_file = sorted(files)[-1]  # le fichier le plus récent
    df = pd.read_parquet(latest_file)  # utilise le fichier trouvé
    
    analyzer = TrendsAnalyzer(df)
    return analyzer.population_change(state=state, county=county)

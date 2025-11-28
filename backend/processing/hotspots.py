import os
import pandas as pd
from storage import PROCESSED_DIR

class HousingAnalyzer:
    def __init__(self, df):
        """
        df doit contenir au minimum :
        - state
        - county
        - median_income
        - housing_cost
        - area_type (urban/rural)
        """
        self.df = df

    def housing_affordability(self, state=None, county=None, urban_rural=None):
        """
        Analyse le coût moyen du logement par rapport au revenu médian.
        Filtrage optionnel par État, comté ou type de zone (urban/rural).
        """
        df = self.df.copy()

        if state:
            df = df[df["state"] == state]
        if county:
            df = df[df["county"] == county]
        if urban_rural:
            df = df[df["area_type"] == urban_rural]

        grouped = (
            df.groupby(["state", "county", "area_type"])
            .agg({
                "median_income": "mean",
                "housing_cost": "mean",
                "population": "sum"
            })
            .reset_index()
        )

        grouped["housing_income_ratio"] = grouped["housing_cost"] / grouped["median_income"]

        return grouped.to_dict(orient="records")


# ----------------- Fonction exportable pour FastAPI -----------------

def get_housing_affordability(state=None, county=None, urban_rural=None):
    """
    Lit le dernier fichier Parquet et retourne l'analyse logement vs revenu.
    """
    files = [f for f in os.listdir(PROCESSED_DIR) if f.startswith("census_processed_")]
    if not files:
        return []

    latest_file = sorted(files)[-1]
    df = pd.read_parquet(os.path.join(PROCESSED_DIR, latest_file))

    analyzer = HousingAnalyzer(df)
    return analyzer.housing_affordability(state=state, county=county, urban_rural=urban_rural)

import os
import pandas as pd
from storage import PROCESSED_DIR

class SocioEconomicAnalyzer:
    def __init__(self, df):
        """
        df doit contenir au minimum :
        - state
        - county
        - year
        - education_level
        - employment_rate
        - unemployment_rate
        - median_income
        - population
        """
        self.df = df

    def education_vs_employment(self, state=None, county=None):
        """
        Analyse l’impact du niveau d’éducation sur le taux d’emploi.
        """
        df = self.df.copy()
        if state:
            df = df[df["state"] == state]
        if county:
            df = df[df["county"] == county]

        grouped = (
            df.groupby("education_level")
            .agg({
                "employment_rate": "mean",
                "unemployment_rate": "mean",
                "median_income": "mean",
                "population": "sum"
            })
            .reset_index()
        )

        return grouped.to_dict(orient="records")

    def income_gap(self, state=None):
        """
        Analyse le revenu médian par comté dans un État.
        """
        df = self.df.copy()
        if state:
            df = df[df["state"] == state]

        grouped = (
            df.groupby(["state", "county"])
            .agg({
                "median_income": "mean",
                "population": "sum"
            })
            .reset_index()
        )

        grouped = grouped.sort_values(by="median_income", ascending=False)
        return grouped.to_dict(orient="records")

    def urban_vs_rural_housing(self):
        """
        Compare le coût du logement par rapport au revenu médian
        entre zones urbaines et rurales.
        """
        df = self.df.copy()
        if "area_type" not in df.columns:
            raise ValueError("Le dataset doit contenir une colonne 'area_type' (urban/rural).")

        grouped = (
            df.groupby("area_type")
            .agg({
                "median_income": "mean",
                "housing_cost": "mean",
                "population": "sum"
            })
            .reset_index()
        )

        grouped["housing_income_ratio"] = grouped["housing_cost"] / grouped["median_income"]
        return grouped.to_dict(orient="records")

    def correlations(self, state=None):
        """
        Renvoie les corrélations socio-économiques :
        - éducation ↔ emploi
        - revenu ↔ chômage
        - revenu ↔ emploi
        """
        df = self.df.copy()
        if state:
            df = df[df["state"] == state]

        corr = df[[
            "employment_rate",
            "unemployment_rate",
            "median_income",
        ]].corr()

        return corr.to_dict()


# ----------------- Fonction exportable pour FastAPI -----------------

def get_education_employment(state=None, county=None):
    """
    Lit le dernier fichier Parquet et retourne l'analyse éducation vs emploi.
    """
    files = [f for f in os.listdir(PROCESSED_DIR) if f.startswith("census_processed_")]
    if not files:
        return []

    latest_file = sorted(files)[-1]
    df = pd.read_parquet(os.path.join(PROCESSED_DIR, latest_file))

    analyzer = SocioEconomicAnalyzer(df)
    return analyzer.education_vs_employment(state=state, county=county)

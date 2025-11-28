import os
import pandas as pd
from storage import PROCESSED_DIR

class TimeRiskAnalyzer:
    def __init__(self, df):
        """
        df doit contenir au minimum :
        - state
        - county
        - year
        - some_metric (à définir selon l'analyse du risque dans le temps)
        """
        self.df = df

    def time_risk(self, state=None):
        """
        Analyse des risques ou tendances dans le temps pour un État donné.
        Par défaut, analyse sur tous les États.
        """
        df = self.df.copy()
        if state:
            df = df[df["state"] == state]

        # Exemple : calculer la variation annuelle moyenne de 'some_metric'
        if "some_metric" not in df.columns:
            raise ValueError("Le dataset doit contenir une colonne 'some_metric'.")

        yearly = df.groupby("year")["some_metric"].mean().reset_index()
        yearly["pct_change"] = yearly["some_metric"].pct_change().fillna(0)

        return yearly.to_dict(orient="records")


# ----------------- Fonction exportable pour FastAPI -----------------

def get_time_risk(state=None):
    """
    Lit le dernier fichier Parquet et retourne l'analyse du risque dans le temps.
    """
    files = [f for f in os.listdir(PROCESSED_DIR) if f.startswith("census_processed_")]
    if not files:
        return []

    latest_file = sorted(files)[-1]
    df = pd.read_parquet(os.path.join(PROCESSED_DIR, latest_file))

    analyzer = TimeRiskAnalyzer(df)
    return analyzer.time_risk(state=state)

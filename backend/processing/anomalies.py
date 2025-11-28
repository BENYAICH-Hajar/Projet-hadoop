import os
import pandas as pd

PROCESSED_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "processed")

class AnomaliesAnalyzer:
    def __init__(self, df):
        self.df = df

    def anomalies(self, state=None):
        df = self.df.copy()
        if state:
            df = df[df["State"] == state]

        # Calculer l'anomalie population_sex - expected_population pour tout le monde
        if "population_sex" in df.columns and "expected_population" in df.columns:
            df["anomaly"] = df["population_sex"] - df["expected_population"]
        else:
            df["anomaly"] = 0  # valeur par défaut si colonnes manquantes

        # Optionnel : marque les outliers
        df["is_outlier"] = False
        metrics = ["population_sex", "expected_population"]
        for metric in metrics:
            if metric in df.columns:
                mean = df[metric].mean()
                std = df[metric].std()
                threshold_upper = mean + 3 * std
                threshold_lower = mean - 3 * std
                df.loc[(df[metric] > threshold_upper) | (df[metric] < threshold_lower), "is_outlier"] = True

        return df[["State", "anomaly"]].to_dict(orient="records")


def get_anomalies(state=None):
    files = [f for f in os.listdir(PROCESSED_DIR) if f.startswith("census_processed_")]
    if not files:
        return []
    latest_file = sorted(files)[-1]
    df = pd.read_parquet(os.path.join(PROCESSED_DIR, latest_file))
    analyzer = AnomaliesAnalyzer(df)
    return analyzer.anomalies(state=state)

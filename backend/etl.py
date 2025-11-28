"""
ETL : Lit la copie raw la plus récente, nettoie et écrit Parquet dans processed/.
Conserve les métadonnées séparées (metadata.db). Ne mélange pas les colonnes metadata dans les données.
"""

import os
import glob
import pandas as pd
from datetime import datetime
from storage import PROCESSED_DIR, RAW_DIR, register_file


def latest_raw() -> str:
    """Renvoie le fichier raw le plus récent."""
    files = glob.glob(os.path.join(RAW_DIR, 'census_raw_*.csv'))
    if not files:
        raise FileNotFoundError('Aucun fichier raw trouvé. Exécutez d’abord l’ingestion.')
    # Trie par nom de fichier puis prend le dernier
    return sorted(files)[-1]


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Nettoyage générique :
    - normalise les noms de colonnes
    - supprime les doublons
    - cast de certaines colonnes
    """
    df = df.copy()
    df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
    df = df.drop_duplicates()

    # Colonnes à caster en numérique si présentes
    numeric_cols = ['year', 'age', 'male', 'female', 'median_income', 'population', 'employment_rate', 'unemployment_rate']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Supprime les lignes entièrement vides après conversion
    df = df.dropna(how='all')

    return df


def run_etl() -> str:
    """Exécute le pipeline ETL : raw -> cleaned Parquet + enregistrement métadonnées."""
    raw_file = latest_raw()
    print(f"[INFO] Lecture du fichier raw : {raw_file}")
    
    df = pd.read_csv(raw_file)
    df_clean = clean_dataframe(df)

    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    out_name = f'census_processed_{ts}.parquet'
    out_path = os.path.join(PROCESSED_DIR, out_name)

    # Sauvegarde en Parquet
    df_clean.to_parquet(out_path, index=False)
    print(f"[INFO] Fichier nettoyé sauvegardé -> {out_path}")

    # Enregistrement dans les métadonnées
    register_file(out_name, out_path, len(df_clean))
    print(f"[INFO] Métadonnées mises à jour pour {out_name}")

    return out_path


if __name__ == '__main__':
    processed_file = run_etl()
    print('ETL terminé. Processed ->', processed_file)

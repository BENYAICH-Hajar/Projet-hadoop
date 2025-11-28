"""
Ingestion script (batch). Télécharge ou lit un CSV fourni et enregistre une copie raw.
"""
import os
import shutil
import requests
from datetime import datetime
from storage import RAW_DIR, DATA_DIR, PROCESSED_DIR, register_file
import pandas as pd


def save_raw_from_path(src_path: str):
    """Copy local file to raw folder with timestamped name."""
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    dest_name = f'census_raw_{ts}.csv'
    dest_path = os.path.join(RAW_DIR, dest_name)
    shutil.copy(src_path, dest_path)
    df = pd.read_csv(dest_path)
    register_file(dest_name, dest_path, len(df))
    return dest_path


def download_and_save(url: str):
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    ts = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
    dest_name = f'census_raw_{ts}.csv'
    dest_path = os.path.join(RAW_DIR, dest_name)
    with open(dest_path, 'wb') as f:
        f.write(r.content)
    df = pd.read_csv(dest_path)
    register_file(dest_name, dest_path, len(df))
    return dest_path


if __name__ == '__main__':
    # Exemple d'utilisation local : python ingest.py --local data/census.csv
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--url', help='URL to download CSV')
    p.add_argument('--local', help='Local path to CSV')
    args = p.parse_args()
    if args.url:
        path = download_and_save(args.url)
        print('Saved raw to', path)
    elif args.local:
        path = save_raw_from_path(args.local)
        print('Copied raw to', path)
    else:
        print('Provide --url or --local')
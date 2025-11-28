# test_routes.py
import requests

urls = [
    "http://127.0.0.1:8000/ping",
    "http://127.0.0.1:8000/processing/trends",
    "http://127.0.0.1:8000/processing/education_employment",
    "http://127.0.0.1:8000/processing/housing_affordability",
    "http://127.0.0.1:8000/processing/time_risk",
    "http://127.0.0.1:8000/processing/anomalies"
]

for url in urls:
    try:
        r = requests.get(url, timeout=10)
        print("="*80)
        print(url)
        print("status:", r.status_code)
        print("body sample:", r.json() if r.status_code == 200 else r.text)
    except Exception as e:
        print("ERROR for", url, e)

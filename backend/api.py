import os
from typing import List
from typing import List, Optional
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# Crée l'application FastAPI
app = FastAPI(
    title="Projet Census - API",
    description="API pour le dashboard Census",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Autoriser tous les ports localhost pour le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://localhost:\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "processed")
PARQUET_FILE = os.path.join(DATA_DIR, "census_processed_latest.parquet")

# ----- Models -----
class TrendItem(BaseModel):
    State: str
    population_sex: int

class EducationItem(BaseModel):
    EducationLevel: str
    EmploymentRate: float

class HousingItem(BaseModel):
    State: str
    Income: float
    HousingCost: float

class RiskItem(BaseModel):
    State: str
    RiskScore: float

class AnomalyItem(BaseModel):
    State: str
    anomaly: float

class CountyItem(BaseModel):
    County: str
    population_sex: int
    Income: float
    HousingCost: float
    RiskScore: float
    EducationLevel: Optional[str] = None

# ----- Routes -----
@app.get("/ping", tags=["health"])
def ping():
    return {"message": "pong"}

@app.get("/processing/trends", response_model=List[TrendItem], tags=["processing"])
def trends():
    if not os.path.exists(PARQUET_FILE):
        raise HTTPException(status_code=500, detail="Parquet file not found on server.")
    df = pd.read_parquet(PARQUET_FILE)
    if "State" not in df.columns or "population_sex" not in df.columns:
        raise HTTPException(status_code=400, detail="Columns missing")
    df["population_sex"] = pd.to_numeric(df["population_sex"], errors="coerce").fillna(0)
    out = df.groupby("State", as_index=False)["population_sex"].sum()
    return out.to_dict(orient="records")

@app.get("/processing/education_employment", response_model=List[EducationItem], tags=["processing"])
def education_employment():
    if not os.path.exists(PARQUET_FILE):
        raise HTTPException(status_code=500, detail="Parquet file not found on server.")
    df = pd.read_parquet(PARQUET_FILE)
    if "EducationLevel" not in df.columns or "EmploymentRate" not in df.columns:
        raise HTTPException(status_code=400, detail="Columns missing")
    df["EmploymentRate"] = pd.to_numeric(df["EmploymentRate"], errors="coerce").fillna(0)
    out = df.groupby("EducationLevel", as_index=False)["EmploymentRate"].mean()
    return out.to_dict(orient="records")

@app.get("/processing/housing_affordability", response_model=List[HousingItem], tags=["processing"])
def housing_affordability():
    if not os.path.exists(PARQUET_FILE):
        raise HTTPException(status_code=500, detail="Parquet file not found on server.")
    df = pd.read_parquet(PARQUET_FILE)
    for col in ["Income", "HousingCost"]:
        if col not in df.columns:
            raise HTTPException(status_code=400, detail=f"{col} column missing")
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    out = df.groupby("State", as_index=False)[["Income", "HousingCost"]].mean()
    return out.to_dict(orient="records")

@app.get("/processing/time_risk", response_model=List[RiskItem], tags=["processing"])
def time_risk():
    if not os.path.exists(PARQUET_FILE):
        raise HTTPException(status_code=500, detail="Parquet file not found on server.")
    df = pd.read_parquet(PARQUET_FILE)
    if "State" not in df.columns or "RiskScore" not in df.columns:
        raise HTTPException(status_code=400, detail="Columns missing")
    df["RiskScore"] = pd.to_numeric(df["RiskScore"], errors="coerce").fillna(0)
    out = df.groupby("State", as_index=False)["RiskScore"].mean()
    return out.to_dict(orient="records")

@app.get("/processing/anomalies", response_model=List[AnomalyItem], tags=["processing"])
def anomalies():
    if not os.path.exists(PARQUET_FILE):
        raise HTTPException(status_code=500, detail="Parquet file not found on server.")
    df = pd.read_parquet(PARQUET_FILE)
    if "State" not in df.columns or "population_sex" not in df.columns or "expected_population" not in df.columns:
        raise HTTPException(status_code=400, detail="Columns missing")
    # Conversion en numérique pour éviter les erreurs
    df["population_sex"] = pd.to_numeric(df["population_sex"], errors="coerce").fillna(0)
    df["expected_population"] = pd.to_numeric(df["expected_population"], errors="coerce").fillna(0)
    df["anomaly"] = df["population_sex"] - df["expected_population"]
    out = df.groupby("State", as_index=False)["anomaly"].sum()
    return out.to_dict(orient="records")


@app.get("/processing/state/{state}", response_model=List[CountyItem], tags=["processing"])
def state_details(state: str, top: int = 0):
    """Return aggregated metrics per County for a given State. Optional `top` limits number of counties by population."""
    if not os.path.exists(PARQUET_FILE):
        raise HTTPException(status_code=500, detail="Parquet file not found on server.")
    df = pd.read_parquet(PARQUET_FILE)
    if "State" not in df.columns:
        raise HTTPException(status_code=400, detail="State column missing")

    # filter state-insensitive
    mask = df["State"].astype(str).str.strip().str.lower() == state.strip().lower()
    sdf = df[mask]
    if sdf.empty:
        raise HTTPException(status_code=404, detail="No data for state")

    # ensure numeric
    for col in ["population_sex", "Income", "HousingCost", "RiskScore"]:
        if col in sdf.columns:
            sdf[col] = pd.to_numeric(sdf[col], errors="coerce").fillna(0)
        else:
            # create column of zeros if missing
            sdf[col] = 0

    if "County" in sdf.columns:
        def mode_or_none(s):
            try:
                m = s.mode()
                return None if m.empty else str(m.iat[0])
            except Exception:
                return None

        grp = sdf.groupby("County", as_index=False).agg({
            "population_sex": "sum",
            "Income": "mean",
            "HousingCost": "mean",
            "RiskScore": "mean",
            "EducationLevel": lambda x: mode_or_none(x.astype(str))
        })
        # sort by population descending
        grp = grp.sort_values(by="population_sex", ascending=False)
        if top and top > 0:
            grp = grp.head(top)
        # ensure types
        grp["population_sex"] = grp["population_sex"].astype(int)
        result = grp.to_dict(orient="records")
        # rename County to ensure key exists
        for r in result:
            if "County" not in r and "county" in r:
                r["County"] = r.pop("county")
        return result
    else:
        # No county column: return aggregated single-item for the state
        total = {
            "County": state,
            "population_sex": int(sdf["population_sex"].sum()) if "population_sex" in sdf.columns else 0,
            "Income": float(sdf["Income"].mean()) if "Income" in sdf.columns else 0.0,
            "HousingCost": float(sdf["HousingCost"].mean()) if "HousingCost" in sdf.columns else 0.0,
            "RiskScore": float(sdf["RiskScore"].mean()) if "RiskScore" in sdf.columns else 0.0,
            "EducationLevel": None
        }
        return [total]


@app.get("/processing/counties", response_model=List[CountyItem], tags=["processing"])
def all_counties(top: int = 0):
    """Return aggregated metrics for all counties across all states. Optional `top` limits total number by population."""
    if not os.path.exists(PARQUET_FILE):
        raise HTTPException(status_code=500, detail="Parquet file not found on server.")
    df = pd.read_parquet(PARQUET_FILE)
    if "County" not in df.columns:
        raise HTTPException(status_code=400, detail="County column missing")

    for col in ["population_sex", "Income", "HousingCost", "RiskScore"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        else:
            df[col] = 0

    def mode_or_none(s):
        try:
            m = s.mode()
            return None if m.empty else str(m.iat[0])
        except Exception:
            return None

    grp = df.groupby(["State", "County"], as_index=False).agg({
        "population_sex": "sum",
        "Income": "mean",
        "HousingCost": "mean",
        "RiskScore": "mean",
        "EducationLevel": lambda x: mode_or_none(x.astype(str))
    })
    grp = grp.sort_values(by="population_sex", ascending=False)
    if top and top > 0:
        grp = grp.head(top)
    # ensure types
    grp["population_sex"] = grp["population_sex"].astype(int)
    # rename columns to the expected output
    grp = grp.rename(columns={"County": "County", "State": "State"})
    return grp.to_dict(orient="records")

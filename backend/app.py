from fastapi import FastAPI, HTTPException
import pandas as pd
from pathlib import Path
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
DATA = Path(__file__).parent.parent / "data/processed"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

def read_csv(name):
    try:
        return pd.read_csv(DATA / name).to_dict(orient="records")
    except:
        raise HTTPException(status_code=404, detail="File not found")

@app.get("/api/revenue")
def revenue():
    return read_csv("monthly_revenue.csv")

@app.get("/api/top-customers")
def customers():
    return read_csv("top_customers.csv")

@app.get("/api/categories")
def categories():
    return read_csv("category_performance.csv")

@app.get("/api/regions")
def regions():
    return read_csv("regional_analysis.csv")

@app.get("/health")
def health():
    return {"status": "ok"}
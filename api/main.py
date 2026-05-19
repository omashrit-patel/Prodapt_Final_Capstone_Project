from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import pandas as pd
from typing import List, Optional
import os
import sys

# Add parent directory to sys.path to allow importing from ml module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = FastAPI(title="Telecom Network Intelligence API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection
DB_PATH = 'C:/Users/Admin/Desktop/Capstone/warehouse/telecom.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Models
class HourlyDistribution(BaseModel):
    hour: int
    calls: int
    sms: int
    internet_mb: float

class Trend(BaseModel):
    date: str
    total_usage: float

class RegionUsageResponse(BaseModel):
    region: str
    hourly_distribution: List[HourlyDistribution]
    trend: List[Trend]

class SummaryResponse(BaseModel):
    total_calls: int
    total_sms: int
    total_internet_mb: float
    peak_hour: int
    busiest_region: str

class PeakHour(BaseModel):
    hour: int
    total_usage: float

class PeakRegion(BaseModel):
    region: str
    total_usage: float

class PeakResponse(BaseModel):
    top_hours: List[PeakHour]
    top_regions: List[PeakRegion]

class FeaturesResponse(BaseModel):
    region: str
    avg_usage: float
    growth_rate: float
    variability: float
    peak_ratio: float

class PredictionRequest(BaseModel):
    region: str
    avg_usage: float
    growth_rate: float
    variability: float

class PredictionResponse(BaseModel):
    congestion_risk: str
    anomaly_flag: bool
    score: float

# Routes
@app.get("/usage/summary", response_model=SummaryResponse)
def get_summary():
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        
        # Totals
        cur.execute("SELECT SUM(call_count), SUM(sms_count), SUM(internet_mb) FROM fact_usage")
        totals = cur.fetchone()
        
        total_calls = totals[0] or 0 if totals else 0
        total_sms = totals[1] or 0 if totals else 0
        total_internet_mb = totals[2] or 0.0 if totals else 0.0
        
        # Peak Hour
        cur.execute("""
            SELECT t.hour, SUM(f.call_count + f.sms_count + f.internet_mb) as total_usage
            FROM fact_usage f JOIN dim_time t ON f.time_id = t.time_id
            GROUP BY t.hour ORDER BY total_usage DESC LIMIT 1
        """)
        peak_hour_row = cur.fetchone()
        peak_hour = peak_hour_row[0] if peak_hour_row else 0
        
        # Busiest Region
        cur.execute("""
            SELECT r.region_name, SUM(f.call_count + f.sms_count + f.internet_mb) as total_usage
            FROM fact_usage f JOIN dim_region r ON f.region_id = r.region_id
            GROUP BY r.region_name ORDER BY total_usage DESC LIMIT 1
        """)
        busiest_region_row = cur.fetchone()
        busiest_region = busiest_region_row[0] if busiest_region_row else "Unknown"
        
        return SummaryResponse(
            total_calls=total_calls,
            total_sms=total_sms,
            total_internet_mb=total_internet_mb,
            peak_hour=peak_hour,
            busiest_region=busiest_region
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/usage/region/{region}", response_model=RegionUsageResponse)
def get_region_usage(region: str):
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        
        # Check if region exists
        cur.execute("SELECT region_id FROM dim_region WHERE region_name = ?", (region,))
        res = cur.fetchone()
        if not res:
            raise HTTPException(status_code=404, detail="Region not found")
            
        region_id = res[0]
        
        # Hourly distribution
        cur.execute("""
            SELECT t.hour, SUM(f.call_count) as calls, SUM(f.sms_count) as sms, SUM(f.internet_mb) as internet_mb
            FROM fact_usage f JOIN dim_time t ON f.time_id = t.time_id
            WHERE f.region_id = ?
            GROUP BY t.hour ORDER BY t.hour
        """, (region_id,))
        hourly = [{"hour": row[0], "calls": row[1] or 0, "sms": row[2] or 0, "internet_mb": row[3] or 0.0} for row in cur.fetchall()]
        
        # Trend
        cur.execute("""
            SELECT t.date, SUM(f.call_count + f.sms_count + f.internet_mb) as total_usage
            FROM fact_usage f JOIN dim_time t ON f.time_id = t.time_id
            WHERE f.region_id = ?
            GROUP BY t.date ORDER BY t.date
        """, (region_id,))
        trend = [{"date": row[0], "total_usage": row[1] or 0.0} for row in cur.fetchall()]
        
        return RegionUsageResponse(region=region, hourly_distribution=hourly, trend=trend)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/usage/peak", response_model=PeakResponse)
def get_peak_traffic():
    conn = get_db_connection()
    try:
        cur = conn.cursor()
        
        cur.execute("""
            SELECT t.hour, SUM(f.call_count + f.sms_count + f.internet_mb) as total_usage
            FROM fact_usage f JOIN dim_time t ON f.time_id = t.time_id
            GROUP BY t.hour ORDER BY total_usage DESC LIMIT 5
        """)
        top_hours = [{"hour": row[0], "total_usage": row[1]} for row in cur.fetchall()]
        
        cur.execute("""
            SELECT r.region_name, SUM(f.call_count + f.sms_count + f.internet_mb) as total_usage
            FROM fact_usage f JOIN dim_region r ON f.region_id = r.region_id
            GROUP BY r.region_name ORDER BY total_usage DESC LIMIT 5
        """)
        top_regions = [{"region": row[0], "total_usage": row[1]} for row in cur.fetchall()]
        
        return PeakResponse(top_hours=top_hours, top_regions=top_regions)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/usage/features/{region}", response_model=FeaturesResponse)
def get_features(region: str):
    # This queries the warehouse to compute ML features for the region
    conn = get_db_connection()
    try:
        # Load logic from ml.feature_engineering or similar.
        # For simplicity, we implement it inline here.
        query = """
            SELECT t.hour, t.date, SUM(f.call_count + f.sms_count + f.internet_mb) as total_usage
            FROM fact_usage f 
            JOIN dim_region r ON f.region_id = r.region_id
            JOIN dim_time t ON f.time_id = t.time_id
            WHERE r.region_name = ?
            GROUP BY t.date, t.hour
        """
        df = pd.read_sql_query(query, conn, params=(region,))
        if df.empty:
            raise HTTPException(status_code=404, detail="Region not found or no data")
            
        avg_usage = float(df['total_usage'].mean())
        variability = float(df['total_usage'].std())
        
        # Growth rate (last day vs first day daily sum)
        daily = df.groupby('date')['total_usage'].sum().sort_index()
        if len(daily) > 1:
            growth_rate = float((daily.iloc[-1] - daily.iloc[0]) / daily.iloc[0])
        else:
            growth_rate = 0.0
            
        # Peak ratio
        hourly_avg = df.groupby('hour')['total_usage'].mean()
        peak_ratio = float(hourly_avg.max() / avg_usage) if avg_usage > 0 else 0.0
        
        return FeaturesResponse(
            region=region,
            avg_usage=avg_usage,
            growth_rate=growth_rate,
            variability=variability,
            peak_ratio=peak_ratio
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.post("/predict-usage-risk", response_model=PredictionResponse)
def predict_risk(request: PredictionRequest):
    # Stub implementation. Will be replaced in Phase 6.
    try:
        from ml.predict import predict_usage_risk
        # Call actual ML model
        # Use dict() for pydantic v1 or model_dump() for pydantic v2
        request_data = getattr(request, "model_dump", request.dict)()
        result = predict_usage_risk(request_data)
        return PredictionResponse(**result)
    except Exception as e:
        # Fallback stub if ml is not ready or fails
        print(f"Prediction error: {e}")
        return PredictionResponse(
            congestion_risk="HIGH" if request.avg_usage > 1000 else "LOW",
            anomaly_flag=request.variability > 500,
            score=0.85
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

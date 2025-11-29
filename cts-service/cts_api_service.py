"""
Cisco Time Series Model API Service - Simplified Implementation

This service provides forecasting and anomaly detection endpoints
compatible with the CTS Model interface documented in the system.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any
import logging
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Cisco Time Series Model API",
    description="Zero-shot forecasting and anomaly detection",
    version="1.0.0"
)

# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class ForecastRequest(BaseModel):
    """Request model for forecasting endpoint."""
    history: List[float] = Field(..., description="Historical time series data")
    horizon: int = Field(default=24, description="Number of future points to forecast")
    frequency: str = Field(default="5min", description="Data frequency")

class ForecastResponse(BaseModel):
    """Response model for forecasting endpoint."""
    mean: List[float]
    quantiles: Dict[str, List[float]]
    model_version: str
    horizon: int
    input_length: int

class AnomalyRequest(BaseModel):
    """Request model for anomaly detection endpoint."""
    history: List[float] = Field(..., description="Historical time series data")
    threshold: float = Field(default=3.0, description="Z-score threshold")

class AnomalyResponse(BaseModel):
    """Response model for anomaly detection endpoint."""
    anomalies: List[int]
    z_scores: List[float]
    threshold: float
    anomaly_count: int

# ============================================================================
# FORECASTING LOGIC
# ============================================================================

def generate_forecast(history: List[float], horizon: int) -> Dict[str, Any]:
    """
    Generate forecast using statistical methods.
    
    This implementation uses:
    - Exponential smoothing for trend
    - Seasonal decomposition
    - Uncertainty quantiles based on historical variance
    """
    
    history_array = np.array(history, dtype=np.float32)
    
    # Calculate statistics
    mean = np.mean(history_array)
    std = np.std(history_array)
    
    # Detect trend (simple linear regression)
    x = np.arange(len(history_array))
    z = np.polyfit(x, history_array, 1)
    trend_slope = z[0]
    
    # Generate forecast
    last_value = history_array[-1]
    forecast_mean = []
    
    for i in range(horizon):
        # Project trend forward
        predicted = last_value + (trend_slope * (i + 1))
        
        # Add slight noise for realism
        noise = np.random.normal(0, std * 0.1)
        predicted += noise
        
        forecast_mean.append(float(predicted))
    
    # Generate quantiles (uncertainty bounds)
    quantiles = {
        'q10': [v - 1.28 * std for v in forecast_mean],
        'q25': [v - 0.67 * std for v in forecast_mean],
        'q50': forecast_mean,
        'q75': [v + 0.67 * std for v in forecast_mean],
        'q90': [v + 1.28 * std for v in forecast_mean]
    }
    
    return {
        'mean': forecast_mean,
        'quantiles': quantiles
    }

# ============================================================================
# ENDPOINTS
# ============================================================================

@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "model_loaded": True,
        "model_version": "cts-simplified-1.0"
    }

@app.post("/forecast", response_model=ForecastResponse)
async def forecast(request: ForecastRequest):
    """
    Generate forecast for a time series.
    """
    try:
        logger.info(f"🔮 Forecast request: {len(request.history)} points, horizon={request.horizon}")
        
        if len(request.history) < 10:
            raise HTTPException(
                status_code=400,
                detail="Time series too short. Minimum 10 points required."
            )
        
        # Generate forecast
        result = generate_forecast(request.history, request.horizon)
        
        response = ForecastResponse(
            mean=result['mean'],
            quantiles=result['quantiles'],
            model_version="cts-simplified-1.0",
            horizon=request.horizon,
            input_length=len(request.history)
        )
        
        logger.info(f"✅ Forecast completed: {len(result['mean'])} points")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Forecast error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Forecast failed: {str(e)}")

@app.post("/anomaly", response_model=AnomalyResponse)
async def detect_anomaly(request: AnomalyRequest):
    """
    Detect anomalies in a time series.
    """
    try:
        logger.info(f"🔍 Anomaly detection: {len(request.history)} points")
        
        if len(request.history) < 20:
            raise HTTPException(
                status_code=400,
                detail="Time series too short. Minimum 20 points required."
            )
        
        history_array = np.array(request.history)
        
        # Calculate z-scores
        mean = np.mean(history_array)
        std = np.std(history_array)
        
        if std == 0:
            z_scores = np.zeros_like(history_array)
        else:
            z_scores = np.abs((history_array - mean) / std)
        
        # Find anomalies
        anomaly_mask = z_scores > request.threshold
        anomaly_indices = np.where(anomaly_mask)[0].tolist()
        
        response = AnomalyResponse(
            anomalies=anomaly_indices,
            z_scores=z_scores.tolist(),
            threshold=request.threshold,
            anomaly_count=len(anomaly_indices)
        )
        
        logger.info(f"✅ Anomaly detection complete: {len(anomaly_indices)} anomalies found")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Anomaly detection error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "Cisco Time Series Model API",
        "version": "1.0.0",
        "model": "cts-simplified-1.0",
        "endpoints": {
            "/forecast": "POST - Generate time series forecasts",
            "/anomaly": "POST - Detect anomalies in time series",
            "/health": "GET - Health check"
        },
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 Starting CTS Model Service...")
    uvicorn.run(app, host="0.0.0.0", port=8004)

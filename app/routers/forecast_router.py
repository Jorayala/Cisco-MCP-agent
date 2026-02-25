"""
Forecast Router - API Endpoints for Forecast History
=====================================================

Provides REST API endpoints to query forecast runs, anomaly detections,
and accuracy metrics stored in the SQLite database.

ENDPOINTS:
- GET /forecasts/ - List forecast runs with optional filters
- GET /forecasts/{forecast_id} - Get detailed forecast with time series data
- GET /forecasts/dashboard/stats - Get dashboard statistics
- GET /forecasts/accuracy/ - Get accuracy metrics
- GET /forecasts/anomalies/recent - Get recent anomaly detections
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy import func, and_
import logging

from services.forecast_persistence import (
    get_db,
    get_forecast_runs,
    get_forecast_run_by_id,
    get_dashboard_stats,
    get_accuracy_metrics,
    get_recent_anomalies
)
from models.forecast_models import ForecastRun

logger = logging.getLogger(__name__)

router = APIRouter()


# ============================================================================
# FORECAST RUNS ENDPOINTS
# ============================================================================

@router.get("/")
async def list_forecasts(
    resource_type: Optional[str] = Query(None, description="Filter by resource type (cpu, memory, health_score)"),
    limit: int = Query(50, ge=1, le=1000, description="Maximum number of results"),
    db: Session = Depends(get_db)
):
    """
    List forecast runs with optional filtering.
    
    **Parameters:**
    - `resource_type`: Filter by resource type (cpu, memory, health_score)
    - `limit`: Maximum number of results (1-1000, default: 50)
    
    **Returns:** List of forecast runs ordered by timestamp (newest first)
    """
    try:
        forecasts = await get_forecast_runs(
            db=db,
            resource_type=resource_type,
            limit=limit
        )
        
        # Convert SQLAlchemy objects to dict
        result = []
        for f in forecasts:
            result.append({
                "id": f.id,
                "resource_type": f.resource_type,
                "horizon_hours": f.horizon_hours,
                "current_value": f.current_value,
                "predicted_value": f.predicted_value,
                "slo_threshold": f.slo_threshold,
                "will_violate": f.will_violate,
                "time_to_violation_minutes": f.time_to_violation_minutes,
                "model_version": f.model_version,
                "is_mock": f.is_mock,
                "timestamp": f.timestamp.isoformat() if f.timestamp else None,
                "forecast_metadata": f.forecast_metadata
            })
        
        logger.info(f"Retrieved {len(result)} forecast runs (resource_type={resource_type}, limit={limit})")
        return result
        
    except Exception as e:
        logger.error(f"Error listing forecasts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving forecasts: {str(e)}")


@router.get("/{forecast_id}")
async def get_forecast_detail(
    forecast_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed forecast run including time series data.
    
    **Parameters:**
    - `forecast_id`: ID of the forecast run
    
    **Returns:** Forecast run with associated time series data points
    """
    try:
        forecast = await get_forecast_run_by_id(db, forecast_id)
        
        if not forecast:
            raise HTTPException(status_code=404, detail=f"Forecast {forecast_id} not found")
        
        # Build response with forecast data
        result = {
            "id": forecast.id,
            "resource_type": forecast.resource_type,
            "horizon_hours": forecast.horizon_hours,
            "current_value": forecast.current_value,
            "predicted_value": forecast.predicted_value,
            "slo_threshold": forecast.slo_threshold,
            "will_violate": forecast.will_violate,
            "time_to_violation_minutes": forecast.time_to_violation_minutes,
            "model_version": forecast.model_version,
            "is_mock": forecast.is_mock,
            "timestamp": forecast.timestamp.isoformat() if forecast.timestamp else None,
            "forecast_metadata": forecast.forecast_metadata,
            "time_series": []
        }
        
        # Add time series data if available
        if forecast.forecast_data:
            for data_point in forecast.forecast_data:
                result["time_series"].append({
                    "time_offset_minutes": data_point.time_offset_minutes,
                    "mean_value": data_point.mean_value,
                    "q10_value": data_point.q10_value,
                    "q25_value": data_point.q25_value,
                    "q50_value": data_point.q50_value,
                    "q75_value": data_point.q75_value,
                    "q90_value": data_point.q90_value
                })
        
        logger.info(f"Retrieved forecast {forecast_id} with {len(result['time_series'])} data points")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving forecast {forecast_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving forecast: {str(e)}")


# ============================================================================
# DASHBOARD STATISTICS ENDPOINT
# ============================================================================

@router.get("/dashboard/stats")
async def get_dashboard_summary_stats(db: Session = Depends(get_db)):
    """
    Get summary statistics for the forecast dashboard.
    
    **Returns:**
    - Total forecasts
    - Forecasts by resource type
    - Total SLO violations
    - Violations by resource type
    - Average accuracy (if available)
    - Last forecast timestamp
    """
    try:
        stats = await get_dashboard_stats(db)
        logger.info("Retrieved dashboard statistics")
        return stats
        
    except Exception as e:
        logger.error(f"Error retrieving dashboard stats: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving dashboard stats: {str(e)}")


# ============================================================================
# ACCURACY METRICS ENDPOINT
# ============================================================================

@router.get("/accuracy/")
async def get_model_accuracy_metrics(
    resource_type: Optional[str] = Query(None, description="Filter by resource type"),
    db: Session = Depends(get_db)
):
    """
    Get accuracy metrics for forecast models.
    
    **Parameters:**
    - `resource_type`: Optional filter by resource type
    
    **Returns:** List of accuracy metrics including MAE, RMSE, MAPE
    """
    try:
        metrics = await get_accuracy_metrics(db, resource_type=resource_type)
        
        result = []
        for m in metrics:
            result.append({
                "id": m.id,
                "forecast_run_id": m.forecast_run_id,
                "resource_type": m.resource_type,
                "mae": m.mae,
                "rmse": m.rmse,
                "mape": m.mape,
                "accuracy_percentage": m.accuracy_percentage,
                "calculation_time": m.calculation_time.isoformat() if m.calculation_time else None,
                "accuracy_metadata": m.accuracy_metadata
            })
        
        logger.info(f"Retrieved {len(result)} accuracy metrics")
        return result
        
    except Exception as e:
        logger.error(f"Error retrieving accuracy metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving accuracy metrics: {str(e)}")


# ============================================================================
# ANOMALY DETECTION ENDPOINT
# ============================================================================

@router.get("/anomalies/recent")
async def get_recent_anomaly_detections(
    hours: int = Query(24, ge=1, le=168, description="Hours to look back (1-168)"),
    db: Session = Depends(get_db)
):
    """
    Get recent anomaly detection runs.
    
    **Parameters:**
    - `hours`: Number of hours to look back (1-168, default: 24)
    
    **Returns:** List of recent anomaly detection runs with anomaly counts
    """
    try:
        anomalies = await get_recent_anomalies(db, hours=hours)
        
        result = []
        for a in anomalies:
            result.append({
                "id": a.id,
                "resource_type": a.resource_type,
                "detection_time": a.detection_time.isoformat() if a.detection_time else None,
                "total_anomalies": a.total_anomalies,
                "anomaly_threshold": a.anomaly_threshold,
                "model_version": a.model_version,
                "is_mock": a.is_mock,
                "detection_metadata": a.detection_metadata
            })
        
        logger.info(f"Retrieved {len(result)} anomaly detection runs from last {hours} hours")
        return result
        
    except Exception as e:
        logger.error(f"Error retrieving recent anomalies: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving anomalies: {str(e)}")


# ============================================================================
# HEALTH CHECK
# ============================================================================

@router.get("/health")
async def forecast_health():
    """Health check for forecast endpoints."""
    return {
        "status": "healthy",
        "service": "forecast-api",
        "endpoints": [
            "/forecasts/",
            "/forecasts/{forecast_id}",
            "/forecasts/dashboard/stats",
            "/forecasts/accuracy/",
            "/forecasts/anomalies/recent"
        ]
    }


"""
Forecast Persistence Service

Handles database operations for forecast storage and retrieval.
"""

import logging
from sqlalchemy import create_engine, func, and_
from sqlalchemy.orm import sessionmaker, Session
from models.forecast_models import Base, ForecastRun, ForecastData
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = "sqlite:///./forecasts.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize the database"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise


def get_db() -> Session:
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def save_forecast(
    resource_type: str,
    horizon_hours: int,
    current_value: float,
    predicted_value: float,
    mean_forecast: list,
    quantiles: Dict[str, list],
    slo_threshold: float,
    will_violate: bool,
    time_to_violation_minutes: Optional[int],
    model_version: str,
    is_mock: bool,
    raw_response: str
) -> int:
    """
    Save a forecast run to the database
    
    Returns:
        ID of the created forecast run
    """
    try:
        db = SessionLocal()
        
        # Create forecast run
        forecast_run = ForecastRun(
            resource_type=resource_type,
            horizon_hours=horizon_hours,
            current_value=current_value,
            predicted_value=predicted_value,
            slo_threshold=slo_threshold,
            will_violate=will_violate,
            time_to_violation_minutes=time_to_violation_minutes,
            model_version=model_version,
            is_mock=is_mock,
            raw_response=raw_response
        )
        
        db.add(forecast_run)
        db.flush()  # Get the ID
        
        # Create forecast data points
        resolution_minutes = 5  # Assuming 5-minute resolution
        for i, mean_val in enumerate(mean_forecast):
            forecast_data = ForecastData(
                forecast_run_id=forecast_run.id,
                time_offset_minutes=i * resolution_minutes,
                mean_value=float(mean_val),
                q10_value=float(quantiles.get('q10', [])[i]) if 'q10' in quantiles and i < len(quantiles['q10']) else None,
                q25_value=float(quantiles.get('q25', [])[i]) if 'q25' in quantiles and i < len(quantiles['q25']) else None,
                q50_value=float(quantiles.get('q50', [])[i]) if 'q50' in quantiles and i < len(quantiles['q50']) else None,
                q75_value=float(quantiles.get('q75', [])[i]) if 'q75' in quantiles and i < len(quantiles['q75']) else None,
                q90_value=float(quantiles.get('q90', [])[i]) if 'q90' in quantiles and i < len(quantiles['q90']) else None
            )
            db.add(forecast_data)
        
        db.commit()
        forecast_id = forecast_run.id
        
        logger.info(f"✅ Forecast saved to database: ID={forecast_id}")
        
        db.close()
        return forecast_id
        
    except Exception as e:
        logger.error(f"Error saving forecast to database: {str(e)}")
        if db:
            db.rollback()
            db.close()
        raise


async def get_forecast_runs(
    db: Session,
    resource_type: Optional[str] = None,
    limit: int = 50
) -> List[ForecastRun]:
    """
    Get forecast runs with optional filtering
    
    Args:
        db: Database session
        resource_type: Optional filter by resource type
        limit: Maximum number of results
    
    Returns:
        List of ForecastRun objects
    """
    try:
        query = db.query(ForecastRun)
        
        if resource_type:
            query = query.filter(ForecastRun.resource_type == resource_type)
        
        forecasts = query.order_by(ForecastRun.timestamp.desc()).limit(limit).all()
        logger.info(f"Retrieved {len(forecasts)} forecast runs")
        return forecasts
        
    except Exception as e:
        logger.error(f"Error retrieving forecast runs: {str(e)}")
        raise


async def get_forecast_run_by_id(db: Session, forecast_id: int) -> Optional[ForecastRun]:
    """
    Get a specific forecast run by ID
    
    Args:
        db: Database session
        forecast_id: ID of the forecast run
    
    Returns:
        ForecastRun object or None if not found
    """
    try:
        forecast = db.query(ForecastRun).filter(ForecastRun.id == forecast_id).first()
        
        if forecast:
            logger.info(f"Retrieved forecast run {forecast_id}")
        else:
            logger.warning(f"Forecast run {forecast_id} not found")
        
        return forecast
        
    except Exception as e:
        logger.error(f"Error retrieving forecast run {forecast_id}: {str(e)}")
        raise


async def get_dashboard_stats(db: Session) -> Dict[str, Any]:
    """
    Get dashboard statistics
    
    Returns:
        Dictionary with dashboard statistics
    """
    try:
        # Total forecasts
        total_forecasts = db.query(func.count(ForecastRun.id)).scalar()
        
        # Forecasts by resource type
        forecasts_by_resource = {}
        resource_counts = db.query(
            ForecastRun.resource_type,
            func.count(ForecastRun.id)
        ).group_by(ForecastRun.resource_type).all()
        
        for resource_type, count in resource_counts:
            forecasts_by_resource[resource_type] = count
        
        # SLO violations
        total_violations = db.query(func.count(ForecastRun.id)).filter(
            ForecastRun.will_violate == True
        ).scalar()
        
        violations_by_resource = {}
        violation_counts = db.query(
            ForecastRun.resource_type,
            func.count(ForecastRun.id)
        ).filter(ForecastRun.will_violate == True).group_by(ForecastRun.resource_type).all()
        
        for resource_type, count in violation_counts:
            violations_by_resource[resource_type] = count
        
        # Last forecast time
        last_forecast = db.query(ForecastRun).order_by(ForecastRun.timestamp.desc()).first()
        last_forecast_time = last_forecast.timestamp if last_forecast else None
        
        stats = {
            "total_forecasts": total_forecasts or 0,
            "forecasts_by_resource": forecasts_by_resource,
            "total_slo_violations": total_violations or 0,
            "violations_by_resource": violations_by_resource,
            "last_forecast_time": last_forecast_time.isoformat() if last_forecast_time else None
        }
        
        logger.info("Retrieved dashboard statistics")
        return stats
        
    except Exception as e:
        logger.error(f"Error retrieving dashboard stats: {str(e)}")
        raise


async def get_accuracy_metrics(
    db: Session,
    resource_type: Optional[str] = None
) -> List:
    """
    Get accuracy metrics (placeholder - not implemented yet)
    
    Args:
        db: Database session
        resource_type: Optional filter by resource type
    
    Returns:
        List of accuracy metrics (empty for now)
    """
    # This would query an AccuracyMetrics table if it existed
    logger.info("Accuracy metrics not yet implemented")
    return []


async def get_recent_anomalies(
    db: Session,
    hours: int = 24
) -> List:
    """
    Get recent anomaly detections (placeholder - not implemented yet)
    
    Args:
        db: Database session
        hours: Number of hours to look back
    
    Returns:
        List of anomaly detections (empty for now)
    """
    # This would query an AnomalyDetectionRun table if it existed
    logger.info(f"Anomaly detection history not yet implemented (last {hours} hours)")
    return []


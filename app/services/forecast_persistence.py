"""
Forecast Persistence Service

Handles database operations for forecast storage and retrieval.
"""

import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from models.forecast_models import Base, ForecastRun, ForecastData
from typing import Dict, Any, Optional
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


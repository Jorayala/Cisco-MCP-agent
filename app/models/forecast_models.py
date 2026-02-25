"""
Forecast Persistence Models

SQLAlchemy models for storing forecast results, anomaly detections, and accuracy metrics.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.sql import func
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

Base = declarative_base()


# ===== SQLAlchemy ORM Models =====

class ForecastRun(Base):
    """Represents a single forecast execution"""
    __tablename__ = 'forecast_runs'
    
    id = Column(Integer, primary_key=True, index=True)
    resource_type = Column(String, index=True)  # 'cpu', 'memory', 'health_score'
    horizon_hours = Column(Integer)
    current_value = Column(Float)
    predicted_value = Column(Float)
    slo_threshold = Column(Float)
    will_violate = Column(Boolean)
    time_to_violation_minutes = Column(Integer, nullable=True)
    model_version = Column(String)
    is_mock = Column(Boolean)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    raw_response = Column(Text)  # Store the full JSON response from CTS model
    
    # Metadata
    forecast_metadata = Column(Text, nullable=True)
    
    # Relationships
    forecast_data = relationship("ForecastData", back_populates="forecast_run", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ForecastRun(id={self.id}, resource_type='{self.resource_type}', predicted_value={self.predicted_value})>"


class ForecastData(Base):
    """Stores individual forecast data points"""
    __tablename__ = 'forecast_data'
    
    id = Column(Integer, primary_key=True, index=True)
    forecast_run_id = Column(Integer, ForeignKey('forecast_runs.id'))
    time_offset_minutes = Column(Integer)  # Minutes from forecast time
    mean_value = Column(Float)
    q10_value = Column(Float, nullable=True)
    q25_value = Column(Float, nullable=True)
    q50_value = Column(Float, nullable=True)
    q75_value = Column(Float, nullable=True)
    q90_value = Column(Float, nullable=True)
    
    # Relationships
    forecast_run = relationship("ForecastRun", back_populates="forecast_data")
    
    def __repr__(self):
        return f"<ForecastData(id={self.id}, time_offset={self.time_offset_minutes}, mean={self.mean_value})>"


class AuditLog(Base):
    """Audit log of every tool call executed by the agent"""
    __tablename__ = 'audit_log'

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, nullable=True, index=True)
    user_question = Column(Text)
    tool_name = Column(String, index=True)
    tool_args = Column(Text)           # JSON string
    result_preview = Column(Text)      # First 500 chars of tool output
    success = Column(Boolean, default=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    def __repr__(self):
        return f"<AuditLog(id={self.id}, tool='{self.tool_name}', session='{self.session_id}')>"


# ===== Pydantic Response Models (for API) =====

class ForecastDataResponse(BaseModel):
    """Response model for individual forecast data points"""
    time_offset_minutes: int
    mean_value: float
    q10_value: Optional[float]
    q25_value: Optional[float]
    q50_value: Optional[float]
    q75_value: Optional[float]
    q90_value: Optional[float]
    
    class Config:
        from_attributes = True


class ForecastRunResponse(BaseModel):
    """Response model for forecast runs"""
    id: int
    resource_type: str
    horizon_hours: int
    current_value: float
    predicted_value: float
    slo_threshold: float
    will_violate: bool
    time_to_violation_minutes: Optional[int]
    model_version: str
    is_mock: bool
    timestamp: datetime
    forecast_data: Optional[List[ForecastDataResponse]] = None
    
    class Config:
        from_attributes = True


class DashboardStats(BaseModel):
    """Dashboard summary statistics"""
    total_forecasts: int
    recent_violations: int
    avg_prediction_accuracy: Optional[float]
    last_forecast_time: Optional[datetime]








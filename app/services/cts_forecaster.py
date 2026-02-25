"""
CTS Forecaster Client

This module provides a client interface to interact with the CTS Model Service.
It abstracts the HTTP communication with the cts-service container.
"""

import httpx
import logging
from typing import List, Dict, Any
import os

logger = logging.getLogger(__name__)

# CTS Service Configuration
CTS_SERVICE_URL = os.getenv("CTS_SERVICE_URL", "http://cts-service:8004")


class CTSForecaster:
    """Client for the Cisco Time Series Model Service"""
    
    def __init__(self, base_url: str = CTS_SERVICE_URL):
        self.base_url = base_url
        logger.info(f"Initialized CTS Forecaster client: {self.base_url}")
    
    async def forecast(
        self,
        history: List[float],
        horizon: int = 24,
        frequency: str = "5min"
    ) -> Dict[str, Any]:
        """
        Generate forecast using the CTS Model
        
        Args:
            history: Historical time series data (at least 96 points)
            horizon: Number of future points to forecast
            frequency: Data frequency ('1min', '5min', etc.)
        
        Returns:
            Dictionary containing:
                - mean: List of forecasted values
                - quantiles: Dictionary of quantile forecasts
                - model_version: Version of the CTS model used
                - horizon: Forecast horizon used
                - input_length: Length of input history
        """
        try:
            logger.info(f"Requesting forecast: history_len={len(history)}, horizon={horizon}")
            
            payload = {
                "history": history,
                "horizon": horizon,
                "frequency": frequency
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/forecast",
                    json=payload
                )
                
                if response.status_code != 200:
                    error_msg = f"CTS Service error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    raise ValueError(error_msg)
                
                result = response.json()
                logger.info(f"✅ Forecast received: {len(result['mean'])} points")
                return result
                
        except httpx.ConnectError as e:
            logger.error(f"Failed to connect to CTS Service at {self.base_url}: {str(e)}")
            raise ValueError(f"CTS Service unavailable: {str(e)}")
        except Exception as e:
            logger.error(f"Error during forecast: {str(e)}")
            raise
    
    async def detect_anomalies(
        self,
        history: List[float],
        threshold: float = 3.0
    ) -> Dict[str, Any]:
        """
        Detect anomalies in time series data
        
        Args:
            history: Historical time series data
            threshold: Z-score threshold for anomaly detection
        
        Returns:
            Dictionary containing:
                - anomalies: List of anomaly indices
                - z_scores: List of z-scores for each point
                - threshold: Threshold used
                - anomaly_count: Number of anomalies detected
        """
        try:
            logger.info(f"Requesting anomaly detection: history_len={len(history)}, threshold={threshold}")
            
            payload = {
                "history": history,
                "threshold": threshold
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/anomaly",
                    json=payload
                )
                
                if response.status_code != 200:
                    error_msg = f"CTS Service error: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    raise ValueError(error_msg)
                
                result = response.json()
                logger.info(f"✅ Anomaly detection complete: {result['anomaly_count']} anomalies")
                return result
                
        except httpx.ConnectError as e:
            logger.error(f"Failed to connect to CTS Service at {self.base_url}: {str(e)}")
            raise ValueError(f"CTS Service unavailable: {str(e)}")
        except Exception as e:
            logger.error(f"Error during anomaly detection: {str(e)}")
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check if the CTS Service is healthy
        
        Returns:
            Dictionary with service status
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/health")
                
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"status": "unhealthy", "error": response.text}
                    
        except Exception as e:
            logger.error(f"CTS Service health check failed: {str(e)}")
            return {"status": "unreachable", "error": str(e)}


# Singleton instance
_forecaster_instance = None


def get_forecaster() -> CTSForecaster:
    """Get or create the CTSForecaster singleton instance"""
    global _forecaster_instance
    if _forecaster_instance is None:
        _forecaster_instance = CTSForecaster()
    return _forecaster_instance








# 📘 Documentación Técnica: Cisco MCP Agent APP - Parte 2

## Continuación: Sistema de Predicción CTS Model

---

## 4.5 Código: CTS Model Service (Microservicio PyTorch)

### Archivo: `cts-service/cts_api_service.py`

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import numpy as np
import logging
import torch

# Import CTS Model components
from modeling import CiscoTsmMR, TimesFmHparams, TimesFmCheckpoint

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Cisco Time Series Model API",
    description="Zero-shot forecasting and anomaly detection",
    version="1.0.0"
)

# Global model variable (loaded once at startup)
cts_model = None

# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class ForecastRequest(BaseModel):
    """Request model for forecasting endpoint."""
    time_series: List[float]
    horizon_minutes: int = 120
    
    class Config:
        schema_extra = {
            "example": {
                "time_series": [65.2, 67.1, 68.5, 70.2, 71.8],
                "horizon_minutes": 120
            }
        }

class ForecastResponse(BaseModel):
    """Response model for forecasting endpoint."""
    mean: List[float]
    quantiles: Dict[str, List[float]]
    metadata: Dict[str, any]

class AnomalyRequest(BaseModel):
    """Request model for anomaly detection endpoint."""
    time_series: List[float]
    
    class Config:
        schema_extra = {
            "example": {
                "time_series": [65, 66, 67, 95, 68, 67]  # 95 is anomaly
            }
        }

class AnomalyResponse(BaseModel):
    """Response model for anomaly detection endpoint."""
    anomalies: List[int]  # Indices of anomalous points
    scores: List[float]   # Anomaly scores (higher = more anomalous)
    threshold: float      # Threshold used for detection

# ============================================================================
# MODEL LOADING
# ============================================================================

def load_cts_model():
    """
    Load Cisco Time Series Model from HuggingFace.
    
    This function:
    1. Defines model hyperparameters
    2. Downloads checkpoint from HuggingFace
    3. Initializes CiscoTsmMR model
    4. Loads weights
    
    The model is cached globally and loaded only once at startup.
    """
    global cts_model
    
    if cts_model is not None:
        logger.info("✅ CTS Model already loaded")
        return cts_model
    
    try:
        logger.info("🔄 Loading Cisco Time Series Model...")
        
        # 1. Define hyperparameters
        hparams = TimesFmHparams(
            num_layers=50,                  # 50 transformer layers
            model_dims=1024,                # Model dimension
            backend="cpu",                  # Use CPU (or "gpu" if CUDA available)
            per_core_batch_size=16,
            horizon_len=128,                # Max horizon length
            context_len=512,                # Context window size
            use_positional_embedding=False  # Use learned positional embeddings
        )
        
        logger.info(f"📋 Model config: {hparams.num_layers} layers, {hparams.model_dims} dims")
        
        # 2. Load checkpoint from HuggingFace
        checkpoint = TimesFmCheckpoint(
            huggingface_repo_id="cisco-ai/cisco-time-series-model-1.0-preview"
        )
        
        logger.info("📥 Downloading checkpoint from HuggingFace...")
        
        # 3. Initialize model
        cts_model = CiscoTsmMR(
            hparams=hparams,
            checkpoint=checkpoint,
            use_resolution_embeddings=True,  # Enable multiresolution
            use_special_token=True           # Use special tokens
        )
        
        logger.info("✅ CTS Model loaded successfully")
        logger.info(f"📊 Model parameters: {sum(p.numel() for p in cts_model.parameters() if p.requires_grad):,}")
        
        return cts_model
        
    except Exception as e:
        logger.error(f"❌ Failed to load CTS Model: {e}")
        raise

# ============================================================================
# STARTUP EVENT
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Load model on application startup."""
    logger.info("🚀 Starting CTS Model Service...")
    load_cts_model()
    logger.info("✅ Service ready")

# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/health")
async def health():
    """Health check endpoint."""
    model_loaded = cts_model is not None
    return {
        "status": "healthy" if model_loaded else "initializing",
        "model_loaded": model_loaded,
        "model_version": "cisco-tsm-1.0"
    }

# ============================================================================
# FORECASTING ENDPOINT
# ============================================================================

@app.post("/forecast", response_model=ForecastResponse)
async def forecast(request: ForecastRequest):
    """
    Generate forecast for a time series.
    
    This endpoint performs zero-shot forecasting using the Cisco Time Series Model.
    
    Process:
    1. Validate and prepare input
    2. Pad input if necessary (model requires min 512 points)
    3. Run multiresolution encoding
    4. Execute 50-layer transformer
    5. Generate forecasts with quantiles
    
    Args:
        request: ForecastRequest with time_series and horizon_minutes
    
    Returns:
        ForecastResponse with mean forecast and quantiles
    
    Example:
        POST /forecast
        {
            "time_series": [65.2, 67.1, ..., 71.8],  # 1440 points (24h)
            "horizon_minutes": 120                     # 2 hours
        }
        
        Response:
        {
            "mean": [72.1, 72.3, ..., 75.1],          # 120 points
            "quantiles": {
                "0.1": [68.0, 68.2, ..., 70.5],
                "0.5": [72.1, 72.3, ..., 75.1],
                "0.9": [76.2, 76.4, ..., 79.7]
            },
            "metadata": {...}
        }
    """
    
    try:
        logger.info(f"🔮 Forecast request: {len(request.time_series)} points, horizon={request.horizon_minutes}m")
        
        # ====================================================================
        # STEP 1: VALIDATE INPUT
        # ====================================================================
        
        if len(request.time_series) < 10:
            raise HTTPException(
                status_code=400,
                detail="Time series too short. Minimum 10 points required."
            )
        
        if request.horizon_minutes < 1 or request.horizon_minutes > 600:
            raise HTTPException(
                status_code=400,
                detail="Horizon must be between 1 and 600 minutes."
            )
        
        # ====================================================================
        # STEP 2: PREPARE INPUT
        # ====================================================================
        
        # Convert to numpy array
        input_array = np.array(request.time_series, dtype=np.float32)
        
        logger.info(f"📊 Input stats: mean={input_array.mean():.2f}, std={input_array.std():.2f}")
        logger.info(f"📊 Input range: [{input_array.min():.2f}, {input_array.max():.2f}]")
        
        # ====================================================================
        # STEP 3: PADDING (if necessary)
        # ====================================================================
        
        # CTS Model requires minimum 512 points for optimal performance
        required_length = cts_model.context_len  # Typically 512
        
        if len(input_array) < required_length:
            logger.warning(f"⚠️  Input too short ({len(input_array)} < {required_length}), padding...")
            
            # Pad by repeating the last value
            padding_needed = required_length - len(input_array)
            padded_array = np.pad(
                input_array,
                (padding_needed, 0),
                mode='edge'  # Repeat edge value
            )
            
            logger.info(f"✅ Padded to {len(padded_array)} points")
            input_array = padded_array
        
        # ====================================================================
        # STEP 4: MODEL INFERENCE
        # ====================================================================
        
        logger.info("🤖 Running CTS Model inference...")
        
        # The CTS Model internally:
        # 1. Splits input into high and low resolution
        # 2. Encodes both resolutions separately
        # 3. Fuses encodings
        # 4. Passes through 50-layer transformer
        # 5. Generates forecasts with quantiles
        
        with torch.no_grad():  # Disable gradient calculation (inference only)
            forecasts = cts_model.forecast(
                inputs=input_array,
                horizon_len=request.horizon_minutes,
                num_quantiles=5  # Generate 5 quantiles: 0.1, 0.25, 0.5, 0.75, 0.9
            )
        
        logger.info("✅ Inference complete")
        
        # ====================================================================
        # STEP 5: EXTRACT RESULTS
        # ====================================================================
        
        # forecasts is a list with one element (for single time series)
        forecast_result = forecasts[0]
        
        # Extract mean forecast
        mean_forecast = forecast_result['mean']
        
        # Extract quantiles
        quantiles_dict = {}
        for quantile, values in forecast_result.get('quantiles', {}).items():
            quantiles_dict[str(quantile)] = values.tolist()
        
        logger.info(f"📈 Forecast: {mean_forecast[0]:.2f} → {mean_forecast[-1]:.2f}")
        
        # ====================================================================
        # STEP 6: BUILD RESPONSE
        # ====================================================================
        
        response = ForecastResponse(
            mean=mean_forecast.tolist(),
            quantiles=quantiles_dict,
            metadata={
                "model_version": "cisco-tsm-1.0",
                "input_length": len(request.time_series),
                "padded_length": len(input_array),
                "horizon_minutes": request.horizon_minutes,
                "num_quantiles": len(quantiles_dict),
                "inference_device": "cpu"
            }
        )
        
        logger.info("✅ Forecast completed successfully")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Forecast error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Forecast failed: {str(e)}")

# ============================================================================
# ANOMALY DETECTION ENDPOINT
# ============================================================================

@app.post("/anomaly", response_model=AnomalyResponse)
async def detect_anomaly(request: AnomalyRequest):
    """
    Detect anomalies in a time series.
    
    This endpoint uses the CTS Model to identify unusual patterns.
    
    Anomaly detection method:
    1. Generate 1-step-ahead forecasts for each point
    2. Calculate residuals (actual - predicted)
    3. Compute z-scores of residuals
    4. Mark points with |z-score| > threshold as anomalies
    
    Args:
        request: AnomalyRequest with time_series
    
    Returns:
        AnomalyResponse with anomaly indices and scores
    """
    
    try:
        logger.info(f"🔍 Anomaly detection: {len(request.time_series)} points")
        
        # ====================================================================
        # STEP 1: VALIDATE INPUT
        # ====================================================================
        
        if len(request.time_series) < 20:
            raise HTTPException(
                status_code=400,
                detail="Time series too short for anomaly detection. Minimum 20 points."
            )
        
        # ====================================================================
        # STEP 2: PREPARE INPUT
        # ====================================================================
        
        input_array = np.array(request.time_series, dtype=np.float32)
        
        # ====================================================================
        # STEP 3: GENERATE FORECASTS (1-step-ahead)
        # ====================================================================
        
        logger.info("🤖 Generating 1-step-ahead forecasts...")
        
        # For each point i, use points [0:i] to predict point i+1
        predictions = []
        
        for i in range(20, len(input_array)):
            # Use window of last 20-512 points
            window_start = max(0, i - 512)
            window = input_array[window_start:i]
            
            # Pad if necessary
            if len(window) < 512:
                window = np.pad(window, (512 - len(window), 0), mode='edge')
            
            # Forecast 1 step ahead
            with torch.no_grad():
                forecast = cts_model.forecast(
                    inputs=window,
                    horizon_len=1
                )
            
            predictions.append(forecast[0]['mean'][0])
        
        predictions = np.array(predictions)
        actuals = input_array[20:]  # Skip first 20 points (no predictions)
        
        logger.info(f"✅ Generated {len(predictions)} predictions")
        
        # ====================================================================
        # STEP 4: CALCULATE RESIDUALS
        # ====================================================================
        
        residuals = actuals - predictions
        
        logger.info(f"📊 Residuals: mean={residuals.mean():.2f}, std={residuals.std():.2f}")
        
        # ====================================================================
        # STEP 5: COMPUTE Z-SCORES
        # ====================================================================
        
        # Z-score = (value - mean) / std
        mean_residual = residuals.mean()
        std_residual = residuals.std()
        
        if std_residual == 0:
            std_residual = 1e-6  # Avoid division by zero
        
        z_scores = (residuals - mean_residual) / std_residual
        
        # ====================================================================
        # STEP 6: DETECT ANOMALIES
        # ====================================================================
        
        # Threshold: |z-score| > 3.0 is considered anomalous
        threshold = 3.0
        
        anomaly_indices = []
        anomaly_scores = []
        
        for i, z_score in enumerate(z_scores):
            if abs(z_score) > threshold:
                # Adjust index (we skipped first 20 points)
                original_index = i + 20
                anomaly_indices.append(original_index)
                anomaly_scores.append(float(abs(z_score)))
        
        logger.info(f"🔍 Detected {len(anomaly_indices)} anomalies")
        
        # ====================================================================
        # STEP 7: BUILD RESPONSE
        # ====================================================================
        
        response = AnomalyResponse(
            anomalies=anomaly_indices,
            scores=anomaly_scores,
            threshold=threshold
        )
        
        logger.info("✅ Anomaly detection completed")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Anomaly detection error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")

# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "Cisco Time Series Model API",
        "version": "1.0.0",
        "model": "cisco-ai/cisco-time-series-model-1.0-preview",
        "endpoints": {
            "/forecast": "POST - Generate time series forecasts",
            "/anomaly": "POST - Detect anomalies in time series",
            "/health": "GET - Health check"
        },
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
```

---

## 4.6 Explicación Detallada: Cómo Funciona el CTS Model

### Arquitectura Multiresolution

```
Input Time Series: [65, 67, 68, 70, 72, 71, 73, ...] (1440 points = 24h)
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  PREPROCESSING                                                   │
│  • Normalize values (mean=0, std=1)                             │
│  • Pad to minimum length (512)                                  │
│  • Create special tokens                                        │
└──────────────────────────┬──────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  MULTIRESOLUTION SPLIT                                           │
│  ┌──────────────────┐              ┌──────────────────┐         │
│  │  HIGH RESOLUTION │              │  LOW RESOLUTION  │         │
│  │  (1-minute data) │              │  (1-hour aggr.)  │         │
│  │                  │              │                  │         │
│  │  [65, 67, 68,... │              │  [68, 72, 75,... │         │
│  │   1440 points]   │              │   24 points]     │         │
│  │                  │              │                  │         │
│  │  Captures:       │              │  Captures:       │         │
│  │  • Recent trends │              │  • Daily cycles  │         │
│  │  • Short spikes  │              │  • Seasonal      │         │
│  │  • Immediate     │              │  • Long-term     │         │
│  │    patterns      │              │    trends        │         │
│  └────────┬─────────┘              └────────┬─────────┘         │
└───────────┼──────────────────────────────────┼──────────────────┘
            │                                  │
            ▼                                  ▼
┌───────────────────────┐          ┌───────────────────────┐
│  HIGH-RES ENCODER     │          │  LOW-RES ENCODER      │
│  • Embedding layer    │          │  • Embedding layer    │
│  • Positional encode  │          │  • Positional encode  │
│  • 25 transformer     │          │  • 25 transformer     │
│    layers             │          │    layers             │
└───────────┬───────────┘          └───────────┬───────────┘
            │                                  │
            └──────────────┬───────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  FUSION LAYER                                                    │
│  • Concatenate high-res and low-res encodings                   │
│  • Cross-attention between resolutions                          │
│  • Weighted combination                                         │
└──────────────────────────┬──────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  FORECASTING HEAD                                                │
│  • Final transformer layers                                      │
│  • Attention over fused encodings                               │
│  • Output projection                                            │
└──────────────────────────┬──────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│  QUANTILE REGRESSION                                             │
│  • Generate multiple forecasts                                   │
│  • Compute quantiles: 0.1, 0.25, 0.5, 0.75, 0.9                │
│  • Provides uncertainty estimates                               │
└──────────────────────────┬──────────────────────────────────────┘
                           ▼
Output:
• Mean forecast: [72.1, 72.3, 72.5, ..., 75.1]  (120 points = 2h)
• Q10 (pessimistic): [68.0, 68.2, ..., 70.5]
• Q50 (median): [72.1, 72.3, ..., 75.1]
• Q90 (optimistic): [76.2, 76.4, ..., 79.7]
```

### Por qué Multiresolution es Poderoso

**Ejemplo: Predecir CPU para próximas 2 horas**

**Solo alta resolución (minuto a minuto):**
- ✅ Ve los picos recientes
- ✅ Captura tendencias cortas
- ❌ Pierde el patrón diario
- ❌ No ve ciclos de carga (AM vs PM)

**Solo baja resolución (hora a hora):**
- ✅ Ve el patrón diario completo
- ✅ Captura estacionalidad
- ❌ Pierde detalles recientes
- ❌ No ve picos súbitos

**Multiresolution (ambas):**
- ✅ Ve picos recientes (alta resolución)
- ✅ Ve patrón diario (baja resolución)
- ✅ Combina ambos para mejor predicción
- ✅ Resultado: **predicción más precisa**

---

## 4.7 Código: Cliente CTS (Backend → CTS Service)

### Archivo: `app/services/cts_forecaster_real.py`

```python
import httpx
import os
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class CTSForecasterReal:
    """
    Client for the real CTS Model API service.
    
    This class makes HTTP requests to the CTS microservice
    running on port 8004.
    """
    
    def __init__(self):
        self.base_url = os.getenv("CTS_API_URL", "http://cisco-cts-service:8004")
        logger.info(f"🔗 CTS Forecaster (Real) initialized: {self.base_url}")
    
    async def forecast(
        self,
        time_series: List[float],
        horizon_minutes: int = 120
    ) -> Dict:
        """
        Generate forecast using real CTS Model.
        
        Args:
            time_series: Historical data points
            horizon_minutes: Forecast horizon in minutes
        
        Returns:
            dict with 'mean', 'quantiles', 'metadata'
        """
        
        try:
            logger.info(f"📡 Calling CTS Service: {len(time_series)} points, horizon={horizon_minutes}m")
            
            # Prepare request payload
            payload = {
                "time_series": time_series,
                "horizon_minutes": horizon_minutes
            }
            
            # Make HTTP POST request to CTS service
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.base_url}/forecast",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
            
            logger.info(f"✅ CTS Service response received")
            
            return {
                'mean': data['mean'],
                'quantiles': data.get('quantiles', {}),
                'metadata': data.get('metadata', {})
            }
            
        except httpx.TimeoutException:
            logger.error("❌ CTS Service timeout")
            raise Exception("CTS Model inference timeout")
            
        except httpx.HTTPStatusError as e:
            logger.error(f"❌ CTS Service HTTP error: {e.response.status_code}")
            raise Exception(f"CTS Model error: {e.response.text}")
            
        except Exception as e:
            logger.error(f"❌ CTS Service error: {str(e)}")
            raise
    
    async def detect_anomalies(self, time_series: List[float]) -> Dict:
        """
        Detect anomalies using real CTS Model.
        
        Args:
            time_series: Historical data points
        
        Returns:
            dict with 'anomalies', 'scores', 'threshold'
        """
        
        try:
            logger.info(f"📡 Calling CTS Service for anomaly detection: {len(time_series)} points")
            
            payload = {"time_series": time_series}
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/anomaly",
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
            
            logger.info(f"✅ Anomaly detection complete: {len(data['anomalies'])} anomalies")
            
            return data
            
        except Exception as e:
            logger.error(f"❌ Anomaly detection error: {str(e)}")
            raise
```

---

## 4.8 Selector de Forecaster (Real vs Mock)

### Archivo: `app/services/cts_forecaster.py`

```python
import os
from services.cts_forecaster_real import CTSForecasterReal
from services.cts_forecaster_mock import CTSForecasterMock

def get_forecaster():
    """
    Get forecaster instance based on configuration.
    
    Returns:
        CTSForecasterReal or CTSForecasterMock
    """
    
    use_real = os.getenv("USE_REAL_CTS_MODEL", "true").lower() == "true"
    
    if use_real:
        return CTSForecasterReal()
    else:
        return CTSForecasterMock()
```

---

## 5. Flujo Completo: De Pregunta a Predicción

### Ejemplo: "Predice el CPU para las próximas 2 horas"

```
PASO 1: Frontend → Backend
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
POST http://localhost:8001/custom/ask
Body: {
  "question": "Predice el CPU para las próximas 2 horas",
  "thread_id": "thread-xyz123"
}

Tiempo: ~50ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 2: Backend Router → Agent Service
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# app/routers/custom_agent_router.py
@router.post("/ask")
async def ask(request: AgentRequest):
    result = await CUSTOM_AGENT_SERVICE.ask(
        question=request.question,
        thread_id=request.thread_id
    )
    return result

Tiempo: ~10ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 3: LangGraph - START → LLM Node
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Estado inicial:
{
  "messages": [HumanMessage("Predice el CPU para las próximas 2 horas")],
  "tools_used": []
}

LLM recibe:
- System Prompt (instrucciones sobre herramientas)
- User message
- Lista de 13 herramientas disponibles

LLM razona:
"El usuario pide una predicción futura de CPU. Necesito usar 
 forecast_resource_usage con resource_type='cpu' y horizon_hours=2"

LLM genera:
AIMessage(
  content="",
  tool_calls=[{
    "name": "forecast_resource_usage",
    "args": {
      "resource_type": "cpu",
      "horizon_hours": 2
    }
  }]
)

Tiempo: ~1.5s (llamada a GPT-4o-mini)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 4: LangGraph - Conditional Edge
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def should_continue(state):
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "continue"  # → Tools Node
    return "end"

Resultado: "continue" → navega a Tools Node

Tiempo: ~1ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 5: LangGraph - Tools Node
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ToolNode ejecuta:
  tool_name = "forecast_resource_usage"
  args = {"resource_type": "cpu", "horizon_hours": 2}

→ Llama a MCP Server → forecast_resource_usage()

Tiempo: ~5ms (setup)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 6: MCP Tool - forecast_resource_usage() inicia
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# app/mcp_server/custom_server.py

@mcp.tool()
async def forecast_resource_usage(resource_type="cpu", horizon_hours=2):
    # PARTE 1: Obtener datos históricos
    historical_data, timestamps = await get_resource_history(
        resource_type="cpu",
        hours=24,
        resolution="1m"
    )
    
→ Llama a metrics_collector.py

Tiempo: ~5ms (setup)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 7: Metrics Collector - Intersight API Call
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# app/services/metrics_collector.py

async def get_intersight_server_cpu_history(hours=24):
    # 1. Construir query Druid
    query = {
        "queryType": "groupBy",
        "dataSource": {"name": "PhysicalEntities"},
        "granularity": {"period": "PT1M"},
        "intervals": ["2025-11-27T10:00:00Z/2025-11-28T10:00:00Z"],
        ...
    }
    
    # 2. Generar auth headers (RSA-SHA256)
    headers = get_intersight_auth_header("POST", "/api/v1/telemetry/GroupBys", body)
    
    # 3. Llamar API
    response = await client.post(
        "https://intersight.com/api/v1/telemetry/GroupBys",
        headers=headers,
        content=json.dumps(query)
    )
    
    # 4. Parsear respuesta
    data = response.json()
    values = [item['event']['avg_cpu'] for item in data]
    
    return values, timestamps

Retorna: [65.2, 67.1, 68.5, ..., 71.8] (1440 puntos)

Tiempo: ~500-800ms (network + API processing)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 8: MCP Tool - Llama a CTS Forecaster
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Back in forecast_resource_usage()

forecaster = get_forecaster()  # Returns CTSForecasterReal
forecast_result = await forecaster.forecast(
    time_series=[65.2, 67.1, ..., 71.8],  # 1440 points
    horizon_minutes=120  # 2 hours
)

→ Llama a cts_forecaster_real.py

Tiempo: ~5ms (setup)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 9: CTS Forecaster Real - HTTP Call
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# app/services/cts_forecaster_real.py

async def forecast(time_series, horizon_minutes):
    response = await client.post(
        "http://cisco-cts-service:8004/forecast",
        json={
            "time_series": time_series,
            "horizon_minutes": 120
        }
    )
    return response.json()

→ HTTP POST al servicio CTS (puerto 8004)

Tiempo: ~50ms (network dentro de Docker)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 10: CTS Service - Model Inference
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# cts-service/cts_api_service.py

@app.post("/forecast")
async def forecast(request):
    # 1. Preparar input
    input_array = np.array(request.time_series)
    
    # 2. Pad si es necesario
    if len(input_array) < 512:
        input_array = np.pad(input_array, (512-len(input_array), 0), 'edge')
    
    # 3. Llamar al modelo PyTorch
    with torch.no_grad():
        forecasts = cts_model.forecast(
            inputs=input_array,
            horizon_len=120
        )
    
    # 4. Extraer resultados
    result = forecasts[0]
    mean = result['mean'].tolist()
    quantiles = {str(k): v.tolist() for k, v in result['quantiles'].items()}
    
    return {
        "mean": mean,        # [72.1, 72.3, ..., 75.1]
        "quantiles": quantiles,
        "metadata": {...}
    }

DETALLE INTERNO DEL MODELO:
━━━━━━━━━━━━━━━━━━━━━━━━
Input [1440 points] 
  ↓
Multiresolution split:
  - High-res: 1440 points (1-min)
  - Low-res: 24 points (1-hour)
  ↓
Encoding (25 layers cada uno)
  ↓
Fusion layer
  ↓
50-layer Transformer
  ↓
Forecasting head
  ↓
Output [120 points] con quantiles

Tiempo: ~500-1000ms (CPU inference, o ~100-200ms con GPU)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 11: Vuelta a MCP Tool - Análisis
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Back in forecast_resource_usage()

# Recibimos:
forecast_result = {
    "mean": [72.1, 72.3, ..., 75.1],
    "quantiles": {
        "0.1": [68.0, ...],
        "0.5": [72.1, ...],
        "0.9": [76.2, ...]
    }
}

# Analizar SLO
slo_threshold = 90.0  # CPU
violations = [i for i, v in enumerate(mean) if v > 90.0]
will_violate = len(violations) > 0  # False

# Calcular tendencia
trend_slope = (mean[-1] - mean[0]) / len(mean)  # 0.025
trend = "increasing"  # porque slope > 0

# Construir análisis
analysis = {
    "current_value": 71.8,
    "forecast": {
        "in_1_hour": 72.3,
        "in_2_hours": 75.1,
        "trend": "increasing"
    },
    "slo_analysis": {
        "will_violate": False,
        "threshold": 90.0
    },
    "recommendations": [
        "✅ CPU will remain below 90% threshold"
    ]
}

Tiempo: ~10ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 12: Persistencia en Base de Datos
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
await save_forecast(
    resource_type="cpu",
    horizon_hours=2,
    current_value=71.8,
    predicted_value=75.1,
    mean_forecast=[72.1, 72.3, ..., 75.1],
    quantiles={...},
    slo_threshold=90.0,
    will_violate=False,
    ...
)

# Crea 1 ForecastRun + 120 ForecastPredictions en SQLite

Tiempo: ~20-50ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 13: MCP Tool retorna JSON
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
return json.dumps(analysis, indent=2)

ToolMessage(
    content='{
        "current_value": 71.8,
        "forecast": {
            "in_1_hour": 72.3,
            "in_2_hours": 75.1,
            "trend": "increasing"
        },
        "slo_analysis": {
            "will_violate": false,
            "threshold": 90.0
        },
        ...
    }'
)

→ Vuelta a LangGraph

Tiempo: ~5ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 14: LangGraph - Vuelta a LLM Node
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Estado actualizado:
{
  "messages": [
    HumanMessage("Predice el CPU..."),
    AIMessage(tool_calls=[...]),
    ToolMessage(content='{...análisis...}')
  ],
  "tools_used": ["forecast_resource_usage"]
}

LLM recibe el resultado del tool y genera respuesta final:

AIMessage(
    content="Según el análisis predictivo del Cisco Time Series Model, 
             el uso de CPU se incrementará gradualmente:
             
             📊 Estado actual: 71.8%
             📈 Predicción en 1 hora: 72.3%
             📈 Predicción en 2 horas: 75.1%
             
             La tendencia es de incremento leve pero sostenido. El CPU
             se mantendrá muy por debajo del límite de 90%, no se espera
             ninguna violación de SLO.
             
             Intervalos de confianza para 2 horas:
             • Escenario pesimista (Q10): 70.5%
             • Escenario esperado (Q50): 75.1%
             • Escenario optimista (Q90): 79.7%
             
             ✅ No se requiere acción inmediata.",
    tool_calls=[]  # No más tool calls
)

Tiempo: ~1.5s (GPT-4o-mini)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 15: LangGraph - Conditional Edge → END
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
def should_continue(state):
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "continue"
    return "end"  # ← No tool calls, terminar

Graph finaliza, retorna estado final

Tiempo: ~1ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 16: Backend → Frontend
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Response JSON:
{
  "answer": "Según el análisis predictivo...",
  "tools_used": ["forecast_resource_usage"]
}

Tiempo: ~10ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


PASO 17: Frontend renderiza respuesta
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Usuario ve en el chat:

[Usuario] Predice el CPU para las próximas 2 horas

[Agente] Según el análisis predictivo del Cisco Time Series Model...
         (respuesta completa formateada en markdown)

Tiempo: ~50ms (rendering)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


TIEMPO TOTAL: ~4-5 segundos
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
- Frontend → Backend: 50ms
- LLM reasoning (1): 1500ms
- Metrics collection: 600ms
- CTS Model inference: 700ms
- Analysis + DB: 50ms
- LLM final response (2): 1500ms
- Response rendering: 50ms
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TOTAL: ~4450ms ≈ 4.5 segundos
```

---

## Resumen: Componentes Clave del Sistema de Predicción

1. **MCP Tool** (`forecast_resource_usage`): Orquesta todo el proceso
2. **Metrics Collector**: Obtiene datos históricos de Intersight/ACI
3. **CTS Forecaster**: Cliente HTTP que llama al servicio CTS
4. **CTS Service**: Microservicio PyTorch con el modelo
5. **CTS Model**: Modelo transformer multiresolution (50 layers)
6. **Analysis Engine**: Detecta violaciones de SLO y tendencias
7. **Persistence**: Guarda todo en SQLite para tracking
8. **LangGraph Agent**: Orquesta y genera respuesta natural

---

**Archivo**: `DOCUMENTACION_TECNICA_SISTEMA.md` (Parte 2)  
**Autor**: Grupo 40 - Master AI  
**Fecha**: 28 de noviembre de 2025


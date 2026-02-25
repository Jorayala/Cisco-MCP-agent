export const APP_CONFIG = {
  // Backend URL for Cisco MCP Agent
  // Note: Docker maps container port 8000 to host port 8002
  BACKEND_URL: 'http://localhost:8002',
  CUSTOM_BACKEND_URL: 'http://localhost:8002',
  
  // Application metadata
  APP_NAME: 'Cisco MCP Agent',
  APP_VERSION: '2.0.0',
  
  // Feature flags
  ENABLE_RAG: true,
  ENABLE_FORECASTING: true,
  ENABLE_ANOMALY_DETECTION: true,
};







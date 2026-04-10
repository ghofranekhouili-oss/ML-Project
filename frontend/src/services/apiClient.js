import axios from "axios";
  process.env.REACT_APP_API_URL || "http://localhost:5000/api";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Data Endpoints
export const dataAPI = {
  getPreview: () => apiClient.get("/data/preview"),
  getStatistics: () => apiClient.get("/data/statistics"),
  prepareData: (payload) => apiClient.post("/data/prepare", payload),
};

// Model Endpoints
export const modelAPI = {
  getAvailableModels: () => apiClient.get("/models/available"),
  getDefaultParams: (modelType) =>
    apiClient.get(`/models/default-params/${modelType}`),
  trainModel: (payload) => apiClient.post("/models/train", payload),
  listModels: () => apiClient.get("/models/list"),
  compareModels: (payload) => apiClient.post("/models/compare", payload),
  saveModel: (modelName) => apiClient.post(`/models/save/${modelName}`),
  loadModel: (modelName) => apiClient.post(`/models/load/${modelName}`),
};

// Tuning Endpoints
export const tuningAPI = {
  gridSearch: (payload) => apiClient.post("/tune/grid-search", payload),
};

// Visualization Endpoints
export const vizAPI = {
  getConfusionMatrix: (modelName) =>
    apiClient.get(`/visualize/confusion-matrix/${modelName}`),
  getModelComparison: (payload) =>
    apiClient.post("/visualize/model-comparison", payload),
};

// MLOps Endpoints
export const opsAPI = {
  getExperimentHistory: () => apiClient.get("/experiments/history"),
  getStatus: () => apiClient.get("/health"), // Use health endpoint
};

// Health Check
export const healthCheck = () => apiClient.get("/health");

export default apiClient;

import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "/api";

const mlflowClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

/**
 * MLflow integration service for tracking and retrieving experiment history
 * Handles communication with backend MLflow tracking endpoints
 */

// MLflow Experiment Endpoints
export const mlflowAPI = {
  /**
   * Get complete experiment history with all runs
   * @returns {Promise} List of all experiments and their runs
   */
  getExperimentsHistory: () => mlflowClient.get("/experiments/history"),

  /**
   * Get detailed information about a specific run
   * @param {string} runId - The MLflow run ID
   * @returns {Promise} Run details including metrics, parameters, and artifacts
   */
  getRunDetails: (runId) => mlflowClient.get(`/experiments/run/${runId}`),

  /**
   * Get experiments grouped by name
   * @returns {Promise} Dictionary of experiments by name with their runs
   */
  getExperimentsList: () => mlflowClient.get("/experiments/list"),

  /**
   * Get latest runs across all experiments
   * @param {number} limit - Maximum number of runs to retrieve (default: 10)
   * @returns {Promise} List of recent runs
   */
  getLatestRuns: (limit = 10) =>
    mlflowClient.get("/experiments/latest", { params: { limit } }),

  /**
   * Get metrics for a specific run
   * @param {string} runId - The MLflow run ID
   * @returns {Promise} Metrics data
   */
  getRunMetrics: (runId) => mlflowClient.get(`/experiments/metrics/${runId}`),

  /**
   * Get parameters for a specific run
   * @param {string} runId - The MLflow run ID
   * @returns {Promise} Parameter data
   */
  getRunParams: (runId) => mlflowClient.get(`/experiments/params/${runId}`),

  /**
   * Compare multiple runs side by side
   * @param {array} runIds - Array of run IDs to compare
   * @returns {Promise} Comparative analysis
   */
  compareRuns: (runIds) =>
    mlflowClient.post("/experiments/compare", { run_ids: runIds }),

  /**
   * Export run data (metrics and parameters)
   * @param {string} runId - The MLflow run ID
   * @returns {Promise} Export data
   */
  exportRun: (runId) => mlflowClient.get(`/experiments/export/${runId}`),

  /**
   * Get artifact information for a run
   * @param {string} runId - The MLflow run ID
   * @returns {Promise} Artifact metadata
   */
  getRunArtifacts: (runId) =>
    mlflowClient.get(`/experiments/artifacts/${runId}`),
};

/**
 * Format experiment data for display
 * @param {object} experimentData - Raw experiment data from API
 * @returns {Promise<object>} Formatted experiment data
 */
export const formatExperimentData = (experimentData) => {
  if (!experimentData) return null;

  return {
    id: experimentData.experiment_id,
    name: experimentData.name || "Unnamed Experiment",
    startTime: new Date(experimentData.start_time),
    endTime: experimentData.end_time ? new Date(experimentData.end_time) : null,
    status: experimentData.status || "running",
    metrics: experimentData.metrics || {},
    params: experimentData.params || {},
    tags: experimentData.tags || {},
  };
};

/**
 * Format run data for display
 * @param {object} runData - Raw run data from API
 * @returns {object} Formatted run data
 */
export const formatRunData = (runData) => {
  if (!runData) return null;

  return {
    runId: runData.run_id || runData.info?.run_id,
    experimentId: runData.experiment_id,
    name: runData.tags?.["mlflow.runName"] || "Unnamed Run",
    status: runData.info?.status || runData.status,
    startTime: runData.info?.start_time
      ? new Date(runData.info.start_time)
      : null,
    endTime: runData.info?.end_time ? new Date(runData.info.end_time) : null,
    duration:
      runData.info?.end_time && runData.info?.start_time
        ? (runData.info.end_time - runData.info.start_time) / 1000
        : null,
    metrics: runData.data?.metrics || runData.metrics || {},
    params: runData.data?.params || runData.params || {},
    tags: runData.data?.tags || runData.tags || {},
    artifacts: runData.artifacts || [],
  };
};

/**
 * Handle MLflow API errors with user-friendly messages
 * @param {Error} error - The error object
 * @returns {object} Error information with user message
 */
export const handleMLflowError = (error) => {
  if (error.response) {
    return {
      status: error.response.status,
      message:
        error.response.data.detail ||
        "Failed to fetch MLflow data. Please try again.",
      data: error.response.data,
    };
  } else if (error.request) {
    return {
      status: 0,
      message: "Unable to connect to the server. Please check your connection.",
      data: null,
    };
  } else {
    return {
      status: -1,
      message: error.message || "An unexpected error occurred",
      data: null,
    };
  }
};

export default mlflowClient;

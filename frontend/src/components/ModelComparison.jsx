import React, { useState } from "react";
import { modelAPI, vizAPI } from "../services/apiClient";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { FiDownload } from "react-icons/fi";

export function ModelComparison({ models }) {
  const [comparisonData, setComparisonData] = useState(null);
  const [selectedModels, setSelectedModels] = useState([]);
  const [loading, setLoading] = useState(false);
  const [metric, setMetric] = useState("accuracy");
  const [visualization, setVisualization] = useState(null);

  const handleToggleModel = (modelName) => {
    setSelectedModels((prev) =>
      prev.includes(modelName)
        ? prev.filter((m) => m !== modelName)
        : [...prev, modelName],
    );
  };

  const handleCompare = async () => {
    if (selectedModels.length === 0) {
      alert("Veuillez sélectionner au moins 2 modèles");
      return;
    }

    try {
      setLoading(true);
      const response = await modelAPI.compareModels({
        model_names: selectedModels,
      });
      setComparisonData(response.data.comparison);

      // Get visualization
      const vizResponse = await vizAPI.getModelComparison({
        metric: metric,
        model_names: selectedModels,
      });
      setVisualization(vizResponse.data.image);
    } catch (error) {
      console.error("Erreur:", error);
    } finally {
      setLoading(false);
    }
  };

  const prepareChartData = () => {
    if (!comparisonData) return [];

    return Object.entries(comparisonData).map(([modelName, data]) => ({
      name: modelName,
      accuracy: (data.metrics.accuracy * 100).toFixed(2),
      precision: (data.metrics.precision * 100).toFixed(2),
      recall: (data.metrics.recall * 100).toFixed(2),
      f1_score: (data.metrics.f1_score * 100).toFixed(2),
      roc_auc: data.metrics.roc_auc
        ? (data.metrics.roc_auc * 100).toFixed(2)
        : 0,
    }));
  };

  const chartData = prepareChartData();

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">
        Comparaison des Modèles
      </h2>

      {/* Model Selection */}
      <div className="mb-6">
        <h3 className="text-lg font-semibold mb-4">
          Sélectionner les Modèles à Comparer
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {models.map((model) => (
            <label
              key={model.name}
              className="flex items-center gap-3 p-3 border rounded-lg hover:bg-gray-50 cursor-pointer"
            >
              <input
                type="checkbox"
                checked={selectedModels.includes(model.name)}
                onChange={() => handleToggleModel(model.name)}
                className="w-4 h-4 text-blue-500"
              />
              <div>
                <p className="font-semibold">{model.name}</p>
                <p className="text-sm text-gray-600">{model.type}</p>
                <p className="text-sm text-blue-600">
                  Acc: {(model.accuracy * 100).toFixed(2)}%
                </p>
              </div>
            </label>
          ))}
        </div>
      </div>

      {/* Metric Selection */}
      <div className="mb-6">
        <h3 className="text-lg font-semibold mb-4">Métrique à Afficher</h3>
        <select
          value={metric}
          onChange={(e) => setMetric(e.target.value)}
          className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="accuracy">Accuracy</option>
          <option value="precision">Precision</option>
          <option value="recall">Recall</option>
          <option value="f1_score">F1-Score</option>
        </select>
      </div>

      {/* Compare Button */}
      <button
        onClick={handleCompare}
        disabled={selectedModels.length < 2 || loading}
        className="w-full bg-blue-500 hover:bg-blue-600 disabled:bg-gray-400 text-white font-semibold py-3 rounded-lg transition mb-6"
      >
        {loading ? "Comparaison en cours..." : "Comparer les Modèles"}
      </button>

      {/* Results */}
      {chartData.length > 0 && (
        <div className="space-y-6">
          {/* Chart */}
          <div className="bg-gray-50 p-4 rounded-lg">
            <h3 className="text-lg font-semibold mb-4">Comparaison Visuelle</h3>
            <ResponsiveContainer width="100%" height={400}>
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Bar dataKey={metric} fill="#3B82F6" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Visualization Image */}
          {visualization && (
            <div className="bg-gray-50 p-4 rounded-lg">
              <h3 className="text-lg font-semibold mb-4">Graphique Généré</h3>
              <img
                src={visualization}
                alt="Model Comparison"
                className="w-full"
              />
            </div>
          )}

          {/* Detailed Comparison Table */}
          <div className="bg-gray-50 p-4 rounded-lg overflow-x-auto">
            <h3 className="text-lg font-semibold mb-4">Tableau Détaillé</h3>
            <table className="w-full text-sm">
              <thead className="bg-gray-200">
                <tr>
                  <th className="border p-2 text-left">Modèle</th>
                  <th className="border p-2 text-center">Accuracy</th>
                  <th className="border p-2 text-center">Precision</th>
                  <th className="border p-2 text-center">Recall</th>
                  <th className="border p-2 text-center">F1-Score</th>
                  <th className="border p-2 text-center">ROC-AUC</th>
                </tr>
              </thead>
              <tbody>
                {chartData.map((row) => (
                  <tr key={row.name} className="border-t hover:bg-white">
                    <td className="border p-2 font-semibold">{row.name}</td>
                    <td className="border p-2 text-center">{row.accuracy}%</td>
                    <td className="border p-2 text-center">{row.precision}%</td>
                    <td className="border p-2 text-center">{row.recall}%</td>
                    <td className="border p-2 text-center">{row.f1_score}%</td>
                    <td className="border p-2 text-center">{row.roc_auc}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

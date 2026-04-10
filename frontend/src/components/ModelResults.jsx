import React, { useState, useEffect } from "react";
import { vizAPI } from "../services/apiClient";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";

export function ModelResults({ model, metrics }) {
  const [visualizations, setVisualizations] = useState({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (model && metrics) {
      fetchVisualizations();
    }
  }, [model]);

  const fetchVisualizations = async () => {
    try {
      setLoading(true);
      // Fetch confusion matrix
      const cmResponse = await vizAPI.getConfusionMatrix(model);
      setVisualizations((prev) => ({
        ...prev,
        confusionMatrix: cmResponse.data.image,
      }));
    } catch (error) {
      console.error("Erreur lors du chargement des visualisations:", error);
    } finally {
      setLoading(false);
    }
  };

  const metricsData = [
    { name: "Accuracy", value: (metrics?.accuracy * 100).toFixed(2) },
    { name: "Precision", value: (metrics?.precision * 100).toFixed(2) },
    { name: "Recall", value: (metrics?.recall * 100).toFixed(2) },
    { name: "F1-Score", value: (metrics?.f1_score * 100).toFixed(2) },
  ];

  const COLORS = ["#3B82F6", "#10B981", "#F59E0B", "#EF4444"];

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">
        Résultats - {model}
      </h2>

      {/* Metrics Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        {metricsData.map((item) => (
          <div
            key={item.name}
            className="bg-gradient-to-br from-blue-50 to-blue-100 p-4 rounded-lg"
          >
            <p className="text-sm text-gray-600">{item.name}</p>
            <p className="text-2xl font-bold text-blue-600">{item.value}%</p>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        {/* Metrics Chart */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold mb-4">
            Vue d'ensemble des Métriques
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={metricsData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#3B82F6" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Metrics Distribution */}
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold mb-4">
            Distribution des Métriques
          </h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={metricsData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, value }) => `${name}: ${value}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {COLORS.map((color, index) => (
                  <Cell key={`cell-${index}`} fill={color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Confusion Matrix Image */}
      {visualizations.confusionMatrix && (
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="text-lg font-semibold mb-4">Matrice de Confusion</h3>
          <img
            src={visualizations.confusionMatrix}
            alt="Confusion Matrix"
            className="w-full max-w-md mx-auto"
          />
        </div>
      )}

      {/* Additional Metrics */}
      {metrics?.confusion_matrix && (
        <div className="bg-gray-50 p-4 rounded-lg mt-6">
          <h3 className="text-lg font-semibold mb-4">Détails de la Matrice</h3>
          <div className="grid grid-cols-2 gap-4">
            {metrics.confusion_matrix.map((row, i) =>
              row.map((val, j) => (
                <div key={`${i}-${j}`} className="bg-white p-3 rounded">
                  <p className="text-sm text-gray-600">
                    {["TP", "FN", "FP", "TN"][i * 2 + j]}
                  </p>
                  <p className="text-xl font-bold text-gray-800">{val}</p>
                </div>
              )),
            )}
          </div>
        </div>
      )}

      {/* ROC-AUC */}
      {metrics?.roc_auc && (
        <div className="bg-blue-50 p-4 rounded-lg mt-6">
          <h3 className="text-lg font-semibold mb-2">ROC-AUC Score</h3>
          <p className="text-2xl font-bold text-blue-600">
            {(metrics.roc_auc * 100).toFixed(2)}%
          </p>
        </div>
      )}

      {loading && (
        <div className="text-center py-8 text-gray-500">
          Chargement des visualisations...
        </div>
      )}
    </div>
  );
}

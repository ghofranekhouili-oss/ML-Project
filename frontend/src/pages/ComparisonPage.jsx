import React, { useState } from "react";

export function ComparisonPage() {
  const [selectedMetric, setSelectedMetric] = useState("accuracy");

  const mockModels = [
    {
      name: "Random Forest",
      accuracy: 0.85,
      precision: 0.83,
      recall: 0.82,
      f1: 0.82,
    },
    { name: "SVM", accuracy: 0.82, precision: 0.81, recall: 0.8, f1: 0.8 },
    { name: "KNN", accuracy: 0.78, precision: 0.76, recall: 0.79, f1: 0.77 },
  ];

  return (
    <div style={{ padding: "24px" }}>
      <div
        style={{
          background: "linear-gradient(to right, #2563eb, #1e40af)",
          color: "white",
          borderRadius: "8px",
          padding: "32px",
          marginBottom: "24px",
        }}
      >
        <h1
          style={{ fontSize: "36px", fontWeight: "bold", marginBottom: "8px" }}
        >
          📊 Comparaison de Modèles
        </h1>
        <p style={{ opacity: 0.9 }}>
          Comparez côte à côte les performances de plusieurs modèles
        </p>
      </div>

      {/* Metric Selector */}
      <div
        style={{
          background: "white",
          borderRadius: "8px",
          padding: "24px",
          boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
          border: "1px solid #e5e7eb",
          marginBottom: "24px",
        }}
      >
        <label
          style={{ display: "block", marginBottom: "12px", fontWeight: "500" }}
        >
          Métrique à comparer:
        </label>
        <select
          value={selectedMetric}
          onChange={(e) => setSelectedMetric(e.target.value)}
          style={{
            width: "100%",
            padding: "10px",
            border: "1px solid #d1d5db",
            borderRadius: "6px",
            fontSize: "14px",
          }}
        >
          <option value="accuracy">Accuracy</option>
          <option value="precision">Precision</option>
          <option value="recall">Recall</option>
          <option value="f1">F1-Score</option>
        </select>
      </div>

      {/* Comparison Table */}
      <div
        style={{
          background: "white",
          borderRadius: "8px",
          padding: "24px",
          boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
          border: "1px solid #e5e7eb",
          marginBottom: "24px",
          overflowX: "auto",
        }}
      >
        <h2
          style={{ fontSize: "24px", fontWeight: "bold", marginBottom: "16px" }}
        >
          🏆 Résultats
        </h2>
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #e5e7eb" }}>
              <th
                style={{
                  padding: "12px",
                  textAlign: "left",
                  fontWeight: "600",
                }}
              >
                Modèle
              </th>
              <th
                style={{
                  padding: "12px",
                  textAlign: "center",
                  fontWeight: "600",
                }}
              >
                Accuracy
              </th>
              <th
                style={{
                  padding: "12px",
                  textAlign: "center",
                  fontWeight: "600",
                }}
              >
                Precision
              </th>
              <th
                style={{
                  padding: "12px",
                  textAlign: "center",
                  fontWeight: "600",
                }}
              >
                Recall
              </th>
              <th
                style={{
                  padding: "12px",
                  textAlign: "center",
                  fontWeight: "600",
                }}
              >
                F1-Score
              </th>
            </tr>
          </thead>
          <tbody>
            {mockModels.map((model, idx) => (
              <tr key={idx} style={{ borderBottom: "1px solid #e5e7eb" }}>
                <td style={{ padding: "12px" }}>
                  <strong>{model.name}</strong>
                </td>
                <td style={{ padding: "12px", textAlign: "center" }}>
                  <span
                    style={{
                      background: "#dbeafe",
                      padding: "4px 8px",
                      borderRadius: "4px",
                      color: "#1e40af",
                      fontWeight: "500",
                    }}
                  >
                    {(model.accuracy * 100).toFixed(1)}%
                  </span>
                </td>
                <td style={{ padding: "12px", textAlign: "center" }}>
                  <span
                    style={{
                      background: "#d1fae5",
                      padding: "4px 8px",
                      borderRadius: "4px",
                      color: "#065f46",
                      fontWeight: "500",
                    }}
                  >
                    {(model.precision * 100).toFixed(1)}%
                  </span>
                </td>
                <td style={{ padding: "12px", textAlign: "center" }}>
                  <span
                    style={{
                      background: "#fee2e2",
                      padding: "4px 8px",
                      borderRadius: "4px",
                      color: "#991b1b",
                      fontWeight: "500",
                    }}
                  >
                    {(model.recall * 100).toFixed(1)}%
                  </span>
                </td>
                <td style={{ padding: "12px", textAlign: "center" }}>
                  <span
                    style={{
                      background: "#fef3c7",
                      padding: "4px 8px",
                      borderRadius: "4px",
                      color: "#92400e",
                      fontWeight: "500",
                    }}
                  >
                    {(model.f1 * 100).toFixed(1)}%
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Bar Chart Visualization */}
      <div
        style={{
          background: "white",
          borderRadius: "8px",
          padding: "24px",
          boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
          border: "1px solid #e5e7eb",
        }}
      >
        <h2
          style={{ fontSize: "24px", fontWeight: "bold", marginBottom: "24px" }}
        >
          📈 Graphique de Comparaison
        </h2>
        <div
          style={{
            display: "flex",
            alignItems: "flex-end",
            justifyContent: "space-around",
            height: "300px",
          }}
        >
          {mockModels.map((model, idx) => {
            const value = model[selectedMetric];
            const height = value * 250;
            return (
              <div key={idx} style={{ textAlign: "center" }}>
                <div
                  style={{
                    background: "linear-gradient(to top, #3b82f6, #1e40af)",
                    width: "60px",
                    height: height + "px",
                    borderRadius: "8px 8px 0 0",
                    marginBottom: "16px",
                  }}
                ></div>
                <p style={{ fontFamily: "monospace", fontWeight: "500" }}>
                  {(value * 100).toFixed(1)}%
                </p>
                <p style={{ fontSize: "12px", color: "#666" }}>{model.name}</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

export default ComparisonPage;

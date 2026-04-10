import { useEffect, useState } from "react";
import { opsAPI } from "../services/apiClient";

function ExperimentsPage() {
  const [loading, setLoading] = useState(true);
  const [data, setData] = useState([]);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await opsAPI.getExperimentHistory();
      if (response.data?.status === "success") {
        setData(response.data.experiments || []);
      } else {
        setError("Impossible de charger l'historique");
      }
    } catch (err) {
      console.error("Erreur:", err);
      setError("Erreur de connexion au serveur");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ padding: "24px", textAlign: "center", marginTop: "60px" }}>
        <div style={{ fontSize: "48px", marginBottom: "16px" }}>⏳</div>
        <p style={{ fontSize: "18px", color: "#666" }}>
          Chargement de l'historique...
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ padding: "24px" }}>
        <div
          style={{
            background: "#fee2e2",
            border: "1px solid #fca5a5",
            color: "#991b1b",
            padding: "16px",
            borderRadius: "8px",
            marginBottom: "16px",
          }}
        >
          ⚠️ {error}
        </div>
        <button
          onClick={fetchData}
          style={{
            background: "#2563eb",
            color: "white",
            border: "none",
            padding: "10px 20px",
            borderRadius: "8px",
            cursor: "pointer",
            fontSize: "14px",
            fontWeight: "600",
          }}
        >
          🔄 Réessayer
        </button>
      </div>
    );
  }

  return (
    <div style={{ padding: "24px" }}>
      {/* Header */}
      <div
        style={{
          background: "linear-gradient(to right, #2563eb, #1e40af)",
          color: "white",
          borderRadius: "8px",
          padding: "32px",
          marginBottom: "24px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          flexWrap: "wrap",
          gap: "12px",
        }}
      >
        <div>
          <h1 style={{ fontSize: "36px", fontWeight: "bold", margin: 0 }}>
            📜 Historique des Expériences
          </h1>
          <p style={{ opacity: 0.9, margin: "8px 0 0" }}>
            Tous les modèles qui ont été entraînés
          </p>
        </div>
        <button
          onClick={fetchData}
          style={{
            background: "rgba(255,255,255,0.2)",
            color: "white",
            border: "1px solid rgba(255,255,255,0.4)",
            padding: "10px 20px",
            borderRadius: "8px",
            cursor: "pointer",
            fontWeight: "600",
            fontSize: "14px",
          }}
        >
          🔄 Actualiser
        </button>
      </div>

      {/* Tableau */}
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
          style={{
            fontSize: "24px",
            fontWeight: "bold",
            marginBottom: "16px",
            marginTop: 0,
          }}
        >
          {data.length === 0
            ? "❌ Aucune expérience"
            : `✓ ${data.length} expérience(s)`}
        </h2>

        {data.length > 0 ? (
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr
                  style={{
                    borderBottom: "2px solid #e5e7eb",
                    backgroundColor: "#f9fafb",
                  }}
                >
                  {["Nom", "Modèle", "Accuracy", "Paramètres"].map((h) => (
                    <th
                      key={h}
                      style={{
                        padding: "12px",
                        textAlign: "left",
                        fontWeight: "600",
                      }}
                    >
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.map((exp, idx) => (
                  <tr key={idx} style={{ borderBottom: "1px solid #e5e7eb" }}>
                    <td style={{ padding: "12px", fontWeight: "500" }}>
                      {exp.model_name || "N/A"}
                    </td>
                    <td style={{ padding: "12px" }}>
                      <span
                        style={{
                          background: "#dbeafe",
                          color: "#1e40af",
                          padding: "4px 8px",
                          borderRadius: "4px",
                          fontSize: "12px",
                          fontWeight: "500",
                        }}
                      >
                        {exp.model_type || "N/A"}
                      </span>
                    </td>
                    <td
                      style={{
                        padding: "12px",
                        textAlign: "center",
                        fontWeight: "bold",
                        color: "#059669",
                      }}
                    >
                      {exp.metrics?.accuracy
                        ? (exp.metrics.accuracy * 100).toFixed(1) + "%"
                        : "N/A"}
                    </td>
                    <td
                      style={{
                        padding: "12px",
                        fontSize: "12px",
                        color: "#666",
                      }}
                    >
                      <details>
                        <summary style={{ cursor: "pointer" }}>
                          Afficher
                        </summary>
                        <pre
                          style={{
                            background: "#f3f4f6",
                            padding: "8px",
                            borderRadius: "4px",
                            marginTop: "8px",
                            fontSize: "11px",
                            overflow: "auto",
                            maxWidth: "300px",
                          }}
                        >
                          {JSON.stringify(exp.params, null, 2)}
                        </pre>
                      </details>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div style={{ textAlign: "center", padding: "32px", color: "#666" }}>
            <div style={{ fontSize: "48px", marginBottom: "12px" }}>🔬</div>
            <p style={{ fontSize: "18px", marginBottom: "8px" }}>
              Aucune expérience enregistrée
            </p>
            <p style={{ fontSize: "14px" }}>
              Allez à l'onglet "Entraînement" pour créer votre première
              expérience
            </p>
          </div>
        )}
      </div>

      {/* Stats */}
      {data.length > 0 && (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
            gap: "16px",
            marginTop: "24px",
          }}
        >
          {[
            {
              label: "Total Expériences",
              value: data.length,
              color: "#2563eb",
            },
            {
              label: "Meilleure Accuracy",
              value:
                (
                  Math.max(...data.map((e) => e.metrics?.accuracy || 0)) * 100
                ).toFixed(1) + "%",
              color: "#059669",
            },
            {
              label: "Meilleur Modèle",
              value:
                data.reduce((max, e) =>
                  (e.metrics?.accuracy || 0) > (max.metrics?.accuracy || 0)
                    ? e
                    : max,
                ).model_name || "N/A",
              color: "#dc2626",
              small: true,
            },
          ].map((card, i) => (
            <div
              key={i}
              style={{
                background: "white",
                borderRadius: "8px",
                padding: "16px",
                boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
                border: "1px solid #e5e7eb",
              }}
            >
              <p style={{ color: "#666", fontSize: "12px", margin: "0 0 6px" }}>
                {card.label}
              </p>
              <p
                style={{
                  fontSize: card.small ? "18px" : "32px",
                  fontWeight: "bold",
                  color: card.color,
                  margin: 0,
                }}
              >
                {card.value}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default ExperimentsPage;

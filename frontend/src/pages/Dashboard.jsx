import React from "react";

export function Dashboard() {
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
          🚀 Tableau de Bord ML
        </h1>
        <p style={{ opacity: 0.9 }}>
          Entraînez, comparez et analysez vos modèles de machine learning
        </p>
      </div>

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
          gap: "16px",
          marginBottom: "24px",
        }}
      >
        {/* Modèles Card */}
        <div
          style={{
            background: "white",
            borderRadius: "8px",
            padding: "24px",
            boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
            border: "1px solid #e5e7eb",
          }}
        >
          <p style={{ color: "#666", fontSize: "14px", marginBottom: "8px" }}>
            Modèles Entraînés
          </p>
          <p style={{ fontSize: "36px", fontWeight: "bold", color: "#2563eb" }}>
            0
          </p>
          <p style={{ color: "#999", fontSize: "12px", marginTop: "8px" }}>
            Allez à "Entraînement" pour en créer
          </p>
        </div>

        {/* Expériences Card */}
        <div
          style={{
            background: "white",
            borderRadius: "8px",
            padding: "24px",
            boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
            border: "1px solid #e5e7eb",
          }}
        >
          <p style={{ color: "#666", fontSize: "14px", marginBottom: "8px" }}>
            Expériences
          </p>
          <p style={{ fontSize: "36px", fontWeight: "bold", color: "#059669" }}>
            0
          </p>
          <p style={{ color: "#999", fontSize: "12px", marginTop: "8px" }}>
            Pas d'expériences encore
          </p>
        </div>

        {/* Status Card */}
        <div
          style={{
            background: "white",
            borderRadius: "8px",
            padding: "24px",
            boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
            border: "1px solid #e5e7eb",
          }}
        >
          <p style={{ color: "#666", fontSize: "14px", marginBottom: "8px" }}>
            Status Backend
          </p>
          <p style={{ fontSize: "24px", color: "#059669", fontWeight: "bold" }}>
            ✓ Actif
          </p>
          <p style={{ color: "#999", fontSize: "12px", marginTop: "8px" }}>
            API disponible
          </p>
        </div>
      </div>

      {/* Welcome Section */}
      <div
        style={{
          background: "linear-gradient(to right, #e9d5ff, #fce7f3)",
          borderRadius: "8px",
          padding: "24px",
          color: "#333",
        }}
      >
        <h2
          style={{ fontSize: "24px", fontWeight: "bold", marginBottom: "16px" }}
        >
          ⚡ Démarrage Rapide
        </h2>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(250px, 1fr))",
            gap: "16px",
          }}
        >
          <div
            style={{
              background: "white",
              padding: "16px",
              borderRadius: "8px",
            }}
          >
            <p style={{ fontWeight: "bold", marginBottom: "8px" }}>
              1️⃣ Explorez les données
            </p>
            <p style={{ fontSize: "14px", color: "#666" }}>
              Allez à l'onglet "Données" pour voir l'aperçu du dataset
            </p>
          </div>
          <div
            style={{
              background: "white",
              padding: "16px",
              borderRadius: "8px",
            }}
          >
            <p style={{ fontWeight: "bold", marginBottom: "8px" }}>
              2️⃣ Entraînez un modèle
            </p>
            <p style={{ fontSize: "14px", color: "#666" }}>
              Cliquez sur "Entraînement" et suivez les 3 étapes
            </p>
          </div>
          <div
            style={{
              background: "white",
              padding: "16px",
              borderRadius: "8px",
            }}
          >
            <p style={{ fontWeight: "bold", marginBottom: "8px" }}>
              3️⃣ Comparez les résultats
            </p>
            <p style={{ fontSize: "14px", color: "#666" }}>
              Utilisez l'onglet "Comparaison" pour voir les métriques
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;

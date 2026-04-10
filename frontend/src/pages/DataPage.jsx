import React from "react";

export function DataPage() {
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
          📊 Exploration des Données
        </h1>
        <p style={{ opacity: 0.9 }}>Aperçu du dataset student-mat.csv</p>
      </div>

      {/* Info Cards */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: "16px",
          marginBottom: "24px",
        }}
      >
        <div
          style={{
            background: "white",
            borderRadius: "8px",
            padding: "24px",
            boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
            border: "1px solid #e5e7eb",
          }}
        >
          <p style={{ color: "#666", fontSize: "12px" }}>Nombre de lignes</p>
          <p style={{ fontSize: "32px", fontWeight: "bold", color: "#2563eb" }}>
            395
          </p>
        </div>
        <div
          style={{
            background: "white",
            borderRadius: "8px",
            padding: "24px",
            boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
            border: "1px solid #e5e7eb",
          }}
        >
          <p style={{ color: "#666", fontSize: "12px" }}>Colonnes</p>
          <p style={{ fontSize: "32px", fontWeight: "bold", color: "#059669" }}>
            33
          </p>
        </div>
        <div
          style={{
            background: "white",
            borderRadius: "8px",
            padding: "24px",
            boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
            border: "1px solid #e5e7eb",
          }}
        >
          <p style={{ color: "#666", fontSize: "12px" }}>Target</p>
          <p style={{ fontSize: "32px", fontWeight: "bold", color: "#dc2626" }}>
            G3
          </p>
        </div>
      </div>

      {/* Dataset Description */}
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
        <h2
          style={{ fontSize: "24px", fontWeight: "bold", marginBottom: "16px" }}
        >
          📋 À Propos du Dataset
        </h2>
        <div
          style={{
            background: "#f3f4f6",
            padding: "16px",
            borderRadius: "8px",
            lineHeight: "1.6",
            color: "#374151",
          }}
        >
          <p>
            <strong>Nom:</strong> student-mat.csv
          </p>
          <p>
            <strong>Description:</strong> Performance académique des étudiants
            en mathématiques
          </p>
          <p>
            <strong>Colonnes principales:</strong> Age, Sexe, Études
            précédentes, G3 (grade final)
          </p>
          <p>
            <strong>Type:</strong> Classification / Régression
          </p>
        </div>
      </div>

      {/* Columns */}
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
          style={{ fontSize: "24px", fontWeight: "bold", marginBottom: "16px" }}
        >
          📚 Colonnes Disponibles
        </h2>
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fill, minmax(120px, 1fr))",
            gap: "8px",
          }}
        >
          {[
            "school",
            "sex",
            "age",
            "address",
            "famsize",
            "Pstatus",
            "Medu",
            "Fedu",
            "Mjob",
            "Fjob",
            "G3",
          ].map((col, idx) => (
            <span
              key={idx}
              style={{
                background: "#dbeafe",
                color: "#1e40af",
                padding: "8px 12px",
                borderRadius: "6px",
                fontSize: "12px",
                fontWeight: "500",
              }}
            >
              {col}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}

import React, { useEffect, useState } from "react";
import { dataAPI, modelAPI, vizAPI } from "../services/apiClient";

export function TrainingPage() {
  const [step, setStep] = useState(1);
  const [isLoading, setIsLoading] = useState(false);
  const [targetColumn, setTargetColumn] = useState("G3");
  const [testSize, setTestSize] = useState(0.2);
  const [scale, setScale] = useState(true);
  const [selectedModel, setSelectedModel] = useState(null);
  const [columns, setColumns] = useState(["G3", "G2", "G1"]);
  const [models, setModels] = useState([]);
  const [modelsError, setModelsError] = useState("");
  const [metrics, setMetrics] = useState(null);
  const [confusionImage, setConfusionImage] = useState(null);
  const [trainStatus, setTrainStatus] = useState("");
  const [trainError, setTrainError] = useState("");

  useEffect(() => {
    const fetchColumns = async () => {
      try {
        const response = await dataAPI.getPreview();
        if (response.data?.columns) {
          setColumns(response.data.columns);
          if (!response.data.columns.includes(targetColumn)) {
            setTargetColumn(response.data.columns[0]);
          }
        }
      } catch (error) {
        console.warn(
          "Impossible de charger les colonnes, valeur par défaut utilisée.",
          error,
        );
      }
    };

    const fetchAvailableModels = async () => {
      try {
        const response = await modelAPI.getAvailableModels();
        if (
          Array.isArray(response.data.models) &&
          response.data.models.length > 0
        ) {
          setModels(response.data.models);
          if (!selectedModel) {
            setSelectedModel(response.data.models[0].id);
          }
        } else {
          setModelsError("Aucun modèle disponible retourné par le backend.");
        }
      } catch (error) {
        console.error("Impossible de charger les modèles disponibles", error);
        setModelsError(
          "Impossible de charger les modèles. Vérifie que le backend tourne sur http://localhost:5000.",
        );
      }
    };

    fetchColumns();
    fetchAvailableModels();
  }, []);

  const handlePrepare = async () => {
    setIsLoading(true);
    try {
      const payload = {
        target_column: targetColumn,
        test_size: testSize,
        scale,
      };
      const response = await dataAPI.prepareData(payload);
      if (response.data?.status === "success") {
        setStep(2);
      } else {
        alert("Erreur préparation des données : " + response.data?.message);
      }
    } catch (error) {
      console.error(error);
      alert("Erreur lors de la préparation des données.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleTrain = async () => {
    if (!selectedModel) {
      alert(
        "Aucun modèle sélectionné. Veuillez attendre le chargement des modèles.",
      );
      return;
    }

    setIsLoading(true);
    setTrainError("");
    setTrainStatus("Entraînement en cours...");
    try {
      const modelName = `${selectedModel}_${Date.now()}`;
      const response = await modelAPI.trainModel({
        model_type: selectedModel,
        target_column: targetColumn,
        test_size: testSize,
        params: {},
        model_name: modelName,
      });

      if (response.data?.status === "success") {
        setMetrics(response.data.metrics);
        setTrainStatus("Entraînement terminé");

        try {
          const vizResp = await vizAPI.getConfusionMatrix(modelName);
          if (vizResp.data?.status === "success" && vizResp.data.image) {
            setConfusionImage(vizResp.data.image);
          }
        } catch (vizError) {
          console.warn("Matrice de confusion indisponible :", vizError);
        }

        setStep(3);
      } else {
        const message = response.data?.message || "Erreur inconnue";
        setTrainStatus("Échec de l'entraînement.");
        setTrainError(message);
        alert("Erreur entraînement : " + message);
      }
    } catch (error) {
      console.error("Train error:", error);
      const message =
        error.response?.data?.detail ||
        error.response?.data?.message ||
        error.message ||
        "Erreur inconnue pendant l'entraînement.";
      setTrainError(message);
      setTrainStatus("Erreur lors de l'entraînement");
      alert("Erreur lors de l'entraînement du modèle : " + message);
    } finally {
      setIsLoading(false);
    }
  };

  const stepBoxes = [1, 2, 3];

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
          🎯 Entraînement de Modèle
        </h1>
        <p style={{ opacity: 0.9 }}>Étape {step} de 3</p>
      </div>

      {/* Step Indicator */}
      <div
        style={{
          display: "flex",
          gap: "16px",
          marginBottom: "32px",
          justifyContent: "space-around",
        }}
      >
        {[1, 2, 3].map((s) => (
          <div
            key={s}
            style={{
              padding: "16px 24px",
              background: step >= s ? "#2563eb" : "#e5e7eb",
              color: step >= s ? "white" : "#666",
              borderRadius: "8px",
              fontWeight: "bold",
              cursor: "pointer",
              textAlign: "center",
            }}
            onClick={() => setStep(s)}
          >
            Étape {s}
          </div>
        ))}
      </div>

      {/* Step 1: Data Preparation */}
      {step === 1 && (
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
            }}
          >
            📊 Étape 1: Préparer les Données
          </h2>

          <div style={{ marginBottom: "16px" }}>
            <label
              style={{
                display: "block",
                marginBottom: "8px",
                fontWeight: "500",
              }}
            >
              Colonne cible:
            </label>
            <select
              value={targetColumn}
              onChange={(e) => setTargetColumn(e.target.value)}
              style={{
                width: "100%",
                padding: "10px",
                border: "1px solid #d1d5db",
                borderRadius: "6px",
                fontSize: "14px",
              }}
            >
              {columns.map((col) => (
                <option key={col} value={col}>
                  {col}
                </option>
              ))}
            </select>
          </div>

          <div style={{ marginBottom: "16px" }}>
            <label
              style={{
                display: "block",
                marginBottom: "8px",
                fontWeight: "500",
              }}
            >
              Taille du test: {Math.round(testSize * 100)}%
            </label>
            <input
              type="range"
              min="0.1"
              max="0.5"
              step="0.05"
              value={testSize}
              onChange={(e) => setTestSize(parseFloat(e.target.value))}
              style={{ width: "100%", cursor: "pointer" }}
            />
          </div>

          <div style={{ marginBottom: "24px" }}>
            <label
              style={{
                display: "flex",
                alignItems: "center",
                gap: "8px",
                fontWeight: "500",
              }}
            >
              <input
                type="checkbox"
                checked={scale}
                onChange={(e) => setScale(e.target.checked)}
              />
              Appliquer le scaling (StandardScaler)
            </label>
          </div>

          <button
            disabled={isLoading}
            style={{
              background: isLoading ? "#94a3b8" : "#2563eb",
              color: "white",
              padding: "10px 20px",
              borderRadius: "6px",
              border: "none",
              cursor: isLoading ? "not-allowed" : "pointer",
              fontWeight: "bold",
            }}
            onClick={handlePrepare}
          >
            {isLoading ? "Préparation en cours..." : "✓ Préparer les données"}
          </button>
        </div>
      )}

      {/* Step 2: Model Selection */}
      {step === 2 && (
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
            }}
          >
            🤖 Étape 2: Sélectionner le Modèle
          </h2>
          {models.length === 0 ? (
            <>
              <p style={{ color: "#334155", marginBottom: "24px" }}>
                Chargement des modèles en cours... Si le backend est prêt,
                AdaBoost et XGBoost apparaîtront ici.
              </p>
              {modelsError && (
                <p style={{ color: "#b91c1c", marginTop: "12px" }}>
                  {modelsError}
                </p>
              )}
            </>
          ) : (
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
                gap: "16px",
                marginBottom: "24px",
              }}
            >
              {models.map((model) => (
                <div
                  key={model.id}
                  onClick={() => setSelectedModel(model.id)}
                  style={{
                    padding: "16px",
                    border:
                      selectedModel === model.id
                        ? "3px solid #2563eb"
                        : "1px solid #d1d5db",
                    borderRadius: "8px",
                    cursor: "pointer",
                    background:
                      selectedModel === model.id ? "#eff6ff" : "white",
                    transition: "all 0.2s",
                  }}
                >
                  <p style={{ fontWeight: "bold", marginBottom: "4px" }}>
                    {model.name}
                  </p>
                  <p style={{ fontSize: "12px", color: "#666" }}>
                    {model.description}
                  </p>
                </div>
              ))}
            </div>
          )}

          <button
            disabled={isLoading || !selectedModel}
            style={{
              background: isLoading || !selectedModel ? "#94a3b8" : "#059669",
              color: "white",
              padding: "10px 20px",
              borderRadius: "6px",
              border: "none",
              cursor: isLoading || !selectedModel ? "not-allowed" : "pointer",
              fontWeight: "bold",
              fontSize: "16px",
            }}
            onClick={handleTrain}
          >
            {isLoading ? "Entraînement en cours..." : "🚀 Entraîner"}
          </button>

          {trainStatus && (
            <p
              style={{ marginTop: "16px", color: "#334155", fontWeight: "500" }}
            >
              {trainStatus}
            </p>
          )}
          {trainError && (
            <p
              style={{ marginTop: "12px", color: "#b91c1c", fontWeight: "500" }}
            >
              {trainError}
            </p>
          )}
        </div>
      )}

      {/* Step 3: Results */}
      {step === 3 && (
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
            }}
          >
            📈 Étape 3: Résultats
          </h2>

          {metrics ? (
            <>
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
                  gap: "16px",
                  marginBottom: "24px",
                }}
              >
                {[
                  ["accuracy", "Accuracy"],
                  ["precision", "Precision"],
                  ["recall", "Recall"],
                  ["f1_score", "F1-Score"],
                  ["roc_auc", "ROC-AUC"],
                ].map(([key, label]) => (
                  <div
                    key={key}
                    style={{
                      background: "#f3f4f6",
                      padding: "16px",
                      borderRadius: "8px",
                      textAlign: "center",
                    }}
                  >
                    <p style={{ color: "#666", fontSize: "12px" }}>{label}</p>
                    <p
                      style={{
                        fontSize: "28px",
                        fontWeight: "bold",
                        color: "#2563eb",
                      }}
                    >
                      {metrics[key] != null
                        ? `${(metrics[key] * 100).toFixed(2)}%`
                        : "N/A"}
                    </p>
                  </div>
                ))}
              </div>

              {confusionImage && (
                <div style={{ textAlign: "center", marginBottom: "24px" }}>
                  <h3 style={{ marginBottom: "12px", fontWeight: "600" }}>
                    Matrice de confusion
                  </h3>
                  <img
                    src={confusionImage}
                    alt="Confusion matrix"
                    style={{ maxWidth: "100%", borderRadius: "8px" }}
                  />
                </div>
              )}

              <div style={{ textAlign: "center" }}>
                <button
                  style={{
                    background: "#2563eb",
                    color: "white",
                    padding: "10px 20px",
                    borderRadius: "6px",
                    border: "none",
                    cursor: "pointer",
                    fontWeight: "bold",
                  }}
                  onClick={() => {
                    setStep(1);
                    setMetrics(null);
                    setConfusionImage(null);
                    setTrainStatus("");
                  }}
                >
                  ↻ Entraîner un autre modèle
                </button>
              </div>
            </>
          ) : (
            <p>Aucun résultat disponible. Lancez l'entraînement d'un modèle.</p>
          )}
        </div>
      )}
    </div>
  );
}

export default TrainingPage;

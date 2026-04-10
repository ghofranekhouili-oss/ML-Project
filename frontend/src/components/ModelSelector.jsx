import React, { useState, useEffect } from "react";
import { modelAPI } from "../services/apiClient";
import { FiInfo } from "react-icons/fi";

export function ModelSelector({ onModelSelect, onTrain }) {
  const [models, setModels] = useState({});
  const [selectedModel, setSelectedModel] = useState(null);
  const [params, setParams] = useState({});
  const [modelName, setModelName] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAvailableModels();
  }, []);

  const fetchAvailableModels = async () => {
    try {
      const response = await modelAPI.getAvailableModels();
      setModels(response.data.models);
      setLoading(false);
    } catch (error) {
      console.error("Erreur:", error);
      setLoading(false);
    }
  };

  const handleModelChange = async (modelType) => {
    setSelectedModel(modelType);
    onModelSelect(modelType);

    try {
      const response = await modelAPI.getDefaultParams(modelType);
      setParams(response.data.params);
      setModelName(`${modelType}_${Date.now()}`);
    } catch (error) {
      console.error("Erreur:", error);
    }
  };

  const handleParamChange = (paramName, value) => {
    setParams((prev) => ({
      ...prev,
      [paramName]: isNaN(value) ? value : Number(value),
    }));
  };

  const handleTrain = () => {
    onTrain({
      model_type: selectedModel,
      name: modelName,
      params: params,
    });
  };

  if (loading)
    return <div className="text-center py-8">Chargement des modèles...</div>;

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">
        Sélectionner un Modèle
      </h2>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        {Object.entries(models).map(([modelType, description]) => (
          <button
            key={modelType}
            onClick={() => handleModelChange(modelType)}
            className={`p-4 rounded-lg border-2 transition ${
              selectedModel === modelType
                ? "border-blue-500 bg-blue-50"
                : "border-gray-200 hover:border-blue-300"
            }`}
          >
            <div className="flex items-start gap-2">
              <FiInfo className="text-sm mt-1" />
              <div className="text-left">
                <h3 className="font-semibold text-gray-800 capitalize">
                  {modelType}
                </h3>
                <p className="text-sm text-gray-600">{description}</p>
              </div>
            </div>
          </button>
        ))}
      </div>

      {selectedModel && (
        <div className="bg-gray-50 p-6 rounded-lg">
          <h3 className="text-lg font-semibold mb-4">Hyperparamètres</h3>

          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Nom du Modèle
            </label>
            <input
              type="text"
              value={modelName}
              onChange={(e) => setModelName(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            {Object.entries(params).map(([key, value]) => (
              <div key={key}>
                <label className="block text-sm font-medium text-gray-700 mb-2 capitalize">
                  {key}
                </label>
                <input
                  type={typeof value === "boolean" ? "checkbox" : "text"}
                  value={value}
                  onChange={(e) =>
                    handleParamChange(
                      key,
                      e.target.type === "checkbox"
                        ? e.target.checked
                        : e.target.value,
                    )
                  }
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
            ))}
          </div>

          <button
            onClick={handleTrain}
            className="w-full bg-green-500 hover:bg-green-600 text-white font-semibold py-3 rounded-lg transition"
          >
            Entraîner le Modèle
          </button>
        </div>
      )}
    </div>
  );
}

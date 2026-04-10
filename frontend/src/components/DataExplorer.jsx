import React, { useState, useEffect } from "react";
import { dataAPI } from "../services/apiClient";
import { FiDownload, FiRefreshCw } from "react-icons/fi";

export function DataExplorer() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchDataPreview();
  }, []);

  const fetchDataPreview = async () => {
    try {
      setLoading(true);
      const response = await dataAPI.getPreview();
      setData(response.data.data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="text-center py-8">Chargement...</div>;
  if (error) return <div className="text-red-600 py-8">Erreur: {error}</div>;

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-gray-800">Aperçu des Données</h2>
        <button
          onClick={fetchDataPreview}
          className="bg-blue-500 hover:bg-blue-600 text-white px-4 py-2 rounded flex items-center gap-2"
        >
          <FiRefreshCw /> Rafraîchir
        </button>
      </div>

      {data && (
        <>
          <div className="grid grid-cols-3 gap-4 mb-6">
            <div className="bg-blue-50 p-4 rounded">
              <p className="text-sm text-gray-600">Dimensions</p>
              <p className="text-2xl font-bold text-blue-600">
                {data.shape[0]} × {data.shape[1]}
              </p>
            </div>
            <div className="bg-green-50 p-4 rounded">
              <p className="text-sm text-gray-600">Colonnes</p>
              <p className="text-2xl font-bold text-green-600">
                {data.columns.length}
              </p>
            </div>
            <div className="bg-orange-50 p-4 rounded">
              <p className="text-sm text-gray-600">Valeurs Manquantes</p>
              <p className="text-2xl font-bold text-orange-600">
                {Object.values(data.missing_values).reduce((a, b) => a + b, 0)}
              </p>
            </div>
          </div>

          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-3">Colonnes</h3>
            <div className="flex flex-wrap gap-2">
              {data.columns.map((col) => (
                <span
                  key={col}
                  className="bg-gray-100 px-3 py-1 rounded text-sm"
                >
                  {col}
                </span>
              ))}
            </div>
          </div>

          <div className="overflow-x-auto">
            <h3 className="text-lg font-semibold mb-3">Aperçu des Données</h3>
            <table className="w-full text-sm border-collapse">
              <thead className="bg-gray-200">
                <tr>
                  {data.columns.slice(0, 5).map((col) => (
                    <th key={col} className="border p-2 text-left">
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data.head.slice(0, 3).map((row, idx) => (
                  <tr key={idx} className="border-t hover:bg-gray-50">
                    {data.columns.slice(0, 5).map((col) => (
                      <td key={`${idx}-${col}`} className="border p-2">
                        {row[col]}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}

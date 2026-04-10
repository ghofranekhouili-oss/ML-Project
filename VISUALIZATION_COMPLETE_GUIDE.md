# 🎨 Guide Complet: Visualiser les Modèles ML

## Vue d'Ensemble

Ce document montre **exactement comment** vos modèles ML sont visualisés dans l'interface web.

---

## 1️⃣ Architecture de Visualisation

```
┌────────────────────────────────────────────────────────┐
│            UTILISATEUR INTERFACE (React)                │
│                                                          │
│  Dashboard | Data | Training | Comparison | Experiments│
└──────────────────┬─────────────────────────────────────┘
                   │
                   │ (Axios HTTP)
                   │
┌──────────────────▼─────────────────────────────────────┐
│         API REST (Flask - Port 5000)                    │
│                                                          │
│  GET  /api/visualize/confusion-matrix/{model_name}     │
│  GET  /api/visualize/roc-curve/{model_name}            │
│  POST /api/visualize/model-comparison                  │
│  GET  /api/models/train (+ metrics)                    │
└──────────────────┬─────────────────────────────────────┘
                   │
                   │ (Python functions)
                   │
┌──────────────────▼─────────────────────────────────────┐
│      MACHINE LEARNING & VISUALIZATION                   │
│                                                          │
│  1. Charger modèle entraîné (.joblib)                  │
│  2. Générer prédictions                                 │
│  3. Créer graphiques (Matplotlib/Seaborn)              │
│  4. Convertir en PNG                                    │
│  5. Encoder en Base64                                   │
│  6. Retourner dans JSON                                │
└────────────────────────────────────────────────────────┘
```

---

## 2️⃣ Cycle de Vie d'une Visualisation

### Exemple: Visualiser une Matrice de Confusion

#### ÉTAPE 1: Backend génère l'image

```python
# backend/app.py - Endpoint
@app.route('/api/visualize/confusion-matrix/<model_name>', methods=['GET'])
def get_confusion_matrix(model_name):
    """
    1. Récupère le modèle entraîné
    2. Récupère les données de test
    3. Génère la matrice de confusion
    4. Crée et retourne l'image
    """
    try:
        # Charger le modèle
        model = current_models[model_name]

        # Prédictions
        predictions = model.predict(current_processor.X_test)

        # Appeler le visualizer
        fig = visualizer.confusion_matrix_plot(
            current_processor.y_test,
            predictions,
            model_name
        )

        # Convertir en Base64
        img_base64 = visualizer.figure_to_base64(fig)

        # Retourner
        return {
            'status': 'success',
            'image': f'data:image/png;base64,{img_base64}',
            'model_name': model_name
        }

    except Exception as e:
        return {'status': 'error', 'message': str(e)}
```

#### ÉTAPE 2: Visualizer crée l'image (backend)

```python
# backend/visualizer.py
def confusion_matrix_plot(y_true, y_pred, model_name):
    """
    Crée une matrice de confusion belle
    """
    # Créer figure Matplotlib
    fig, ax = plt.subplots(figsize=(8, 6))

    # Calculer matrice de confusion
    cm = confusion_matrix(y_true, y_pred)

    # Heatmap avec Seaborn
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Blues',
        ax=ax,
        cbar_kws={'label': 'Count'}
    )

    # Labels
    ax.set_title(f'Matrice de Confusion - {model_name}', fontsize=14, fontweight='bold')
    ax.set_ylabel('Réel', fontsize=12)
    ax.set_xlabel('Prédiction', fontsize=12)

    plt.tight_layout()

    return fig

def figure_to_base64(fig):
    """
    Convertit une figure Matplotlib en string Base64
    """
    # Sauvegarder en bytes
    buffer = io.BytesIO()
    fig.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
    buffer.seek(0)

    # Encoder en Base64
    image_base64 = base64.b64encode(buffer.read()).decode()

    plt.close(fig)

    return image_base64
```

#### ÉTAPE 3: Frontend reçoit et affiche

```javascript
// frontend/src/components/ModelResults.jsx
const ModelResults = ({ modelName }) => {
  const [visualizations, setVisualizations] = useState({});

  useEffect(() => {
    // Récupérer l'image du backend
    const fetchVisualization = async () => {
      try {
        const response = await fetch(
          `http://localhost:5000/api/visualize/confusion-matrix/${modelName}`,
        );
        const data = await response.json();

        // Stocker l'image Base64
        setVisualizations((prev) => ({
          ...prev,
          confusionMatrix: data.image,
        }));
      } catch (error) {
        console.error("Erreur:", error);
      }
    };

    fetchVisualization();
  }, [modelName]);

  // Afficher l'image
  return (
    <div>
      {visualizations.confusionMatrix && (
        <img
          src={visualizations.confusionMatrix}
          alt="Matrice de Confusion"
          style={{ maxWidth: "100%", height: "auto" }}
        />
      )}
    </div>
  );
};
```

---

## 3️⃣ Types de Visualisations

### A. Images Générées par Backend (Matplotlib)

#### Matrice de Confusion

```
        Classe 0  Classe 1
╔─────────────────────────╗
║  TN: 45    FP: 5        ║  ← Prédiction = 0
╟─────────────────────────╢
║  FN: 8     TP: 42       ║  ← Prédiction = 1
╚─────────────────────────╝
   ↑          ↑
Réel=0    Réel=1

Code:
cm = confusion_matrix(y_true, predictions)
sns.heatmap(cm, annot=True)  # Affiche chaque cellule
```

#### Courbe ROC

```
     ▲ TPR (True Positive Rate)
     │     ╱── ROC Curve (AUC = 0.91)
   1 ├──╱
     │╱
   0 └─────────────────────► FPR (False Positive Rate)
     0                    1

Code:
from sklearn.metrics import roc_curve, auc
fpr, tpr, _ = roc_curve(y_true, y_scores)
plt.plot(fpr, tpr, label=f'AUC={auc(fpr, tpr):.2f}')
```

#### Comparaison d'Accuracy

```
       ▲ Accuracy (%)
     1 │
       │    ╭─╮
   0.8 ├─╮ │ │ ╭─╮
       │ │ │ │ │ │
   0.6 ├─┼─┼─┼─┼─┼──
       │ │ │ │ │ │
     0 └─┴─┴─┴─┴─┴───► Modèles
         RF SVM KNN

Code:
plt.bar(model_names, accuracies)
```

### B. Graphiques Interactifs (Recharts - Frontend)

```javascript
// BarChart: Comparaison métriques
<BarChart data={[
  { name: 'Random Forest', accuracy: 0.85, precision: 0.83 },
  { name: 'SVM', accuracy: 0.82, precision: 0.81 },
  { name: 'KNN', accuracy: 0.78, precision: 0.76 }
]}>
  <Bar dataKey="accuracy" fill="#3B82F6" />
  <Bar dataKey="precision" fill="#10B981" />
</BarChart>

// PieChart: Distribution des classes
<PieChart>
  <Pie
    data={[
      { name: 'Classe A', value: 65 },
      { name: 'Classe B', value: 35 }
    ]}
    cx="50%"
    cy="50%"
    label
  />
</PieChart>

// LineChart: Évolution de la performance
<LineChart data={trainingHistory}>
  <Line type="monotone" dataKey="loss" stroke="#EF4444" />
  <Line type="monotone" dataKey="accuracy" stroke="#10B981" />
</LineChart>
```

---

## 4️⃣ Flux Complet: Du Modèle à l'Affichage

### Scénario: Utilisateur entraîne un Random Forest

```
┌─────────────────────────────────────────────────┐
│ 1. FRONTEND: Utilisateur clique "Entraîner"     │
├─────────────────────────────────────────────────┤
│ const response = await modelAPI.trainModel({    │
│   model_type: 'random_forest',                  │
│   params: { n_estimators: 100 }                 │
│ })                                              │
└────────────┬────────────────────────────────────┘
             │ POST /api/models/train
             │ JSON: {model_type, params}
             ▼
┌─────────────────────────────────────────────────┐
│ 2. BACKEND: Backend entraîne le modèle          │
├─────────────────────────────────────────────────┤
│ model = MLModel('random_forest')                │
│ model.train(X_train, y_train)                   │
│ metrics = model.evaluate(X_test, y_test)        │
│ current_models['rf_v1'] = model                 │
│ mlflow.log_metrics(metrics)                     │
└────────────┬────────────────────────────────────┘
             │ JSON Response:
             │ {
             │   metrics: {
             │     accuracy: 0.85,
             │     precision: 0.83,
             │     ...
             │   }
             │ }
             ▼
┌─────────────────────────────────────────────────┐
│ 3. FRONTEND: Affiche les métriques              │
├─────────────────────────────────────────────────┤
│ <ModelResults modelName="rf_v1" />              │
│                                                 │
│ Affiche:                                        │
│ - Accuracy: 0.85 (card)                         │
│ - Precision: 0.83 (card)                        │
│ - etc...                                        │
└────────────┬────────────────────────────────────┘
             │ useEffect() déclenche appels API
             │ GET /visualize/confusion-matrix/rf_v1
             │ GET /visualize/roc-curve/rf_v1
             ▼
┌─────────────────────────────────────────────────┐
│ 4. BACKEND: Génère les images                   │
├─────────────────────────────────────────────────┤
│ visualizer.confusion_matrix_plot(...)           │
│  → figure_to_base64() → "data:image/png;base64"│
│                                                 │
│ visualizer.roc_curve_plot(...)                  │
│  → figure_to_base64() → "data:image/png;base64"│
└────────────┬────────────────────────────────────┘
             │ JSON Response: {
             │   image: "data:image/png;base64,..."
             │ }
             ▼
┌─────────────────────────────────────────────────┐
│ 5. FRONTEND: Affiche les images                 │
├─────────────────────────────────────────────────┤
│ <img src={confusionMatrixImage} alt="CM" />    │
│                                                 │
│ RÉSULTAT FINAL:                                 │
│ ┌─────────────────────────────────────────┐    │
│ │ Matrice de Confusion                    │    │
│ │                                         │    │
│ │  [Base64 Image Rendered Here]           │    │
│ │                                         │    │
│ │       Classe 0  Classe 1                │    │
│ │    ╔──────────────────────╗             │    │
│ │    ║  45    5             ║             │    │
│ │    ║        42   8        ║             │    │
│ │    ╚──────────────────────╝             │    │
│ └─────────────────────────────────────────┘    │
└─────────────────────────────────────────────────┘
```

---

## 5️⃣ Dépendances Clés pour Visualisation

### Backend

```python
# requirements.txt (extraits importants)

# Génération graphiques
matplotlib==3.7.2       # Base des plots
seaborn==0.12.2        # Heatmaps, styles
plotly==5.16.1         # Graphiques interactifs

# ML Metrics
scikit-learn==1.3.0    # confusion_matrix, roc_curve, metrics

# Encodage images
Pillow==9.5.0          # Image processing (optionnel)

# Encoding Base64
# Standard library: base64, io
```

### Frontend

```json
{
  "dependencies": {
    "recharts": "2.9.0", // Graphiques interactifs
    "axios": "1.4.0", // Requêtes API
    "react": "18.2.0" // Framework
  }
}
```

---

## 6️⃣ Code Complet: Exemple Pratique

### Backend: Endpoint Complet

```python
# backend/app.py

from flask import Flask, jsonify
from sklearn.metrics import confusion_matrix, roc_curve, auc
import matplotlib.pyplot as plt
import seaborn as sns
import base64
import io

app = Flask(__name__)

# Variables globales (en mémoire)
current_models = {}  # {name: trained_model}
current_processor = None  # DataProcessor with X_test, y_test

@app.route('/api/visualize/confusion-matrix/<model_name>', methods=['GET'])
def get_confusion_matrix(model_name):
    """
    Retourne la matrice de confusion en Base64
    """
    try:
        # Récupérer le modèle
        model = current_models[model_name]

        # Prédictions
        y_pred = model.predict(current_processor.X_test)

        # Figure Matplotlib
        fig, ax = plt.subplots(figsize=(8, 6))
        cm = confusion_matrix(current_processor.y_test, y_pred)

        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax)
        ax.set_title(f'Matrice de Confusion - {model_name}')
        ax.set_ylabel('Réel')
        ax.set_xlabel('Prédiction')

        # Convertir en Base64
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', dpi=100)
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.read()).decode()
        plt.close(fig)

        return jsonify({
            'status': 'success',
            'image': f'data:image/png;base64,{img_base64}'
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400
```

### Frontend: Component Complet

```jsx
// frontend/src/components/VisualizationDisplay.jsx

import React, { useState, useEffect } from "react";
import axios from "axios";

const VisualizationDisplay = ({ modelName }) => {
  const [images, setImages] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchVisualizations = async () => {
      try {
        setLoading(true);

        // Appel 1: Matrice de confusion
        const cmResponse = await axios.get(
          `http://localhost:5000/api/visualize/confusion-matrix/${modelName}`,
        );

        // Appel 2: Courbe ROC
        const rocResponse = await axios.get(
          `http://localhost:5000/api/visualize/roc-curve/${modelName}`,
        );

        // Stocker les images
        setImages({
          confusionMatrix: cmResponse.data.image,
          rocCurve: rocResponse.data.image,
        });

        setLoading(false);
      } catch (err) {
        setError(err.message);
        setLoading(false);
      }
    };

    if (modelName) {
      fetchVisualizations();
    }
  }, [modelName]);

  if (loading) return <div>Chargement des visualisations...</div>;
  if (error) return <div>Erreur: {error}</div>;

  return (
    <div className="grid grid-cols-2 gap-4">
      {/* Image 1: Base64 */}
      <div className="border rounded-lg p-4">
        <h3 className="font-bold mb-2">Matrice de Confusion</h3>
        {images.confusionMatrix && (
          <img
            src={images.confusionMatrix}
            alt="Confusion Matrix"
            className="max-w-full"
          />
        )}
      </div>

      {/* Image 2: Base64 */}
      <div className="border rounded-lg p-4">
        <h3 className="font-bold mb-2">Courbe ROC</h3>
        {images.rocCurve && (
          <img src={images.rocCurve} alt="ROC Curve" className="max-w-full" />
        )}
      </div>
    </div>
  );
};

export default VisualizationDisplay;
```

---

## 7️⃣ Format Base64 Expliqué

```
┌────────────────────────────────────────────────────────┐
│ PNG Brut:                                              │
│ [Bytes binaires: 89 50 4E 47 0D 0A 1A 0A ...]          │
└────────────────────────────────────────────────────────┘

                         ↓ Encoder en Base64

┌────────────────────────────────────────────────────────┐
│ String Base64:                                         │
│ iVBORw0KGgoAAAANSUhEUgAAAAUA...                      │
└────────────────────────────────────────────────────────┘

                    ↓ Ajouter Header MIME

┌────────────────────────────────────────────────────────┐
│ Data URL (format HTML):                                │
│ data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAUA... │
└────────────────────────────────────────────────────────┘

                     ↓ Utiliser dans HTML

┌────────────────────────────────────────────────────────┐
│ <img src="data:image/png;base64,iVBORw0K..." />       │
│                                                        │
│ ✓ Pas besoin du serveur pour servir l'image           │
│ ✓ Tout est dans le JSON                               │
│ ✓ Compatible avec tous les navigateurs                │
└────────────────────────────────────────────────────────┘
```

---

## 8️⃣ Tracer les Appels API

Pour déboguer, ouvrez **DevTools** (F12) et aller à l'onglet **Network**:

```
GET http://localhost:5000/api/visualize/confusion-matrix/rf_v1
Status: 200
Response:
{
  "status": "success",
  "image": "data:image/png;base64,iVBORw0KGgoAAAA..."
}

Size: 50 KB (image encodée)
Time: 200 ms (génération + encodage)

┌─ Frontend reçoit le JSON
│
├─ Extrait .image
│
├─ Passe à <img src={...} />
│
└─ Navigateur affiche l'image PNG
```

---

## 9️⃣ Checklist: Visualisations Fonctionnelles

- [x] Backend entraîne modèles et stocke en mémoire
- [x] Backend génère graphiques avec Matplotlib/Seaborn
- [x] Backend encode images en Base64
- [x] Backend retourne URLs dans JSON
- [x] Frontend reçoit URLs Base64
- [x] Frontend affiche images dans HTML
- [x] Recharts affiche graphiques interactifs
- [ ] WebSockets pour real-time updates (future)
- [ ] Cache d'images pour performances (future)

---

## 🔟 Troubleshooting

### Problème: Image blanche ou cassée

**Cause**: Erreur lors de la génération
**Solution**: Vérifier les logs du backend pour l'exception

### Problème: API timeout

**Cause**: Génération d'image trop lente
**Solution**: Réduire DPI ou utiliser Plotly au lieu de Matplotlib

### Problème: CORS error

**Cause**: Frontend port 3000, Backend port 5000
**Solution**: Vérifier `CORS(app)` dans Flask app.py

---

**✅ Vous avez maintenant la chaîne complète: Entraîner → Générer → Afficher!**

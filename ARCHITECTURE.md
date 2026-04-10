# Architecture Complète du Projet ML Interface

## 📐 Vue d'ensemble Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     CLIENT (Frontend)                            │
│                    React + Tailwind CSS                          │
├─────────────────────────────────────────────────────────────────┤
│  Pages:                                                           │
│  - Dashboard (Accueil)                                           │
│  - Data Explorer (Exploration données)                           │
│  - Model Training (Entraînement)                                 │
│  - Model Comparison (Comparaison)                                │
│  - Visualizations (Graphiques)                                   │
│  - Experiments History (Historique)                              │
└────────────────┬───────────────────────────────────────────────┘
                 │ REST API Calls (HTTP/JSON)
┌────────────────▼───────────────────────────────────────────────┐
│                   API GATEWAY / CORS                             │
└────────────────┬───────────────────────────────────────────────┘
                 │
┌────────────────▼───────────────────────────────────────────────┐
│                  Backend (Flask)                                 │
│              Port: 5000                                          │
├─────────────────────────────────────────────────────────────────┤
│  Endpoints:                                                       │
│  /api/data/* (Upload, Preview, Prepare)                          │
│  /api/models/* (Train, Compare, Save, Load)                      │
│  /api/tune/* (Hyperparameter Tuning)                             │
│  /api/visualize/* (Generate Charts)                              │
│  /api/experiments/* (Track Experiments)                          │
└────────────────┬───────────────────────────────────────────────┘
                 │
      ┌──────────┴──────────┬──────────────┬─────────────┐
      │                     │              │             │
┌─────▼──────┐  ┌──────────▼──┐  ┌───────▼────┐  ┌────▼──────┐
│   Data      │  │   ML Models  │  │ Visualizer │  │  MLflow   │
│ Processor   │  │ scikit-learn │  │ Matplotlib │  │  Tracking │
└─────┬──────┘  └──────┬───────┘  │  Plotly    │  └───────────┘
      │                │          └────────────┘
┌─────▼────────────────▼──────────────────────────┐
│        Stockage Local                            │
│  - data/ (CSV files)                             │
│  - models/ (.joblib files)                       │
│  - plots/ (PNG images)                           │
│  - results/ (JSON outputs)                       │
└───────────────────────────────────────────────┘
```

## 🏗️ Architecture en Couches

### Couche 1: Frontend (React)

```
src/
├── components/
│   ├── DataExplorer.jsx      # Exploration et aperçu des données
│   ├── ModelSelector.jsx      # Sélection des algorithmes
│   ├── TrainingPanel.jsx      # Panneau d'entraînement
│   ├── HyperparmeterTuning.jsx# Configuration des hyperparamètres
│   ├── ModelComparison.jsx    # Comparaison des modèles
│   └── Visualizations.jsx     # Affichage des graphiques
├── pages/
│   ├── Dashboard.jsx          # Accueil
│   ├── DataPage.jsx           # Gestion des données
│   ├── TrainingPage.jsx       # Entraînement
│   ├── ResultsPage.jsx        # Résultats
│   └── ExperimentsPage.jsx    # Historique
├── services/
│   └── apiClient.js           # Client API (axios/fetch)
├── utils/
│   ├── chartHelper.js         # Formatage des graphiques
│   └── dataFormatter.js       # Formatage des données
└── styles/
    └── tailwind.config.js     # Configuration Tailwind
```

### Couche 2: Backend (Flask)

```
backend/
├── Core Application
│   ├── app.py                 # Application Flask
│   ├── config.py              # Configuration
│   └── __init__.py            # Initialisation
├── API Routes
│   ├── routes/
│   │   ├── data_routes.py     # Routes données
│   │   ├── model_routes.py    # Routes modèles
│   │   ├── tuning_routes.py   # Routes tuning
│   │   ├── viz_routes.py      # Routes visualisation
│   │   └── ops_routes.py      # Routes MLOps
│   └── app.py (routes intégrées actuellement)
├── Business Logic
│   ├── data_processor.py      # Traitement données
│   ├── ml_model.py            # Modèles ML
│   └── visualizer.py          # Visualisations
└── Infrastructure
    ├── config.py              # Configuration
    ├── mlflow setup           # Tracking
    └── docker setup           # Containerization
```

### Couche 3: Base de Données (Optionnel)

```
Database (PostgreSQL recommended for production)
├── Users (Authentification)
├── Datasets (Métadonnées)
├── Models (Modèles entraînés)
├── Experiments (Historique)
└── Results (Résultats)
```

## 🔌 Points de Connexion Frontend-Backend

### 1. Client API (axiox/fetch)

```javascript
// src/services/apiClient.js
const API_BASE_URL = "http://localhost:5000/api";

export const apiClient = {
  // Data
  getDataPreview: () => fetch(`${API_BASE_URL}/data/preview`),
  prepareData: (payload) =>
    fetch(`${API_BASE_URL}/data/prepare`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Models
  getAvailableModels: () => fetch(`${API_BASE_URL}/models/available`),
  trainModel: (payload) =>
    fetch(`${API_BASE_URL}/models/train`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
  compareModels: (payload) =>
    fetch(`${API_BASE_URL}/models/compare`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  // Visualizations
  getConfusionMatrix: (modelName) =>
    fetch(`${API_BASE_URL}/visualize/confusion-matrix/${modelName}`),
  getModelComparison: (payload) =>
    fetch(`${API_BASE_URL}/visualize/model-comparison`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),
};
```

### 2. Intégration des Images Base64

```javascript
// Component React pour afficher une visualisation
import { useState, useEffect } from "react";

export function ConfusionMatrixVisualization({ modelName }) {
  const [image, setImage] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiClient
      .getConfusionMatrix(modelName)
      .then((res) => res.json())
      .then((data) => {
        setImage(data.image); // Base64 image from backend
        setLoading(false);
      });
  }, [modelName]);

  return loading ? (
    <div>Chargement...</div>
  ) : (
    <img src={image} alt="Matrice de confusion" />
  );
}
```

## 📦 Dépendances par Couche

### Frontend (Node.js/npm)

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.14.0",
    "axios": "^1.4.0",
    "tailwindcss": "^3.3.0",
    "@mui/material": "^5.14.0",
    "recharts": "^2.9.0",
    "plotly.js-react": "^2.16.0",
    "redux": "^4.2.1",
    "react-redux": "^8.1.2"
  },
  "devDependencies": {
    "vite": "^4.4.0",
    "@vitejs/plugin-react": "^4.0.0",
    "tailwindcss": "^3.3.0",
    "postcss": "^8.4.25"
  }
}
```

### Backend (Python/pip)

```
# Production
Flask==2.3.3
Flask-CORS==4.0.0
pandas==2.0.3
numpy==1.24.3
scikit-learn==1.3.0
matplotlib==3.7.2
seaborn==0.12.2
joblib==1.3.1
mlflow==2.7.0
optuna==3.13.0
xgboost==1.7.6
plotly==5.16.1
python-dotenv==1.0.0

# Production Server
gunicorn==21.2.0
psycopg2-binary==2.9.7  # PostgreSQL

# Development
pytest==7.4.0
black==23.7.0
flake8==6.0.0
```

## 🔄 Flux de Données Complet

### Scénario: Entraînement d'un modèle

```
Frontend                          Backend                      Storage
  │
  │─ 1. Upload CSV ─────────────────────────→ /api/data/preview
  │                                 ↓
  │← 2. Retour aperçu ◄─────────── DataFrame preview
  │
  │─ 3. Préparer données ────────────────────→ /api/data/prepare
  │   { target: "G3", test_size: 0.2 }
  │                                 ↓
  │                        Train-test split
  │                        Feature scaling
  │← 4. Confirmation ◄──────────── Shape info
  │
  │─ 5. Sélectionner modèle ────────────────→ /api/models/available
  │                                 ↓
  │← 6. Liste modèles ◄─────────── [svm, rf, knn, ...]
  │
  │─ 7. Entraîner modèle ───────────────────→ /api/models/train
  │   { model_type: "rf", params: {...} }
  │                                 ↓
  │                        model.fit(X_train, y_train)
  │                        metrics = model.evaluate(X_test, y_test)
  │                        mlflow.log_metrics()
  │                                 ├─→ models/rf_model.joblib
  │                                 └─→ mlruns/metrics.json
  │← 8. Métriques ◄───────────── {accuracy: 0.85, f1: 0.82, ...}
```

## 📊 Flux de Visualisation

### Génération de Graphiques

```
Frontend (React)
    │
    ├─ Composant: <ConfusionMatrixVisualization>
    │       │
    │       └─ Appel: GET /api/visualize/confusion-matrix/model_name
    │
    ↓
Backend (Flask)
    │
    ├─ GET /api/visualize/confusion-matrix/<name>
    │   ├─ model = current_models[name]
    │   ├─ predictions = model.predict(X_test)
    │   └─ visualizer = Visualizer()
    │       ├─ fig = visualizer.confusion_matrix_plot(y_test, predictions)
    │       └─ img_base64 = visualizer.figure_to_base64(fig)
    │
    ↓
Réponse JSON
    {
      "status": "success",
      "image": "data:image/png;base64,iVBORw0KGgoAAAA..."
    }

    ↓
Frontend (React)
    │
    ├─ <img src={data.image} />
    │
    └─ Affichage utilisateur ✓
```

## 🎨 Interfaces Principales

### 1. Dashboard (Accueil)

```
┌─────────────────────────────────────┐
│  ML Interface - Dashboard           │
├─────────────────────────────────────┤
│ ┌───────────────────────────────┐   │
│ │ State: Data Ready ✓           │   │
│ │ Models Trained: 3             │   │
│ │ Experiments: 5                │   │
│ └───────────────────────────────┘   │
│                                     │
│ [Upload Data] [Explore] [Train]     │
│                                     │
│ Recent Models:                      │
│ - RF Model v1      (Acc: 0.85)      │
│ - SVM Model v1     (Acc: 0.82)      │
│ - KNN Model v1     (Acc: 0.78)      │
└─────────────────────────────────────┘
```

### 2. Data Explorer

```
┌────────────────────────────────────────┐
│  Data Explorer                         │
├────────────────────────────────────────┤
│ Dataset: student-mat.csv (395 rows)   │
│                                        │
│ Columns: 33                            │
│ Target: G3 (Final Grade)               │
│                                        │
│ Preview:                               │
│ ┌──────────────────────────────────┐   │
│ │ school│sex│age│absences│G1│G2│G3│   │
│ ├──────────────────────────────────┤   │
│ │ GP    │F  │18 │4       │13│11│11│   │
│ │ GP    │M  │17 │10      │12│14│10│   │
│ │ GP    │M  │15 │2       │14│11│14│   │
│ └──────────────────────────────────┘   │
│                                        │
│ [Download CSV] [Prepare Data]         │
└────────────────────────────────────────┘
```

### 3. Model Training

```
┌────────────────────────────────────────┐
│  Model Training                        │
├────────────────────────────────────────┤
│ Select Algorithm:                      │
│ ☐ SVM ☐ Random Forest ☑ KNN           │
│                                        │
│ Hyperparameters:                       │
│ n_neighbors: [5  ◄──●──→  15]         │
│ weights: ◯ uniform ◉ distance         │
│                                        │
│ [Auto Tune] [Train] [Reset]          │
│                                        │
│ Training Progress:                     │
│ ████████████░░░░░░░░ 60%              │
│                                        │
│ Status: Training...                    │
└────────────────────────────────────────┘
```

### 4. Results & Visualizations

```
┌────────────────────────────────────────┐
│  Model Results - KNN Model v1          │
├────────────────────────────────────────┤
│                                        │
│ Metrics:                               │
│ ┌──────┬──────┬───────┬────────┬──────┐
│ │Acc   │Prec  │Recall │F1      │AUC   │
│ │0.82  │0.80  │0.81   │0.805   │0.88  │
│ └──────┴──────┴───────┴────────┴──────┘
│                                        │
│ ┌──────────────────┐  ┌──────────────┐│
│ │ Confusion Matrix │  │  ROC Curve   ││
│ │   ┌───┬───┐     │  │              ││
│ │   │TP │FN │     │  │    ╱╱╱       ││
│ │   ├───┼───┤     │  │  ╱╱         ││
│ │   │FP │TN │     │  │╱┐            ││
│ │   └───┴───┘     │  │               ││
│ └──────────────────┘  └──────────────┘│
│                                        │
│ [Save Model] [Download] [Compare...]  │
└────────────────────────────────────────┘
```

## 🚀 Déploiement Architecture

### Développement (Local)

```
Frontend (npm start)     Backend (python app.py)
http://localhost:3000   http://localhost:5000
        │                        │
        └────── CORS ────────────┘
```

### Production (Docker)

```
┌─────────────────────────────────────┐
│      Docker Network                  │
├─────────────────────────────────────┤
│                                     │
│ ┌─────────────┐  ┌──────────────┐  │
│ │   Nginx     │  │  Backend     │  │
│ │ (Reverse    │  │  Flask       │  │
│ │  Proxy)     │◄─►  Port 5000   │  │
│ │ Port 80/443 │  │  Gunicorn    │  │
│ └─────────────┘  └──────────────┘  │
│       ▲                   │         │
│       │                   ▼         │
│    Clients          ┌──────────────┐│
│                     │  PostgreSQL  ││
│                     │  Database    ││
│                     └──────────────┘│
│                                     │
│ ┌──────────────────────────────────┐│
│ │      MLflow Tracking             ││
│ │      Port 5001                   ││
│ └──────────────────────────────────┘│
│                                     │
└─────────────────────────────────────┘
```

## 📋 Checklist d'Intégration

- [ ] **Frontend Setup**
  - [ ] Créer projet React avec Vite
  - [ ] Installer dépendances (axios, recharts, tailwind)
  - [ ] Créer structure dossiers components/pages/services
  - [ ] Mettre en place apiClient
  - [ ] Créer composants principaux

- [ ] **API Integration**
  - [ ] Tester endpoints avec Postman/Insomnia
  - [ ] Configurer CORS dans Flask
  - [ ] Implémenter pagination pour les données
  - [ ] Ajouter authentification (JWT)

- [ ] **Visualizations**
  - [ ] Créer composants Recharts/Plotly
  - [ ] Implémenter affichage images base64
  - [ ] Ajouter options de téléchargement

- [ ] **Database**
  - [ ] Configurer PostgreSQL (production)
  - [ ] Créer schémas tables
  - [ ] Implémenter ORM (SQLAlchemy)
  - [ ] Ajouter migrations (Alembic)

- [ ] **DevOps**
  - [ ] Configurer Docker Compose complet
  - [ ] Ajouter SSL/HTTPS
  - [ ] Implémenter CI/CD
  - [ ] Configurer monitoring

## 🔐 Sécurité Architecture

```
Frontend                Backend              DB
   │                      │                  │
   ├─ Validation ────────→ Validation ──────→ Validate
   │  Input             Input                Input
   │
   ├─ Token (JWT) ──────→ Verify ───────────→ Check
   │  Authorization      Auth                Auth
   │
   └─ HTTPS only        HTTPS only          Encrypt
```

---

**Prochaines étapes**: Veux-tu que je crée la structure frontend complète avec React, ou que je détaille une partie spécifique?

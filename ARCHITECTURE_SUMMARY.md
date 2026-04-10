# 📊 Architecture ML Interface - Résumé Complet

## 🎯 Vue Globale du Projet

```
student-mla-project/
├── backend/              # API Flask + ML Models
│   ├── app.py            # 25+ endpoints REST
│   ├── ml_model.py       # 6 algorithmes ML
│   ├── visualizer.py     # Génération graphiques
│   └── requirements.txt   # Dépendances Python
│
├── frontend/             # Interface React
│   ├── src/
│   │   ├── pages/        # 5 pages principales
│   │   ├── components/   # Composants réutilisables
│   │   └── services/     # Client API
│   └── package.json      # Dépendances Node
│
└── docs/
    ├── ARCHITECTURE.md   # Vue d'ensemble
    └── INTEGRATION_GUIDE.md # Guide complet
```

---

## 🏗️ Architecture en 3 Couches

### Couche 1: Présentation (React)

```
┌─────────────────────────────────┐
│     Interface Utilisateur         │
├─────────────────────────────────┤
│ Dashboard    Data Explorer        │
│ Training     Comparison           │
│ Experiments  Results              │
└────────────┬────────────────────┘
             │
          (Axios)
             │
```

### Couche 2: Application (Flask)

```
┌─────────────────────────────────┐
│       API REST (Flask)            │
├─────────────────────────────────┤
│ /api/data/*     (Upload, Preview)│
│ /api/models/*   (Train, Compare) │
│ /api/tune/*     (Hyperparameter) │
│ /api/visualize/ (Charts Export)  │
│ /api/experiments/ (MLOps Track)  │
└────────────┬────────────────────┘
             │
           (Python)
             │
```

### Couche 3: Logique (ML + Storage)

```
┌─────────────────────────────────┐
│   Machine Learning & Storage      │
├─────────────────────────────────┤
│ scikit-learn    DataProcessor     │
│ Models          Visualizer        │
│ Files (.joblib) MLflow Tracking   │
└─────────────────────────────────┘
```

---

## 📦 Dépendances Par Technologie

### Backend (Python 3.8+)

**Production (13 packages)**

```
Flask==2.3.3
scikit-learn==1.3.0
pandas==2.0.3
numpy==1.24.3
matplotlib==3.7.2
seaborn==0.12.2
plotly==5.16.1
mlflow==2.7.0
optuna==3.13.0
xgboost==1.7.6
joblib==1.3.1
Flask-CORS==4.0.0
python-dotenv==1.0.0
```

**Développement (8+ packages)**

```
pytest, black, flake8, ipython, mypy, ...
```

### Frontend (Node.js 16+)

**Production (8 packages)**

```
react@18.2.0
react-dom@18.2.0
react-router-dom@6.14.0
axios@1.4.0
recharts@2.9.0
react-icons@4.11.0
tailwindcss@3.3.0
classnames@2.3.2
```

**Développement (4+ packages)**

```
vite, eslint, prettier, autoprefixer, postcss
```

---

## 🔄 Flux de Données: Du Modèle ML à la Visualisation

### Cycle Complet: Entrainer → Visualiser → Comparer

```
1. PRÉPARATION DES DONNÉES
   ┌─────────────────────────────┐
   │ Frontend: TrainingPage      │
   │ - Sélectionner colonne cible│
   │ - Définir test_size (0.2)   │
   │ - Cliquer "Préparer"        │
   └──────────────┬──────────────┘
                  │ POST /api/data/prepare
                  ├─ target_column: "G3"
                  ├─ test_size: 0.2
                  └─ scale: true
                  ▼
   ┌─────────────────────────────┐
   │ Backend: DataProcessor      │
   │ - Charger CSV               │
   │ - Vérifier colonnes         │
   │ - Encoder variables         │
   │ - Découper train/test       │
   │ - Normaliser (StandardScaler)
   └──────────────┬──────────────┘
                  │ Response
                  ├─ X_train_shape: [316, 32]
                  ├─ X_test_shape: [79, 32]
                  └─ feature_names: [...]
                  ▼
   ┌─────────────────────────────┐
   │ Frontend: État mise à jour  │
   │ Data Ready = True           │
   │ Passer à Étape 2            │
   └─────────────────────────────┘

2. ENTRAÎNEMENT DU MODÈLE
   ┌─────────────────────────────┐
   │ Frontend: ModelSelector     │
   │ - Choisir algorithme        │
   │ - Ajuster hyperparamètres   │
   │ - Cliquer "Entraîner"       │
   └──────────────┬──────────────┘
                  │ POST /api/models/train
                  ├─ model_type: "random_forest"
                  ├─ params: {n_estimators: 100}
                  └─ name: "rf_v1"
                  ▼
   ┌─────────────────────────────┐
   │ Backend: MLModel            │
   │ - Créer instance modèle     │
   │ - Fit sur X_train, y_train  │
   │ - Prédire sur X_test        │
   │ - Calculer métriques        │
   │   • Accuracy                │
   │   • Precision, Recall       │
   │   • F1-Score                │
   │   • ROC-AUC                 │
   │ - Logger dans MLflow        │
   └──────────────┬──────────────┘
                  │ Response
                  ├─ model_id: "rf_v1"
                  ├─ metrics: {
                  │   accuracy: 0.85,
                  │   precision: 0.83,
                  │   recall: 0.82,
                  │   f1_score: 0.82,
                  │   roc_auc: 0.91,
                  │   confusion_matrix: [[...]]
                  │ }
                  └─ status: "success"
                  ▼
   ┌─────────────────────────────┐
   │ Frontend: ModelResults      │
   │ - Afficher métriques        │
   │ - Afficher cartes metriques │
   │ - Passer à Étape 3          │
   └─────────────────────────────┘

3. VISUALISATION DES RÉSULTATS
   ┌─────────────────────────────┐
   │ Frontend: ModelResults      │
   │ - Composant affiche métriques
   │ - Appelle /visualize/cm     │
   └──────────────┬──────────────┘
                  │ GET /api/visualize/confusion-matrix/rf_v1
                  │
   ┌─────────────┴──────────────┐
   │ Backend: Visualizer        │
   │ - Récupérer modèle en cache│
   │ - Prédictions: model.predict
   │ - Matrice: confusion_matrix│
   │ - Plot avec Matplotlib     │
   │ - Convertir en PNG         │
   │ - Encoder en Base64        │
   └──────────────┬──────────────┘
                  │ Response
                  ├─ image: "data:image/png;base64,..."
                  └─ status: "success"
                  ▼
   ┌─────────────────────────────┐
   │ Frontend: Affichage Image   │
   │ <img src={base64Image} />   │
   │ + Recharts pour métriques   │
   │ + BarChart, PieChart        │
   └─────────────────────────────┘

4. COMPARAISON DE MODÈLES
   ┌─────────────────────────────┐
   │ Frontend: ModelComparison   │
   │ - Checkbox modèles à comparer
   │ - Choisir métrique          │
   │ - Cliquer "Comparer"        │
   └──────────────┬──────────────┘
                  │ POST /api/models/compare
                  ├─ model_names: ["rf_v1", "svm_v1", "knn_v1"]
                  └─ metric: "accuracy"
                  ▼
   ┌─────────────────────────────┐
   │ Backend: Comparaison        │
   │ - Récupérer tous les modèles
   │ - Extraire métriques        │
   │ - Assembler comparaison     │
   └──────────────┬──────────────┘
                  │ Response
                  ├─ comparison: {
                  │   rf_v1: {accuracy: 0.85, ...},
                  │   svm_v1: {accuracy: 0.82, ...},
                  │   knn_v1: {accuracy: 0.78, ...}
                  │ }
                  └─ status: "success"
                  ▼
   ┌─────────────────────────────┐
   │ Frontend: Visualisation     │
   │ - Recharts BarChart         │
   │ - Comparaison côte à côte   │
   │ - Appel /visualize/comparison
   │ - Affichage image Backend   │
   │ - Tableau détaillé          │
   └─────────────────────────────┘
```

---

## 📊 Types de Visualisations

### 1. Métriques en Temps Réel (Recharts - Frontend)

```javascript
// BarChart: Comparaison d'accuracy
<BarChart data={[
  { name: 'RF', accuracy: 85 },
  { name: 'SVM', accuracy: 82 },
  { name: 'KNN', accuracy: 78 }
]}>
  <Bar dataKey="accuracy" fill="#3B82F6" />
</BarChart>

// PieChart: Distribution des prédictions
<PieChart>
  <Pie data={metricsData} />
</PieChart>
```

### 2. Graphiques Générés par Backend (Matplotlib → Base64)

```python
# Matrice de Confusion
fig, ax = plt.subplots()
sns.heatmap(confusion_matrix(y_test, pred), annot=True, ax=ax)
img_base64 = figure_to_base64(fig)  # Convertir

# ROC Curve
plt.plot(fpr, tpr, label=f'AUC = {roc_auc:.2f}')
img_base64 = figure_to_base64(fig)

# Comparaison des modèles
plt.bar(model_names, scores)
img_base64 = figure_to_base64(fig)
```

### 3. Affichage dans le Frontend

```jsx
// Images Base64 du Backend
<img src={confusionMatrixImage} alt="CM" />

// Graphiques Recharts
<ResponsiveContainer>
  <BarChart data={data}>
    <Bar dataKey="metric" />
  </BarChart>
</ResponsiveContainer>
```

---

## 🎲 6 Algorithmes ML Supportés

| Algorithme              | Cas d'Usage                       | Hyperparamètres              | Temps       |
| ----------------------- | --------------------------------- | ---------------------------- | ----------- |
| **SVM**                 | Classification binaire/multiclass | C, kernel, gamma             | Moyen       |
| **Random Forest**       | Classification générale           | n_estimators, max_depth      | Moyen       |
| **KNN**                 | Non-linéaire, petits datasets     | n_neighbors, weights         | Rapide      |
| **Logistic Regression** | Linéaire, interprétabilité        | C, solver                    | Très Rapide |
| **Neural Network**      | Patterns complexes                | hidden_layers, learning_rate | Lent        |
| **Gradient Boosting**   | Haute précision                   | n_estimators, learning_rate  | Lent        |

---

## 🚀 Démarrage Rapide

### Terminal 1: Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python app.py
# ✓ Running on http://127.0.0.1:5000
```

### Terminal 2: Frontend

```bash
cd frontend
npm install
npm run dev
# ✓ Local:   http://localhost:3000
```

### Terminal 3: MLflow (Optional)

```bash
cd backend
mlflow ui
# ✓ http://localhost:5000
```

---

## 🔌 Points d'Intégration Clés

### 1. Client API (src/services/apiClient.js)

```javascript
// Centralise tous les appels API
export const dataAPI = { getPreview, prepareData, ... }
export const modelAPI = { trainModel, compareModels, ... }
export const vizAPI = { getConfusionMatrix, ... }
```

### 2. Images Base64

```javascript
// Backend retourne: "data:image/png;base64,..."
// Frontend: <img src={imageData} />
```

### 3. Stockage Sessionnel

```python
# Backend stocke en mémoire (RAM)
current_processor = None  # DataProcessor instance
current_models = {}       # {name: MLModel}
current_experiment_history = []
```

### 4. MLflow Tracking

```python
# Backend log automatiquement:
mlflow.log_params(params)
mlflow.log_metrics(metrics)
mlflow.set_tag('model_type', type)
```

---

## 📈 Métriques et Performances

### Métriques Calculées

- **Accuracy**: (TP + TN) / Total
- **Precision**: TP / (TP + FP)
- **Recall**: TP / (TP + FN)
- **F1-Score**: 2 × (Precision × Recall) / (Precision + Recall)
- **ROC-AUC**: Area Under Receiver Operating Characteristic Curve
- **Confusion Matrix**: TN, FP, FN, TP

### Temps d'Exécution Estimés

| Opération          | Temps  |
| ------------------ | ------ |
| Charger CSV        | < 1s   |
| Préparer données   | 1-2s   |
| Entraîner SVM      | 2-5s   |
| Entraîner RF       | 3-7s   |
| Générer graphiques | < 1s   |
| Tuning (10 trials) | 30-60s |

---

## 🔐 Sécurité

**Développement**: CORS activé pour localhost
**Production**:

- [ ] Ajouter JWT authentication
- [ ] HTTPS/SSL
- [ ] Valider toutes les entrées
- [ ] Rate limiting
- [ ] CORS restrictif

---

## 🚢 Déploiement Production

### Docker Compose Complet

```yaml
version: "3.8"
services:
  backend:
    build: ./backend
    ports: ["5000:5000"]
    environment:
      - FLASK_ENV=production

  frontend:
    build: ./frontend
    ports: ["80:3000"]
    depends_on:
      - backend

  mlflow:
    image: ghcr.io/mlflow/mlflow:v2.7.0
    ports: ["5001:5000"]
```

### Build et Lancement

```bash
docker-compose up -d
# Backend: http://localhost:5000
# Frontend: http://localhost:80
# MLflow: http://localhost:5001
```

---

## ✅ Checklist d'Architecture

- [x] Backend: 25+ endpoints Flask
- [x] Frontend: 5 pages React
- [x] Intégration: API Client centralisé
- [x] ML Models: 6 algorithmes
- [x] Visualisations: Matplotlib + Recharts
- [x] MLOps: MLflow tracking
- [x] Docker: Compose support complet
- [x] Documentation: ARCHITECTURE + INTEGRATION_GUIDE
- [x] Dépendances: Complètes et testées
- [ ] Tests: À ajouter (pytest, jest)
- [ ] Authentication: À implémenter (JWT)
- [ ] Database: PostgreSQL (production)

---

## 📚 Ressources

### Documentation

- [Flask](https://flask.palletsprojects.com/)
- [React](https://react.dev)
- [scikit-learn](https://scikit-learn.org/)
- [Tailwind CSS](https://tailwindcss.com)
- [MLflow](https://mlflow.org)

### Guides

- `ARCHITECTURE.md` - Vue globale
- `INTEGRATION_GUIDE.md` - Intégration complète
- `backend/README.md` - API détaillée
- `frontend/README.md` - Guide React

---

## 🎯 Prochaines Étapes

1. **Court Terme** (1-2 jours)
   - Tester l'intégration locale
   - Valider tous les endpoints
   - Vérifier les visualisations

2. **Moyen Terme** (1-2 semaines)
   - Ajouter authentication
   - PostgreSQL + ORM
   - Tests unitaires + CI/CD

3. **Long Terme** (1-2 mois)
   - Feature engineering avancée
   - Explainability (SHAP/LIME)
   - Real-time monitoring
   - AutoML integration

---

**🎉 Votre architecture ML complète est prête! Commencez par le Quick Start!**

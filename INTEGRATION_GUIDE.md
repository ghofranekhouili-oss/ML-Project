# Guide Complet: Architecture Frontend-Backend Intégrée

## 📋 Table des Matières

1. [Architecture Globale](#architecture-globale)
2. [Configuration Backend](#configuration-backend)
3. [Configuration Frontend](#configuration-frontend)
4. [Intégration API](#intégration-api)
5. [Déploiement](#déploiement)
6. [Troubleshooting](#troubleshooting)

---

## Architecture Globale

### Vue d'ensemble

```
┌─────────────────────────────────────────────────────────┐
│                   CLIENT (React)                         │
│                 http://localhost:3000                    │
├─────────────────────────────────────────────────────────┤
│ - Dashboard                                              │
│ - Data Explorer                                          │
│ - Model Training (Multi-step)                            │
│ - Model Comparison                                       │
│ - Experiments History                                    │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ axios/fetch HTTP Requests
                     │ JSON Response + Base64 Images
                     │
┌────────────────────▼────────────────────────────────────┐
│                Backend (Flask)                           │
│              http://localhost:5000                       │
├─────────────────────────────────────────────────────────┤
│ - 25+ Endpoints                                          │
│ - Data Management                                        │
│ - ML Model Training                                      │
│ - Hyperparameter Tuning                                  │
│ - Visualizations                                         │
│ - MLOps Tracking                                         │
└────────────────────┬────────────────────────────────────┘
                     │
      ┌──────────────┼──────────────┬──────────────┐
      │              │              │              │
   Models         Data          Plots          MLflow
  (.joblib)     (CSV)           (PNG)          (Tracking)
```

### Flux de Communication

```
Frontend                          Backend
    │                               │
    ├─ GET /api/health ────────────>│ Health Check
    │<──────── {status: "success"} ◄┤
    │
    ├─ GET /api/data/preview ───────>│ Load CSV
    │<──── {shape, columns, head} ◄──┤
    │
    ├─ POST /api/data/prepare ───────>│ Split & Scale
    │   {target, test_size}          │
    │<─ {X_train_shape, y_train} ◄───┤
    │
    ├─ GET /api/models/available ────>│ List algorithms
    │<────── {svm, rf, knn, ...} ◄────┤
    │
    ├─ POST /api/models/train ───────>│ Train model
    │   {model_type, params}         │
    │<─── {metrics, confusion_matrix} ◄┤
    │
    ├─ GET /api/visualize/cm ────────>│ Generate chart
    │<───── {image: "data:image/..."} ◄┤
```

---

## Configuration Backend

### 1. Installation Backend

```bash
cd backend

# Créer virtualenv
python -m venv venv
venv\Scripts\activate

# Installer dépendances
pip install -r requirements.txt

# Copier le CSV
# Assurez-vous que student-mat.csv est dans backend/
```

### 2. Configuration CORS

Dans `backend/app.py`, CORS est déjà activé:

```python
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Permet les requêtes depuis http://localhost:3000
```

### 3. Lancer le Backend

```bash
python app.py
# Output: Running on http://127.0.0.1:5000
```

### 4. Tester les Endpoints

```bash
# Santé
curl http://localhost:5000/api/health

# Aperçu données
curl http://localhost:5000/api/data/preview

# Modèles disponibles
curl http://localhost:5000/api/models/available
```

---

## Configuration Frontend

### 1. Installation Frontend

```bash
cd frontend

# Installer dépendances
npm install

# Ou avec yarn
yarn install
```

### 2. Configuration API

Créer `.env` depuis `.env.example`:

```bash
cp .env.example .env
```

Éditer `.env`:

```
VITE_API_URL=http://localhost:5000/api
VITE_APP_NAME=ML Interface
```

### 3. Configuration Proxy (Optionnel)

Le proxy est déjà configuré dans `vite.config.js`:

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:5000',
      changeOrigin: true,
    }
  }
}
```

Cela signifie que vous pouvez appeler `/api/*` directement, et Vite les redirigera vers le backend.

### 4. Lancer le Frontend

```bash
npm run dev
# Output: Local:   http://localhost:3000
```

---

## Intégration API

### Client API Service

Le fichier `src/services/apiClient.js` centralise tous les appels API:

```javascript
import axios from "axios";

const API_BASE_URL = process.env.VITE_API_URL || "http://localhost:5000/api";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Usage dans les composants
export const dataAPI = {
  getPreview: () => apiClient.get("/data/preview"),
  prepareData: (payload) => apiClient.post("/data/prepare", payload),
};
```

### Utilisation dans les Composants

```jsx
import { dataAPI } from "../services/apiClient";

function MyComponent() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Appel API
    dataAPI
      .getPreview()
      .then((res) => setData(res.data.data))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div>
      {loading ? <p>Chargement...</p> : <div>{JSON.stringify(data)}</div>}
    </div>
  );
}
```

### Gestion des Erreurs

```javascript
try {
  const response = await modelAPI.trainModel(config);
  // Succès
} catch (error) {
  const message = error.response?.data?.message || error.message;
  console.error("Erreur:", message);
}
```

### Visualisations

Le backend renvoie les images en Base64:

```json
{
  "status": "success",
  "image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
}
```

Afficher l'image:

```jsx
<img src={imageData} alt="Matrice de confusion" />
```

---

## Flux Complet: Entraîner un Modèle

### 1. Page de Formation (TrainingPage.jsx)

```
Étape 1: Préparer les Données
    ↓
Étape 2: Sélectionner et Configurer le Modèle
    ↓
Étape 3: Voir les Résultats
```

### 2. Code du Flux

```javascript
// Étape 1: Préparer les données
const handlePrepareData = async () => {
  const response = await dataAPI.prepareData({
    target_column: "G3",
    test_size: 0.2,
    scale: true,
  });
  // Backend prépare les données et les garde en mémoire
};

// Étape 2: Entraîner le modèle
const handleTrain = async (config) => {
  const response = await modelAPI.trainModel({
    model_type: "random_forest",
    name: "rf_v1",
    params: { n_estimators: 100 },
  });
  // Backend:
  // 1. Crée le modèle
  // 2. L'entraîne
  // 3. Évalue
  // 4. Retourne les métriques
};

// Étape 3: Afficher les résultats
<ModelResults model={trainedModel} metrics={metrics} />;
// Composant qui:
// 1. Affiche les métriques
// 2. Appelle /visualize/confusion-matrix
// 3. Affiche les graphiques
```

---

## Déploiement

### Développement Local

#### Terminal 1 - Backend

```bash
cd backend
venv\Scripts\activate
python app.py
# http://localhost:5000
```

#### Terminal 2 - Frontend

```bash
cd frontend
npm run dev
# http://localhost:3000
```

### Production avec Docker

#### 1. Docker pour Backend

```bash
cd backend
docker build -t ml-backend .
docker run -p 5000:5000 ml-backend
```

#### 2. Docker pour Frontend

```bash
cd frontend
docker build -t ml-frontend .
docker run -p 3000:3000 ml-frontend
```

#### 3. Docker Compose (Complet)

```bash
# Dans le répertoire racine
docker-compose -f docker-compose.yml up

# Backend: http://localhost:5000
# Frontend: http://localhost:3000
# MLflow: http://localhost:5001
```

### Déploiement Cloud

#### AWS EC2

1. Lancer une instance EC2
2. Installer Docker et Docker Compose
3. Cloner le repo
4. `docker-compose up -d`
5. Configurer un reverse proxy (Nginx)

#### Heroku

```bash
# Pour le backend
heroku create ml-backend
git subtree push --prefix backend heroku main

# Pour le frontend
heroku create ml-frontend
git subtree push --prefix frontend heroku main
```

#### Google Cloud

```bash
# Déployer avec Cloud Run
gcloud run deploy ml-backend --source backend
gcloud run deploy ml-frontend --source frontend
```

---

## Monitoring et Logs

### Backend Logs

```bash
# Logs en temps réel
tail -f backend.log

# Vérifier les erreurs
grep ERROR backend.log
```

### Frontend Logs

```bash
# Browser DevTools
# F12 → Console → Network
# Vérifier les appels API et les réponses
```

### MLflow UI

```bash
cd backend
mlflow ui
# http://localhost:5000
# Voir les expériences et les métriques
```

---

## Troubleshooting

### Problème: CORS Error

**Erreur:**

```
Access to XMLHttpRequest at 'http://localhost:5000/api/data/preview'
from origin 'http://localhost:3000' has been blocked by CORS policy
```

**Solution:**

1. Vérifier que Flask a CORS activé (c'est le cas dans app.py)
2. Vérifier le port du backend (5000)
3. Vérifier la URL dans apiClient.js
4. Redémarrer le backend

### Problème: API Call Timeout

**Causes possibles:**

- Backend ne répond pas
- Réseau bloqué
- Firewall

**Solution:**

```bash
# Tester le backend
curl http://localhost:5000/api/health

# Si pas de réponse, redémarrer backend
python app.py
```

### Problème: Module nicht gefunden (Frontend)

```bash
npm install

# Ou avec cache cleared
npm cache clean --force
npm install
```

### Problème: Port déjà utilisé

```bash
# Backend (5000)
lsof -i :5000
kill -9 <PID>

# Frontend (3000)
lsof -i :3000
kill -9 <PID>

# Ou changer le port dans la config
```

### Problème: Images Base64 ne s'affichent pas

**Vérifier:**

1. Image reçue du backend: `console.log(imageData)`
2. Format correct: `data:image/png;base64,...`
3. Balise img: `<img src={imageData} />`

---

## Checklist Intégration

- [ ] Backend démarré sur port 5000
- [ ] Frontend démarré sur port 3000
- [ ] CORS configuré dans Flask
- [ ] apiClient.js pointe vers le bon URL
- [ ] .env configuré dans frontend
- [ ] Les dépendances sont installées
- [ ] student-mat.csv est dans backend/data/
- [ ] Pas d'erreurs de console Browser
- [ ] Pas d'erreurs de serveur (Terminal)
- [ ] Les images Base64 s'affichent
- [ ] Les graphiques se chargent
- [ ] MLflow UI accessible

---

## Stack Complet

### Frontend

- React 18.2.0
- React Router 6.14.0
- Axios 1.4.0
- Tailwind CSS 3.3.0
- Recharts 2.9.0
- Vite 4.4.0

### Backend

- Flask 2.3.3
- scikit-learn 1.3.0
- Pandas 2.0.3
- Matplotlib 3.7.2
- MLflow 2.7.0
- Optuna 3.13.0

### Infrastructure

- SQLite (dev)
- PostgreSQL (production)
- MLflow Tracking
- Docker & Docker Compose

---

## Prochaines Étapes

1. Ajouter l'authentification (JWT)
2. Persister les données en base de données
3. Ajouter les tests unitaires
4. Implémenter la pagination
5. Ajouter des webhooks
6. Configurer CI/CD
7. Ajouter des graphiques SHAP
8. Support du téléversement de fichiers

---

**Besoin d'aide?** Consultez les README individuels ou les logs de console!

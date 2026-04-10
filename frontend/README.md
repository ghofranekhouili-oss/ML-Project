# Frontend - ML Interface

Interface React moderne pour entraîner et comparer les modèles de machine learning.

## 🚀 Installation Rapide

### 1. Installer les dépendances

```bash
npm install
```

### 2. Configurer l'API

```bash
cp .env.example .env
# Modifier .env pour correspondre à votre backend
```

### 3. Démarrer le serveur de développement

```bash
npm run dev
```

Le frontend sera disponible sur `http://localhost:3000`

## 📁 Structure du Projet

```
frontend/
├── src/
│   ├── components/          # Composants réutilisables
│   │   ├── DataExplorer.jsx
│   │   ├── ModelSelector.jsx
│   │   ├── ModelResults.jsx
│   │   ├── ModelComparison.jsx
│   │   └── Layout.jsx
│   ├── pages/              # Pages principales
│   │   ├── Dashboard.jsx
│   │   ├── DataPage.jsx
│   │   ├── TrainingPage.jsx
│   │   ├── ComparisonPage.jsx
│   │   └── ExperimentsPage.jsx
│   ├── services/           # Appels API
│   │   └── apiClient.js
│   ├── App.jsx             # Composant racine
│   ├── main.jsx            # Point d'entrée
│   └── index.css           # Styles globaux
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
├── postcss.config.js
├── .env.example
├── .gitignore
└── README.md
```

## 🎨 Pages Principales

### Dashboard

- Vue d'ensemble du système
- Statistiques en temps réel
- Raccourcis vers les principales fonctionnalités

### Data Explorer

- Aperçu du dataset
- Statistiques des données
- Affichage des colonnes et valeurs manquantes

### Training Page

- Préparation des données (Étape 1)
- Sélection et configuration du modèle (Étape 2)
- Résultats et métriques (Étape 3)

### Model Comparison

- Sélectionner plusieurs modèles
- Comparer les métriques côte à côte
- Visualiser les graphiques de comparaison

### Experiments History

- Historique complet des expériences
- Métriques de chaque expérience
- Horodatage et type de modèle

## 🔌 API Integration

Le frontend communique avec le backend via le client API dans `src/services/apiClient.js`.

### Endpoints Utilisés

```javascript
// Data
GET  /api/data/preview
GET  /api/data/statistics
POST /api/data/prepare

// Models
GET  /api/models/available
GET  /api/models/default-params/{type}
POST /api/models/train
GET  /api/models/list
POST /api/models/compare

// Tuning
POST /api/tune/grid-search

// Visualizations
GET  /api/visualize/confusion-matrix/{name}
POST /api/visualize/model-comparison

// MLOps
GET  /api/experiments/history
GET  /api/status
```

## 📊 Visualisations

### Recharts

Graphiques utilisés pour:

- Bar Charts (Comparaison des modèles)
- Pie Charts (Distribution des métriques)
- Visualisations des données numériques

### Images Base64

- Matrices de confusion
- Courbes ROC
- Graphiques personnalisés du backend

## 🛠️ Développement

### Scripts Disponibles

```bash
# Développement
npm run dev

# Build production
npm run build

# Aperçu du build
npm run preview

# Linting
npm run lint

# Formatage du code
npm run format
```

### Technologies Utilisées

- **React 18.2.0** - Framework UI
- **React Router 6** - Navigation
- **Axios 1.4.0** - Requêtes HTTP
- **Tailwind CSS 3.3.0** - Styling
- **Recharts 2.9.0** - Graphiques
- **React Icons 4.11.0** - Icônes
- **Vite 4.4.0** - Build tool

## 🎯 Fonctionnalités

✅ **Interface Responsive** - Fonctionne sur tous les appareils
✅ **Thème Moderne** - Design clean avec Tailwind CSS
✅ **Graphiques Interactifs** - Visualisations dynamiques
✅ **Gestion d'État** - Gestion simple des états locaux
✅ **Validation des Données** - Validation des entrées
✅ **Gestion des Erreurs** - Messages d'erreur clairs
✅ **Navigation Intuitive** - Sidebar facile à utiliser

## 🔐 Sécurité

- CORS configuré pour le backend local
- Validation des entrées utilisateur
- Gestion sécurisée des tokens (à implémenter)
- HTTPS en production (à configurer)

## 🚀 Déploiement Production

### Build

```bash
npm run build
```

### Serveur

```bash
# Avec un serveur Node simple
npm install -g serve
serve -s dist -l 3000
```

### Docker

```dockerfile
# Dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package.json .
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "preview"]
```

## 📝 Variables d'Environnement

```
VITE_API_URL=http://localhost:5000/api
VITE_APP_NAME=ML Interface
```

## 🐛 Troubleshooting

### Erreur CORS

Vérifiez que le backend Flask a CORS activé:

```python
from flask_cors import CORS
CORS(app)
```

### Port déjà utilisé

```bash
# Changer le port dans vite.config.js
server: {
  port: 3001
}
```

### Modules manquants

```bash
npm install
```

## 📚 Documentation

- [React Documentation](https://react.dev)
- [React Router](https://reactrouter.com)
- [Tailwind CSS](https://tailwindcss.com)
- [Recharts](https://recharts.org)
- [Axios](https://axios-http.com)

## 🤝 Contributing

1. Créer une branche feature
2. Commit les changements
3. Push vers la branche
4. Ouvrir une Pull Request

## 📄 License

Ce projet est open source sous la licence MIT.

---

**Besoin d'aide?** Consultez la documentation du backend ou ouvrez une issue!

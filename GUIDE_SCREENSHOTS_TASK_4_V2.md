# 📸 GUIDE - Prendre les Captures d'Écran pour le Compte Rendu

## 🎯 Objectif

Documenter visuellement l'implémentation d'AdaBoost et XGBoost avec des captures d'écran des résultats.

---

## ✅ AVANT DE COMMENCER

### Prérequis

```bash
# 1. Installer XGBoost
pip install xgboost>=2.0.0

# 2. Vérifier l'installation
python -c "import xgboost; print(xgboost.__version__)"

# 3. Naviguer au projet
cd c:\Users\user\Downloads\student-mla-project
```

---

## 📋 PLAN DES CAPTURES

```
Total de captures à prendre : 10
├── Interface Web (API) : 5 captures
├── MLflow UI : 5 captures
└── Durée totale : ~30 minutes
```

---

## 🖥️ PARTIE 1 : CAPTURES API WEB (5 captures)

### Capture 1️⃣ : Modèles Disponibles

#### Préparation

```bash
# Terminal 1 : Lancer l'API
cd backend
python app.py
# Attend le message: "Uvicorn running on http://127.0.0.1:5000"
```

#### Exécution

```bash
# Terminal 2 : Tester l'endpoint
curl http://localhost:5000/models/available
```

#### Résultat Visual (Postman ou navigateur)

**URL** : http://localhost:5000/models/available

**Capture à prendre** :

```
Éléments à voir dans la capture :
✅ "status": "success"
✅ "models": [...]
✅ "AdaBoost" dans la liste
✅ "XGBoost" dans la liste
✅ Couleur verte (succès)

📸 Suggestion : Prendre une capture du navigateur
   ou de Postman montrant clairement la réponse JSON
```

---

### Capture 2️⃣ : Paramètres AdaBoost

**URL** : http://localhost:5000/models/default-params/AdaBoost

#### Exécution dans le navigateur

```
1. Aller à : http://localhost:5000/models/default-params/AdaBoost
2. Attendre le résultat JSON
3. Zoomer si nécessaire pour meilleure lisibilité
4. Prendre la capture
```

#### Résultat Expected

```json
{
  "status": "success",
  "params": {
    "n_estimators": 100,
    "learning_rate": 1.0,
    "random_state": 42
  }
}
```

**Capture à prendre** :

```
Éléments à voir :
✅ "n_estimators": 100
✅ "learning_rate": 1.0
✅ "random_state": 42

📸 Suggestion : Bien voir les valeurs numériques
```

---

### Capture 3️⃣ : Paramètres XGBoost

**URL** : http://localhost:5000/models/default-params/XGBoost

**Exécution**

```
1. Aller à : http://localhost:5000/models/default-params/XGBoost
2. Attendre le résultat
3. Prendre la capture
```

**Capture à prendre** :

```
Éléments à voir :
✅ "n_estimators": 100
✅ "learning_rate": 0.1
✅ "max_depth": 5
✅ "eval_metric": "logloss"

📸 Note : Remarquer la différence avec AdaBoost
          learning_rate est 0.1 (vs 1.0)
          max_depth est défini (vs non défini)
```

---

### Capture 4️⃣ : Entraînement AdaBoost (POST)

#### Utiliser Postman

**Configuration**

```
Méthode    : POST
URL        : http://localhost:5000/models/train
Content-Type: application/json
```

**Body**

```json
{
  "model_type": "AdaBoost",
  "target_column": "target",
  "test_size": 0.2,
  "params": {
    "n_estimators": 100,
    "learning_rate": 1.0
  }
}
```

**Étapes**

```
1. Ouvrir Postman
2. Créer une nouvelle requête POST
3. Coller l'URL
4. Mettre le Body en JSON
5. Coller le JSON ci-dessus
6. Cliquer "Send"
7. Attendre le résultat (peut prendre quelques secondes)
8. Prendre une capture de la réponse
```

**Capture à prendre** :

```
Éléments à voir :
✅ Status 200 (vert)
✅ "model_type": "AdaBoost"
✅ "metrics": { ... }
✅ "accuracy": ~0.85-0.95
✅ "precision": ...
✅ "recall": ...
✅ "f1_score": ...

📸 Note : Montrer les métriques complètes
          Idéalement montrer la totalité du JSON
```

---

### Capture 5️⃣ : Entraînement XGBoost (POST)

**Configuration (Postman)**

```
Méthode    : POST
URL        : http://localhost:5000/models/train
Content-Type: application/json
```

**Body**

```json
{
  "model_type": "XGBoost",
  "target_column": "target",
  "test_size": 0.2,
  "params": {
    "n_estimators": 100,
    "learning_rate": 0.1,
    "max_depth": 5
  }
}
```

**Étapes**

```
1. Modifier le Body précédent
2. Changer "AdaBoost" en "XGBoost"
3. Ajouter les paramètres XGBoost
4. Cliquer "Send"
5. Attendre le résultat
6. Prendre une capture
```

**Capture à prendre** :

```
Éléments à voir :
✅ Status 200 (vert)
✅ "model_type": "XGBoost"
✅ "metrics": { ... }
✅ "accuracy": ~0.92-0.98  (plus haut que AdaBoost)
✅ Métriques complètes

📸 Note : Comparer visuellement avec la capture AdaBoost
          Remarquer l'accuracy plus haute
```

---

## 📊 PARTIE 2 : CAPTURES MLFLOW (5 captures)

### Préparation MLflow

```bash
# Terminal 2 : Lancer MLflow
cd backend
mlflow ui
# Ouvre automatiquement http://localhost:5000 dans le navigateur
# Ou manuellement : http://localhost:5000
```

**Important** : MLflow UI s'ouvre sur le PORT 5000  
Donc l'API FastAPI utilise un port différent (ex: 5001 ou autre)

---

### Capture 6️⃣ : MLflow - Vue Générale

**URL** : http://localhost:5000 (MLflow)

**Étapes**

```
1. Ouvrir http://localhost:5000
2. Voir la liste des expériences
3. Voir les runs
4. Prendre une capture
```

**Capture à prendre** :

```
Éléments à voir :
✅ Heading "Experiments"
✅ Liste d'expériences
✅ Experiment "ML_Interface" ou "Default"
✅ Runs listés avec dates
✅ Run AdaBoost et/ou XGBoost

📸 Note : Montrer que les runs sont tracés
```

---

### Capture 7️⃣ : MLflow - Sélectionner et Comparer Runs

**Étapes**

```
1. Dans MLflow UI
2. Cliquer sur "Experiments"
3. Voir les runs
4. Sélectionner le run AdaBoost (checkbox)
5. Sélectionner le run XGBoost (checkbox)
6. Cliquer sur "Compare" ou "Contrast"
7. Attendre le chargement
8. Prendre une capture
```

**Capture à prendre** :

```
Éléments à voir :
✅ Deux runs sélectionnés
✅ Page "Compare Runs"
✅ Colonnes : Run 1 (AdaBoost) | Run 2 (XGBoost)
✅ Paramètres comparés
✅ Métriques comparées

📸 Note : Montrer la comparaison complète
```

---

### Capture 8️⃣ : MLflow - Paramètres AdaBoost

**Étapes**

```
1. Cliquer sur le run AdaBoost
2. Voir les détails du run
3. Aller à l'onglet "Params"
4. Prendre une capture
```

**Capture à prendre** :

```
Éléments à voir :
✅ "n_estimators": 100
✅ "learning_rate": 1.0
✅ "random_state": 42
✅ Autres paramètres du modèle

📸 Note : Bien voir tous les paramètres
```

---

### Capture 9️⃣ : MLflow - Paramètres XGBoost

**Étapes**

```
1. Cliquer sur le run XGBoost
2. Voir les détails du run
3. Aller à l'onglet "Params"
4. Prendre une capture
```

**Capture à prendre** :

```
Éléments à voir :
✅ "n_estimators": 100
✅ "learning_rate": 0.1
✅ "max_depth": 5
✅ "eval_metric": "logloss"
✅ Autres paramètres

📸 Note : Comparer avec AdaBoost
          Remarquer les différences
```

---

### Capture 🔟 : MLflow - Métriques Comparées

**Étapes**

```
1. Dans la page de comparaison (Capture 7)
2. Scroller vers la section "Metrics"
3. Voir les graphiques/tableau de comparaison
4. Prendre une capture
```

**Capture à prendre** :

```
Éléments à voir :
✅ Tableau de comparaison des métriques
✅ accuracy : AdaBoost vs XGBoost
✅ precision : AdaBoost vs XGBoost
✅ recall : AdaBoost vs XGBoost
✅ f1_score : AdaBoost vs XGBoost

📸 Note : Montrer que XGBoost > AdaBoost
```

---

## 📝 RÉSUMÉ DES CAPTURES

```
Capture 1 : API - Modèles disponibles              ✓
Capture 2 : API - Paramètres AdaBoost             ✓
Capture 3 : API - Paramètres XGBoost              ✓
Capture 4 : API - Entraînement AdaBoost (POST)    ✓
Capture 5 : API - Entraînement XGBoost (POST)     ✓
Capture 6 : MLflow - Vue générale                 ✓
Capture 7 : MLflow - Comparaison des runs         ✓
Capture 8 : MLflow - Paramètres AdaBoost          ✓
Capture 9 : MLflow - Paramètres XGBoost           ✓
Capture 10: MLflow - Métriques comparées          ✓
```

**Total : 10 captures** ✅

---

## 💡 CONSEILS POUR LES CAPTURES

### Qualité d'Image

```
✅ Résolution : Minimum 1920x1080 (Full HD)
✅ Zoom : 100% pour bonne lisibilité
✅ Éclairage : Bon contraste
✅ Format : PNG ou JPG (JPG pour réduire taille)
```

### Annotations

```
✅ Ajouter des flèches vers les éléments importants
✅ Utiliser des couleurs pour mettre en évidence
✅ Ajouter du texte explicatif si nécessaire
✅ Utiliser un outil : Paint, Snagit, ShareX
```

### Organisation

```
Créer un dossier :
📁 screenshots/
├── 01_models_available.png
├── 02_params_adaboost.png
├── 03_params_xgboost.png
├── 04_train_adaboost.png
├── 05_train_xgboost.png
├── 06_mlflow_overview.png
├── 07_mlflow_compare.png
├── 08_mlflow_params_ada.png
├── 09_mlflow_params_xgb.png
└── 10_mlflow_metrics.png
```

---

## 🔧 DÉPANNAGE

### Problème : "Impossible de se connecter à l'API"

**Solution** :

```bash
# Vérifier que l'API est en cours d'exécution
ps aux | grep python
# Ou tuer les processus existants :
lsof -i :5000
kill -9 <PID>
```

### Problème : "MLflow ne s'ouvre pas"

**Solution** :

```bash
# Vérifier que MLflow est installé
pip install mlflow

# Lancer avec spécification du port
mlflow ui --port 5000
```

### Problème : "XGBoost non installé"

**Solution** :

```bash
pip install xgboost>=2.0.0
```

### Problème : "Le fichier data.csv n'existe pas"

**Solution** :

```
L'API a besoin de données.
Vérifier que backend/data/processed/data.csv existe.
Sinon utiliser les données de demo_models.py
```

---

## 📌 CHECKLIST AVANT LIVRAISON

```
✅ Captures API (5)
   ☐ Modèles disponibles
   ☐ Paramètres AdaBoost
   ☐ Paramètres XGBoost
   ☐ Entraînement AdaBoost
   ☐ Entraînement XGBoost

✅ Captures MLflow (5)
   ☐ Vue générale
   ☐ Comparaison runs
   ☐ Paramètres AdaBoost
   ☐ Paramètres XGBoost
   ☐ Métriques comparées

✅ Qualité
   ☐ Captures claires
   ☐ Annotations appropriées
   ☐ Format approprié
   ☐ Résolusion suffisante

✅ Organisation
   ☐ Dossier créé
   ☐ Fichiers nommés
   ☐ Lien Git fourni
   ☐ Rapport rédigé
```

---

## 🎯 PROCHAINES ÉTAPES

1. ✅ Installer XGBoost
2. ✅ Lancer l'API et MLflow
3. ✅ Prendre les 10 captures
4. ✅ Organiser dans un dossier
5. ✅ Inclure dans le rapport RAPPORT_FINAL_TASK_4_V2.md
6. ✅ Vérifier le lien Git
7. ✅ Soumettre le compte rendu

---

**Durée estimée** : 30-45 minutes  
**Complexité** : Facile  
**Résultat** : Compte rendu professionnel complet

Bonne chance! 📸✨

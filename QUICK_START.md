# 🚀 Quick Start Guide - AdaBoost et XGBoost

## ⚡ Installation Rapide (5 minutes)

### Étape 1 : Installer XGBoost

```bash
# Dans le terminal
pip install xgboost>=2.0.0
```

### Étape 2 : Vérifier que tout est installé

```bash
# Tester dans Python
python -c "import xgboost; print(xgboost.__version__)"
# Résultat attendu : 2.X.X ou supérieur
```

### Étape 3 : Tester les nouveaux modèles

```bash
# Exécuter le script d'exemples
python example_adaboost_xgboost.py

# Ou exécuter les tests
python test_adaboost_xgboost.py
```

---

## 📝 Utilisation Basique (3 exemples)

### Exemple 1 : AdaBoost Simple

```python
from backend.ml_model import MLModel
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# 1. Préparer les données
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# 2. Créer le modèle
model = MLModel(model_type='adaboost')

# 3. Entraîner
model.train(X_train, y_train)

# 4. Évaluer
metrics = model.evaluate(X_test, y_test)
print(f"Accuracy: {metrics['accuracy']:.4f}")

# 5. Prédire
predictions = model.predict(X_test)
```

### Exemple 2 : XGBoost avec Hyperparamètres Personnalisés

```python
from backend.ml_model import MLModel

# Paramètres personnalisés
params = {
    'n_estimators': 200,      # Plus d'arbres
    'learning_rate': 0.05,    # Pas plus petit (plus stable)
    'max_depth': 6,           # Plus profond
    'random_state': 42
}

# Créer et entraîner
model = MLModel(model_type='xgboost', params=params)
model.train(X_train, y_train)

# Résultats
metrics = model.evaluate(X_test, y_test)
print(f"Accuracy: {metrics['accuracy']:.4f}")
print(f"F1-Score: {metrics['f1_score']:.4f}")
```

### Exemple 3 : Comparer les Deux

```python
from backend.ml_model import MLModel

# AdaBoost
ada = MLModel(model_type='adaboost')
ada.train(X_train, y_train)
ada_metrics = ada.evaluate(X_test, y_test)

# XGBoost
xgb = MLModel(model_type='xgboost')
xgb.train(X_train, y_train)
xgb_metrics = xgb.evaluate(X_test, y_test)

# Comparer
print(f"AdaBoost Accuracy: {ada_metrics['accuracy']:.4f}")
print(f"XGBoost Accuracy: {xgb_metrics['accuracy']:.4f}")
```

---

## 🌐 Utilisation via l'API FastAPI

### Lancer l'API

```bash
cd backend
python app.py
```

### Endpoint : Voir les modèles disponibles

```bash
curl http://localhost:5000/models/available
```

**Réponse** :

```json
{
  "status": "success",
  "models": [
    { "id": "KNN", "name": "K-Nearest Neighbors", "type": "classification" },
    { "id": "SVM", "name": "Support Vector Machine", "type": "classification" },
    { "id": "RandomForest", "name": "Random Forest", "type": "classification" },
    { "id": "AdaBoost", "name": "AdaBoost", "type": "classification" },
    { "id": "XGBoost", "name": "XGBoost", "type": "classification" }
  ]
}
```

### Endpoint : Obtenir les paramètres par défaut

```bash
curl http://localhost:5000/models/default-params/AdaBoost
curl http://localhost:5000/models/default-params/XGBoost
```

### Endpoint : Entraîner un modèle AdaBoost

```bash
curl -X POST http://localhost:5000/models/train \
  -H "Content-Type: application/json" \
  -d '{
    "model_type": "AdaBoost",
    "target_column": "target",
    "test_size": 0.2,
    "params": {
      "n_estimators": 100,
      "learning_rate": 1.0
    }
  }'
```

**Réponse réussie** :

```json
{
  "status": "success",
  "model_type": "AdaBoost",
  "metrics": {
    "accuracy": 0.95,
    "precision": 0.94,
    "recall": 0.96,
    "f1_score": 0.95,
    "confusion_matrix": [
      [90, 5],
      [4, 101]
    ]
  }
}
```

### Endpoint : Entraîner un modèle XGBoost

```bash
curl -X POST http://localhost:5000/models/train \
  -H "Content-Type: application/json" \
  -d '{
    "model_type": "XGBoost",
    "target_column": "target",
    "test_size": 0.2,
    "params": {
      "n_estimators": 200,
      "learning_rate": 0.05,
      "max_depth": 6
    }
  }'
```

---

## 🔧 Paramètres Importants

### AdaBoost

| Paramètre       | Défaut | Plage   | Effet                      |
| --------------- | ------ | ------- | -------------------------- |
| `n_estimators`  | 100    | 10-500  | Plus = plus complexe       |
| `learning_rate` | 1.0    | 0.1-2.0 | Plus = ajustement agressif |
| `random_state`  | 42     | N/A     | Reproductibilité           |

**Conseil** : Commencez par les valeurs par défaut, puis tuner si nécessaire.

### XGBoost

| Paramètre       | Défaut  | Plage    | Effet                                    |
| --------------- | ------- | -------- | ---------------------------------------- |
| `n_estimators`  | 100     | 50-1000  | Plus = meilleure performance (mais lent) |
| `learning_rate` | 0.1     | 0.01-0.3 | Plus petit = plus stable mais lent       |
| `max_depth`     | 5       | 3-10     | Plus = plus complexe                     |
| `eval_metric`   | logloss | N/A      | Métrique d'évaluation                    |

**Conseil** : Pour commencer, réduisez `learning_rate` et augmentez `n_estimators`.

---

## 📊 Quand utiliser quoi ?

### ✅ Utilisez AdaBoost si :

- 🏃 Vous voulez quelque chose de rapide à mettre en œuvre
- 📊 Votre dataset est petit (< 100k lignes)
- 🎓 C'est un projet académique/d'apprentissage
- 💰 Vous n'avez pas beaucoup de ressources CPU

### ✅ Utilisez XGBoost si :

- 📈 Vous avez beaucoup de données (> 100k lignes)
- 🏆 La performance est critique
- 💻 Vous avez des ressources suffisantes
- 🔍 Vous êtes prêt à tuner les hyperparamètres

### ✅ Utilisez les deux si :

- 🤝 Vous créez un ensemble (stacking/voting)
- 📊 Vous faites une comparaison
- 🏅 Vous êtes en compétition (Kaggle, etc.)

---

## 🐛 Dépannage Rapide

### Erreur : "ModuleNotFoundError: No module named 'xgboost'"

**Solution** :

```bash
pip install xgboost>=2.0.0
```

### Erreur : "ValueError: XGBoost is not installed"

**Solution** : Même que ci-dessus

### AdaBoost est lent

**Solution** :

```python
# Réduire les paramètres
params = {
    'n_estimators': 50,      # Au lieu de 100
    'learning_rate': 2.0     # Plus agressif
}
model = MLModel(model_type='adaboost', params=params)
```

### XGBoost n'améliore pas la performance

**Solution** :

```python
# Le tuning est nécessaire
params = {
    'n_estimators': 300,     # Plus d'arbres
    'learning_rate': 0.03,   # Pas plus petit
    'max_depth': 7           # Légèrement plus profond
}
model = MLModel(model_type='xgboost', params=params)
```

---

## 📈 Exemple Complet : Notebook

```python
# Imports
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from backend.ml_model import MLModel

# 1. Charger les données
df = pd.read_csv('backend/data/processed/data.csv')
X = df.drop(columns=['target'])
y = df['target']

# 2. Encoder les variables catégoriques
for col in X.select_dtypes(include='object').columns:
    X[col] = LabelEncoder().fit_transform(X[col])

# 3. Diviser les données
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 4. Normaliser
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# 5. Créer et entraîner les modèles
models = {}

# AdaBoost
models['AdaBoost'] = MLModel(model_type='adaboost')
models['AdaBoost'].train(X_train, y_train)

# XGBoost
models['XGBoost'] = MLModel(model_type='xgboost')
models['XGBoost'].train(X_train, y_train)

# 6. Évaluer
for name, model in models.items():
    metrics = model.evaluate(X_test, y_test)
    print(f"{name}:")
    print(f"  Accuracy: {metrics['accuracy']:.4f}")
    print(f"  Precision: {metrics['precision']:.4f}")
    print(f"  Recall: {metrics['recall']:.4f}")
    print(f"  F1-Score: {metrics['f1_score']:.4f}")
    print()

# 7. Sauvegarder
models['AdaBoost'].save('models/adaboost_final.joblib')
models['XGBoost'].save('models/xgboost_final.joblib')
```

---

## 📚 Fichiers à Consulter

| Fichier                           | Contenu                            |
| --------------------------------- | ---------------------------------- |
| **TASK_4_V2_ADABOOST_XGBOOST.md** | Documentation complète (50+ pages) |
| **TASK_4_V2_SUMMARY.md**          | Résumé des changements             |
| **example_adaboost_xgboost.py**   | 5 exemples pratiques               |
| **test_adaboost_xgboost.py**      | Suite de tests complète            |
| **backend/ml_model.py**           | Code source du wrapper             |
| **backend/app.py**                | API FastAPI                        |

---

## ✨ Prochaines Étapes

1. **Pour démarrer** :

   ```bash
   python example_adaboost_xgboost.py
   ```

2. **Pour tester** :

   ```bash
   python test_adaboost_xgboost.py
   ```

3. **Pour explorer** :
   - Lire `TASK_4_V2_ADABOOST_XGBOOST.md`
   - Essayer différents hyperparamètres

4. **Pour produire** :
   - Utiliser XGBoost pour la production
   - Implémenter du tuning avec GridSearchCV
   - Sauvegarder les meilleurs modèles

---

## 💡 Conseils Pratiques

### Pour les débutants :

- Commencez par AdaBoost (plus simple)
- Utilisez les paramètres par défaut
- Graduellement augmentez `n_estimators`

### Pour les intermédiaires :

- Essayez XGBoost avec tuning
- Utiliser `learning_rate` = 0.05-0.1
- Expérimenter avec `max_depth` = 5-7

### Pour les experts :

- Faire du stacking/voting avec les deux modèles
- Cross-validation avec tuning
- Feature engineering
- Évaluation sur multiple metrics

---

## 🎯 Objectifs Atteints

✅ **AdaBoost** - Implémenté et fonctionnel
✅ **XGBoost** - Implémenté et fonctionnel
✅ **API** - Intégration complète
✅ **Documentation** - Complète et détaillée
✅ **Exemples** - 5 exemples pratiques
✅ **Tests** - Suite complète de tests
✅ **Dépannage** - Guide de troubleshooting

---

**Bon apprentissage et bienvenue dans le monde du Boosting! 🚀**

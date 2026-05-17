# Tâche 4 - Version 2 : Implémentation d'AdaBoost et XGBoost

## 📋 Vue d'ensemble

Cette tâche ajoute deux algorithmes avancés d'ensemble (ensemble methods) au projet ML :

- **AdaBoost** (Adaptive Boosting)
- **XGBoost** (Extreme Gradient Boosting)

Ces algorithmes font partie de la phase de **modélisation** et représentent l'état de l'art en classification.

---

## 🧠 Concepts Théoriques

### AdaBoost (Adaptive Boosting)

#### Qu'est-ce que c'est ?

AdaBoost est un algorithme d'ensemble qui combine plusieurs **classificateurs faibles** (weak learners) pour créer un **classificateur fort** (strong learner).

#### Principe de fonctionnement :

```
1️⃣  INITIALISATION
    - Tous les exemples reçoivent un poids égal (1/N)
    - Entraîner un classificateur faible sur les données

2️⃣  ITÉRATION
    Pour chaque itération :
    a) Calculer le taux d'erreur du classificateur actuel
    b) Calculer le coefficient d'importance (alpha) basé sur l'erreur
    c) Augmenter les poids des exemples mal classifiés
    d) Réduire les poids des exemples bien classifiés
    e) Entraîner un nouveau classificateur sur les données pondérées

3️⃣  PRÉDICTION FINALE
    - Combiner les prédictions de tous les classificateurs
    - Pondérées par leurs coefficients d'importance
    - Résultat = Majorité pondérée
```

#### Avantages et Inconvénients

| Avantages                                     | Inconvénients                           |
| --------------------------------------------- | --------------------------------------- |
| ✅ Très efficace avec les données compliquées | ❌ Sensible aux données bruitées        |
| ✅ Réduit le surapprentissage (overfitting)   | ❌ Plus lent à l'entraînement           |
| ✅ Facile à implémenter                       | ❌ Nécessite beaucoup d'hyperparamètres |
| ✅ Fonctionne bien par défaut                 | ❌ Moins performant que XGBoost         |

---

### XGBoost (Extreme Gradient Boosting)

#### Qu'est-ce que c'est ?

XGBoost est une implémentation optimisée et améliorée du **Gradient Boosting**. C'est l'un des algorithmes les plus performants pour les tâches de classification.

#### Principe de fonctionnement :

```
1️⃣  INITIALISATION
    - Commencer avec une prédiction initiale (généralement la moyenne)
    - Calculer le résidu (erreur) pour chaque exemple

2️⃣  ITÉRATION - Descente de Gradient
    Pour chaque itération :
    a) Calculer les résidus (différence prédiction - réalité)
    b) Entraîner un arbre de décision pour prédire les résidus
    c) Ajouter cet arbre à l'ensemble avec un pas d'apprentissage (learning_rate)
    d) Mettre à jour les prédictions :
       nouvelle_prédiction = ancienne_prédiction + learning_rate × prédiction_arbre
    e) Calculer les nouveaux résidus

3️⃣  RÉGULARISATION
    - Terme L1 (Lasso) : pénalise le nombre de feuilles
    - Terme L2 (Ridge) : pénalise les valeurs grandes
    - Limite la profondeur maximale de l'arbre
    - Fraction aléatoire des colonnes et lignes

4️⃣  PRÉDICTION FINALE
    - Somme de toutes les prédictions d'arbres
    - Avec le pas d'apprentissage appliqué
```

#### Illustration Simple :

```
Prédiction initiale : 0.5
Résidu 1 : [+0.3, -0.2, +0.1, ...]  →  Arbre 1 prédits cela
Nouvelle prédiction : 0.5 + 0.1×0.3 = 0.53

Résidu 2 : [+0.25, -0.18, +0.08, ...]  →  Arbre 2 prédits cela
Nouvelle prédiction : 0.53 + 0.1×0.25 = 0.535

Et ainsi de suite...
```

#### Avantages et Inconvénients

| Avantages                        | Inconvénients                            |
| -------------------------------- | ---------------------------------------- |
| ✅ Performance exceptionnelle    | ❌ Plus complexe à comprendre            |
| ✅ Très rapide (optimisé en C++) | ❌ Plus hyperparamètres à tuner          |
| ✅ Gère bien le surapprentissage | ❌ Peut être lent sur très gros datasets |
| ✅ Supporte l'entraînement GPU   | ❌ Moins interprétable                   |
| ✅ Gère les valeurs manquantes   | ❌ Nécessite plus d'expérience           |

---

## 💻 Implémentation du Code

### 1. Mise à jour des dépendances (`requirements.txt`)

```python
# Nouvelle dépendance ajoutée :
xgboost>=2.0.0  # Pour l'algorithme XGBoost
```

**Explication** : XGBoost n'est pas inclus par défaut, il faut l'installer séparément.

---

### 2. Mise à jour du fichier `ml_model.py`

#### 2.1 - Import des nouvelles librairies

```python
from sklearn.ensemble import AdaBoostClassifier  # ← Nouveau
from sklearn.tree import DecisionTreeClassifier  # ← Pour AdaBoost
import xgboost as xgb                            # ← Nouveau

# Gestion de disponibilité optionnelle
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
```

**Explication** :

- `AdaBoostClassifier` : La classe AdaBoost de scikit-learn
- `xgboost` : Librairie externe, optionnelle
- `XGBOOST_AVAILABLE` : Drapeau pour vérifier si XGBoost est installé

#### 2.2 - Ajout des modèles au dictionnaire `MODELS`

```python
MODELS = {
    # ... modèles existants ...
    'adaboost': AdaBoostClassifier,    # ← Nouveau
    'xgboost': xgb.XGBClassifier if XGBOOST_AVAILABLE else None  # ← Nouveau
}
```

**Explication** :

- Chaque modèle est un objet classe importé de scikit-learn ou XGBoost
- Pour XGBoost, on vérifie d'abord qu'il est disponible

#### 2.3 - Définition des paramètres par défaut

```python
DEFAULT_PARAMS = {
    # ... paramètres existants ...
    'adaboost': {
        'n_estimators': 100,      # Nombre d'arbres faibles
        'learning_rate': 1.0,     # Taux d'apprentissage (1.0 = défaut)
        'random_state': 42        # Pour la reproductibilité
    },
    'xgboost': {
        'n_estimators': 100,      # Nombre d'arbres
        'learning_rate': 0.1,     # Pas de gradient (0.1 est agressif)
        'max_depth': 5,           # Profondeur max (5 = modéré)
        'random_state': 42,       # Pour la reproductibilité
        'eval_metric': 'logloss'  # Métrique pour problèmes binaires
    }
}
```

**Explication détaillée des paramètres** :

| Paramètre       | AdaBoost                | XGBoost         | Signification                                     |
| --------------- | ----------------------- | --------------- | ------------------------------------------------- |
| `n_estimators`  | Nombre d'arbres faibles | Nombre d'arbres | Plus = plus complexe, plus lent                   |
| `learning_rate` | 1.0 (adaptatif)         | 0.1 (gradient)  | Petit = plus d'itérations, plus stable            |
| `max_depth`     | N/A                     | 5               | Profondeur de l'arbre (contrôle surapprentissage) |
| `random_state`  | 42                      | 42              | Graine aléatoire pour reproductibilité            |

#### 2.4 - Mise à jour du constructeur `__init__`

```python
def __init__(self, model_type='random_forest', params=None):
    """Initialize ML model"""
    if model_type not in self.MODELS:
        raise ValueError(f"Model type '{model_type}' not supported")

    # ← NOUVEAU : Vérifier que XGBoost est disponible
    if model_type == 'xgboost' and not XGBOOST_AVAILABLE:
        raise ValueError("XGBoost is not installed. Install with: pip install xgboost")

    self.model_type = model_type
    self.model = None
    self.trained = False
    self.metrics = {}
    self.params = params or self.DEFAULT_PARAMS[model_type]

    # Créer le modèle avec les paramètres
    try:
        self.model = self.MODELS[model_type](**self.params)
    except Exception as e:
        self.model = self.MODELS[model_type](**self.DEFAULT_PARAMS[model_type])
```

**Explication** :

- Vérification de la disponibilité de XGBoost avant initialisation
- Utilise les paramètres par défaut si aucun n'est fourni
- Gestion d'erreur pour utiliser les paramètres par défaut en cas de problème

---

### 3. Mise à jour du fichier `app.py`

#### 3.1 - Imports

```python
from sklearn.ensemble import AdaBoostClassifier  # ← Nouveau
import xgboost as xgb                            # ← Nouveau

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
```

#### 3.2 - Fonction `get_model()` - Création des modèles

```python
def get_model(model_type: str, params: dict):
    """Create a model instance based on type and parameters"""

    models = {
        # ... modèles existants ...

        # ← NOUVEAU : AdaBoost
        "AdaBoost": AdaBoostClassifier(
            **{k: v for k, v in params.items()
               if k in ["n_estimators", "learning_rate", "random_state"]},
            random_state=42
        ),
    }

    # ← NOUVEAU : Ajouter XGBoost si disponible
    if XGBOOST_AVAILABLE:
        models["XGBoost"] = xgb.XGBClassifier(
            **{k: v for k, v in params.items()
               if k in ["n_estimators", "learning_rate", "max_depth", "random_state", "eval_metric"]},
            random_state=42,
            eval_metric='logloss'
        )

    if model_type not in models:
        raise HTTPException(status_code=400, detail=f"Modèle inconnu : {model_type}")
    return models[model_type]
```

**Explication du filtre de paramètres** :

```python
{k: v for k, v in params.items() if k in ["n_estimators", "learning_rate", ...]}
```

- ✅ Garde seulement les paramètres valides pour ce modèle
- ✅ Ignore les paramètres inutiles (ex: `max_depth` pour AdaBoost)
- ✅ Évite les erreurs de paramètres invalides

#### 3.3 - Endpoint `/models/available`

```python
@app.get("/models/available")
def models_available():
    """Get list of available models"""
    models_list = [
        # ... modèles existants ...
        {"id": "AdaBoost", "name": "AdaBoost", "type": "classification"},  # ← Nouveau
    ]

    # Ajouter XGBoost seulement s'il est disponible
    if XGBOOST_AVAILABLE:
        models_list.append(
            {"id": "XGBoost", "name": "XGBoost", "type": "classification"}
        )

    return {"status": "success", "models": models_list}
```

**Explication** :

- Liste dynamique : XGBoost s'ajoute seulement s'il est installé
- Évite les erreurs 404 lors du frontend

#### 3.4 - Endpoint `/models/default-params/{model_type}`

```python
@app.get("/models/default-params/{model_type}")
def models_default_params(model_type: str):
    """Get default parameters for a model type"""
    defaults = {
        # ... paramètres existants ...
        "AdaBoost": {
            "n_estimators": 100,
            "learning_rate": 1.0,
            "random_state": 42
        },
    }

    if XGBOOST_AVAILABLE:
        defaults["XGBoost"] = {
            "n_estimators": 100,
            "learning_rate": 0.1,
            "max_depth": 5,
            "random_state": 42
        }

    if model_type not in defaults:
        raise HTTPException(status_code=404, detail=f"Modèle inconnu : {model_type}")
    return {"status": "success", "params": defaults[model_type]}
```

---

## 🎯 Utilisation Pratique

### Entraîner un modèle AdaBoost

```python
# Via l'API
curl -X POST http://localhost:5000/models/train \
  -H "Content-Type: application/json" \
  -d '{
    "model_type": "AdaBoost",
    "target_column": "target",
    "params": {
      "n_estimators": 50,
      "learning_rate": 0.8
    }
  }'

# Réponse :
{
  "status": "success",
  "model_type": "AdaBoost",
  "metrics": {
    "accuracy": 0.95,
    "precision": 0.94,
    "recall": 0.96,
    "f1_score": 0.95
  }
}
```

### Entraîner un modèle XGBoost

```python
# Via l'API
curl -X POST http://localhost:5000/models/train \
  -H "Content-Type: application/json" \
  -d '{
    "model_type": "XGBoost",
    "target_column": "target",
    "params": {
      "n_estimators": 200,
      "learning_rate": 0.05,
      "max_depth": 6
    }
  }'

# Réponse :
{
  "status": "success",
  "model_type": "XGBoost",
  "metrics": {
    "accuracy": 0.97,
    "precision": 0.96,
    "recall": 0.97,
    "f1_score": 0.96
  }
}
```

---

## 📊 Comparaison AdaBoost vs XGBoost

```
┌──────────────────────────────────────────────────────────────┐
│                   COMPARAISON ALGORITHMES                    │
├──────────────────────┬──────────────┬──────────┬──────────────┤
│ Critère              │ AdaBoost     │ XGBoost  │ Gagnant      │
├──────────────────────┼──────────────┼──────────┼──────────────┤
│ Performance          │ Bonne        │ Excellente│ ⭐ XGBoost   │
│ Vitesse              │ Moyenne      │ Très Rapide│ ⭐ XGBoost   │
│ Facilité d'usage     │ Facile       │ Complexe │ ⭐ AdaBoost   │
│ Hyperparamètres      │ Peu          │ Beaucoup │ ⭐ AdaBoost   │
│ Régularisation       │ Non          │ Oui      │ ⭐ XGBoost   │
│ Gestion valeurs null │ Non          │ Oui      │ ⭐ XGBoost   │
│ Overfitting          │ Rare         │ Possible │ ⭐ AdaBoost   │
│ Support GPU          │ Non          │ Oui      │ ⭐ XGBoost   │
└──────────────────────┴──────────────┴──────────┴──────────────┘
```

---

## 🔧 Installation et Configuration

### 1. Installer XGBoost

```bash
# Via pip
pip install xgboost>=2.0.0

# Via conda
conda install -c conda-forge xgboost
```

### 2. Vérifier l'installation

```python
# Dans Python
import xgboost as xgb
print(xgb.__version__)
# Output: 2.X.X
```

### 3. Installer les dépendances du projet

```bash
cd backend
pip install -r requirements.txt
```

---

## 📈 Choisir l'algorithme approprié

### Utilisez **AdaBoost** si :

- 📊 Dataset petit à moyen (< 100k lignes)
- 🎯 Vous voulez un modèle simple et rapide
- ⚡ Vous avez peu de ressources computationnelles
- 🔍 Vous voulez un modèle interprétable
- 🏆 Vous êtes en compétition et voulez un ensemble solide

### Utilisez **XGBoost** si :

- 📊 Dataset grand (> 100k lignes)
- 🚀 La performance est la priorité
- 💻 Vous avez des ressources suffisantes
- 🔧 Vous êtes prêt à tuner les hyperparamètres
- 🏅 Vous voulez l'état de l'art en production

### Utilisez les deux ensemble si :

- 🤝 Vous faites un ensemble final (stacking/voting)
- 📊 Vous voulez comparer les performances
- 🎓 C'est une étude académique

---

## 🐛 Dépannage

### Erreur : "XGBoost is not installed"

**Solution** :

```bash
pip install xgboost
```

### AdaBoost semble surapprentir

**Solutions** :

- ✅ Réduire `n_estimators`
- ✅ Augmenter `learning_rate` (plus proche de 1.0)
- ✅ Ajouter de la validation croisée

### XGBoost très lent

**Solutions** :

- ✅ Réduire `n_estimators`
- ✅ Augmenter `learning_rate` (moins d'itérations)
- ✅ Réduire `max_depth`
- ✅ Activer GPU : `tree_method='gpu_hist'`

---

## 📚 Ressources Supplémentaires

- 📖 [AdaBoost Documentation (sklearn)](https://scikit-learn.org/stable/modules/ensemble.html#adaboost)
- 📖 [XGBoost Documentation](https://xgboost.readthedocs.io/)
- 🎥 [Gradient Boosting Explication (StatQuest)](https://www.youtube.com/@statquest)
- 📄 [XGBoost Paper Original (2016)](https://arxiv.org/abs/1603.02754)

---

## ✅ Résumé

| Aspect                        | Description                                        |
| ----------------------------- | -------------------------------------------------- |
| **Algorithmes ajoutés**       | AdaBoost, XGBoost                                  |
| **Fichiers modifiés**         | `ml_model.py`, `app.py`, `requirements.txt`        |
| **Nouvelles fonctionnalités** | Support complet des deux algorithmes dans l'API    |
| **Performance**               | XGBoost > AdaBoost > Autres modèles (généralement) |
| **Complexité**                | AdaBoost simple, XGBoost complexe                  |
| **Installation**              | `pip install xgboost>=2.0.0`                       |

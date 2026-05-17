import os
import json
import pandas as pd
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from typing import Any, Dict, Optional

from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, AdaBoostClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

# ── Config ──────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))

app = FastAPI(title="ML Interface API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MLflow import and setup
try:
    import mlflow
    import mlflow.sklearn
    mlruns_path = os.path.join(BASE_DIR, "mlruns").replace("\\", "/")
    mlflow.set_tracking_uri(f"file:///{mlruns_path}")
    mlflow.set_experiment("ML_Interface")
    try:
        mlflow.search_experiments()
        MLFLOW_AVAILABLE = True
    except Exception as e:
        print(f"MLflow storage unavailable or malformed: {e}")
        MLFLOW_AVAILABLE = False
except Exception as e:
    print(f"MLflow not available: {e}")
    MLFLOW_AVAILABLE = False

DATA_PATH  = os.path.join(BASE_DIR, "data", "processed", "data.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models")
os.makedirs(MODELS_DIR, exist_ok=True)

# ── Helpers ──────────────────────────────────────────────────────────────────
def load_dataframe():
    if not os.path.exists(DATA_PATH):
        raise HTTPException(status_code=404, detail=f"Fichier CSV introuvable : {DATA_PATH}")
    return pd.read_csv(DATA_PATH)


def get_model(model_type: str, params: dict):
    """Create a model instance based on type and parameters
    
    Args:
        model_type: Type of model ('KNN', 'SVM', 'RandomForest', 'LogisticRegression', 'AdaBoost', 'XGBoost')
        params: Dictionary of parameters for the model
        
    Returns:
        Configured model instance
    """
    models = {
        "KNN": KNeighborsClassifier(
            **{k: v for k, v in params.items() if k in ["n_neighbors", "weights", "metric"]}
        ),
        "SVM": SVC(
            **{k: v for k, v in params.items() if k in ["C", "kernel", "gamma"]},
            probability=True
        ),
        "RandomForest": RandomForestClassifier(
            **{k: v for k, v in params.items() if k in ["n_estimators", "max_depth", "min_samples_split"]},
            random_state=42
        ),
        "LogisticRegression": LogisticRegression(
            **{k: v for k, v in params.items() if k in ["C", "max_iter", "solver"]},
            random_state=42
        ),
        "AdaBoost": AdaBoostClassifier(
            **{k: v for k, v in params.items() if k in ["n_estimators", "learning_rate", "random_state"]},
            random_state=42
        ),
    }

    if XGBOOST_AVAILABLE:
        models["XGBoost"] = xgb.XGBClassifier(
            **{k: v for k, v in params.items() if k in ["n_estimators", "learning_rate", "max_depth", "random_state", "eval_metric"]},
            random_state=42,
            eval_metric="logloss"
        )

    if model_type not in models:
        raise HTTPException(status_code=400, detail=f"Modèle inconnu : {model_type}")
    return models[model_type]


def get_model_catalog():
    models = [
        {
            "id": "KNN",
            "name": "K-Nearest Neighbors",
            "type": "classification",
            "description": "Voisins les plus proches",
        },
        {
            "id": "SVM",
            "name": "Support Vector Machine",
            "type": "classification",
            "description": "Séparation optimale",
        },
        {
            "id": "RandomForest",
            "name": "Random Forest",
            "type": "classification",
            "description": "Ensemble d'arbres décisionnels",
        },
        {
            "id": "LogisticRegression",
            "name": "Logistic Regression",
            "type": "classification",
            "description": "Régression linéaire pour classification",
        },
        {
            "id": "AdaBoost",
            "name": "AdaBoost",
            "type": "classification",
            "description": "Boosting adaptatif de classificateurs faibles",
        },
    ]
    if XGBOOST_AVAILABLE:
        models.append(
            {
                "id": "XGBoost",
                "name": "XGBoost",
                "type": "classification",
                "description": "Gradient Boosting optimisé",
            }
        )
    return models


def sanitize_mlflow_value(value):
    if isinstance(value, (np.floating, float)):
        if np.isnan(value) or np.isinf(value):
            return None
        return float(value)
    if isinstance(value, (np.integer, int)):
        return int(value)
    if value is None or (isinstance(value, str) and value == "nan"):
        return None
    return value


def get_default_model_params():
    defaults = {
        "KNN":                {"n_neighbors": 5,   "weights": "uniform", "metric": "minkowski"},
        "SVM":                {"C": 1.0,            "kernel": "rbf",      "gamma": "scale"},
        "RandomForest":       {"n_estimators": 100, "max_depth": None,    "min_samples_split": 2},
        "LogisticRegression": {"C": 1.0,            "max_iter": 1000,     "solver": "lbfgs"},
        "AdaBoost":           {"n_estimators": 100, "learning_rate": 1.0, "random_state": 42},
    }
    if XGBOOST_AVAILABLE:
        defaults["XGBoost"] = {
            "n_estimators": 100,
            "learning_rate": 0.1,
            "max_depth": 5,
            "random_state": 42,
        }
    return defaults

# ── Schemas ───────────────────────────────────────────────────────────────────
class PreparePayload(BaseModel):
    target_column: str
    test_size: float = 0.2
    scale: bool = True

class TrainPayload(BaseModel):
    model_type: str
    target_column: str
    params: Dict[str, Any] = {}
    test_size: float = 0.2
    model_name: Optional[str] = None

class ComparePayload(BaseModel):
    model_names: list

class TunePayload(BaseModel):
    model_type: str
    target_column: str
    param_grid: Dict[str, Any]

class VisualizationPayload(BaseModel):
    model_names: list

# ── Health ────────────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok", "message": "API opérationnelle"}

# ── Data Routes ───────────────────────────────────────────────────────────────
@app.get("/data/preview")
def data_preview():
    try:
        df = load_dataframe()
        preview = df.head(10)
        data_object = {
            "head": preview.to_dict(orient="records"),
            "columns": list(df.columns),
            "shape": list(df.shape),
            "missing_values": df.isnull().sum().to_dict(),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        }
        return {
            "status": "success",
            "data": data_object,
            "columns": list(df.columns),
            "shape": list(df.shape),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/data/statistics")
def data_statistics():
    try:
        df = load_dataframe()
        stats = df.describe(include="all").fillna("").to_dict()
        missing = df.isnull().sum().to_dict()
        return {
            "status": "success",
            "statistics": stats,
            "missing_values": missing,
            "shape": list(df.shape),
            "columns": list(df.columns),
            "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/data/prepare")
def data_prepare(payload: PreparePayload):
    try:
        df = load_dataframe()
        if payload.target_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Colonne cible '{payload.target_column}' introuvable")

        X = df.drop(columns=[payload.target_column])
        for col in X.select_dtypes(include="object").columns:
            X[col] = LabelEncoder().fit_transform(X[col].astype(str))

        return {
            "status": "success",
            "message": "Données préparées avec succès",
            "features": list(X.columns),
            "target": payload.target_column,
            "shape": list(X.shape),
            "columns": list(X.columns),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Model Routes ──────────────────────────────────────────────────────────────
@app.get("/models/available")
def models_available():
    return {"status": "success", "models": get_model_catalog()}

@app.get("/models/default-params/{model_type}")
def models_default_params(model_type: str):
    defaults = get_default_model_params()
    if model_type not in defaults:
        raise HTTPException(status_code=404, detail=f"Modèle inconnu : {model_type}")
    return {"status": "success", "params": defaults[model_type]}

@app.post("/models/train")
def models_train(payload: TrainPayload):
    try:
        df = load_dataframe()
        if payload.target_column not in df.columns:
            raise HTTPException(status_code=400, detail=f"Colonne cible '{payload.target_column}' introuvable")

        X = df.drop(columns=[payload.target_column])
        y = df[payload.target_column]

        for col in X.select_dtypes(include="object").columns:
            X[col] = LabelEncoder().fit_transform(X[col].astype(str))

        if y.dtype == object:
            y = LabelEncoder().fit_transform(y.astype(str))
        else:
            unique_y = np.unique(y)
            if not np.array_equal(unique_y, np.arange(unique_y.size)):
                y = LabelEncoder().fit_transform(y)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=payload.test_size, random_state=42
        )
        scaler  = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test  = scaler.transform(X_test)

        model = get_model(payload.model_type, payload.params)
        model_name = payload.model_name or payload.model_type

        if MLFLOW_AVAILABLE:
            with mlflow.start_run(run_name=model_name) as run:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)

                metrics = {
                    "accuracy":  float(accuracy_score(y_test, y_pred)),
                    "precision": float(precision_score(y_test, y_pred, average="weighted", zero_division=0)),
                    "recall":    float(recall_score(y_test, y_pred, average="weighted", zero_division=0)),
                    "f1_score":  float(f1_score(y_test, y_pred, average="weighted", zero_division=0)),
                }
                mlflow.log_params(payload.params)
                mlflow.log_metrics(metrics)
                mlflow.sklearn.log_model(model, "model")
                run_id = run.info.run_id
        else:
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)

            metrics = {
                "accuracy":  float(accuracy_score(y_test, y_pred)),
                "precision": float(precision_score(y_test, y_pred, average="weighted", zero_division=0)),
                "recall":    float(recall_score(y_test, y_pred, average="weighted", zero_division=0)),
                "f1_score":  float(f1_score(y_test, y_pred, average="weighted", zero_division=0)),
            }
            run_id = "local"

        model_path = os.path.join(MODELS_DIR, f"{model_name}.pkl")
        joblib.dump({"model": model, "scaler": scaler}, model_path)

        return {
            "status":     "success",
            "model_type": payload.model_type,
            "model_name": model_name,
            "run_id":     run_id,
            "metrics":    metrics,
            "params":     payload.params,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/models/list")
def models_list():
    try:
        if MLFLOW_AVAILABLE:
            runs = mlflow.search_runs(order_by=["start_time DESC"])
            models = []
            for _, row in runs.iterrows():
                models.append({
                    "run_id":     row.get("run_id", ""),
                    "model_name": row.get("tags.mlflow.runName", ""),
                    "status":     row.get("status", ""),
                    "metrics": {
                        "accuracy":  sanitize_mlflow_value(row.get("metrics.accuracy")),
                        "precision": sanitize_mlflow_value(row.get("metrics.precision")),
                        "recall":    sanitize_mlflow_value(row.get("metrics.recall")),
                        "f1_score":  sanitize_mlflow_value(row.get("metrics.f1_score")),
                    },
                })
        else:
            models = []
        return {"status": "success", "models": jsonable_encoder(models)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/models/compare")
def models_compare(payload: ComparePayload):
    try:
        if MLFLOW_AVAILABLE:
            runs = mlflow.search_runs(order_by=["start_time DESC"])
            results = []
            for name in payload.model_names:
                filtered = runs[runs["tags.mlflow.runName"] == name]
                if not filtered.empty:
                    row = filtered.iloc[0]
                    results.append({
                        "model_name": name,
                        "metrics": {
                            "accuracy":  sanitize_mlflow_value(row.get("metrics.accuracy")),
                            "precision": sanitize_mlflow_value(row.get("metrics.precision")),
                            "recall":    sanitize_mlflow_value(row.get("metrics.recall")),
                            "f1_score":  sanitize_mlflow_value(row.get("metrics.f1_score")),
                        }
                    })
        else:
            results = []
        return {"status": "success", "comparison": jsonable_encoder(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/models/save/{model_name}")
def models_save(model_name: str):
    path = os.path.join(MODELS_DIR, f"{model_name}.pkl")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"Modèle '{model_name}' non trouvé")
    return {"status": "success", "message": f"Modèle '{model_name}' sauvegardé", "path": path}

@app.post("/models/load/{model_name}")
def models_load(model_name: str):
    path = os.path.join(MODELS_DIR, f"{model_name}.pkl")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"Modèle '{model_name}' non trouvé")
    return {"status": "success", "message": f"Modèle '{model_name}' chargé"}

# ── Tuning Routes ──────────────────────────────────────────────────────────────
@app.post("/tune/grid-search")
def tune_grid_search(payload: TunePayload):
    try:
        df = load_dataframe()
        X  = df.drop(columns=[payload.target_column])
        y  = df[payload.target_column]
        for col in X.select_dtypes(include="object").columns:
            X[col] = LabelEncoder().fit_transform(X[col].astype(str))
        if y.dtype == object:
            y = LabelEncoder().fit_transform(y.astype(str))

        model  = get_model(payload.model_type, {})
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        gs = GridSearchCV(model, payload.param_grid, cv=5, scoring="accuracy", n_jobs=-1)
        gs.fit(X_scaled, y)

        return {
            "status":       "success",
            "best_params":  gs.best_params_,
            "best_score":   float(gs.best_score_),
            "model_type":   payload.model_type,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Visualization Routes ──────────────────────────────────────────────────────
@app.get("/visualize/confusion-matrix/{model_name}")
def confusion_matrix_route(model_name: str):
    path = os.path.join(MODELS_DIR, f"{model_name}.pkl")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail=f"Modèle '{model_name}' non entraîné")
    return {"status": "success", "model_name": model_name, "matrix": []}

@app.post("/visualize/model-comparison")
def model_comparison_viz(payload: VisualizationPayload):
    try:
        runs = mlflow.search_runs(order_by=["start_time DESC"])
        results = []
        for name in payload.model_names:
            filtered = runs[runs["tags.mlflow.runName"] == name]
            if not filtered.empty:
                row = filtered.iloc[0]
                results.append({
                    "model": name,
                    "accuracy":  sanitize_mlflow_value(row.get("metrics.accuracy", 0)),
                    "f1_score":  sanitize_mlflow_value(row.get("metrics.f1_score", 0)),
                    "precision": sanitize_mlflow_value(row.get("metrics.precision", 0)),
                    "recall":    sanitize_mlflow_value(row.get("metrics.recall", 0)),
                })
        return {"status": "success", "data": jsonable_encoder(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Experiments Routes ────────────────────────────────────────────────────────────────
@app.get("/experiments/history")
def experiments_history():
    try:
        if MLFLOW_AVAILABLE:
            runs = mlflow.search_runs(order_by=["start_time DESC"])
            experiments = []
            for _, row in runs.iterrows():
                experiments.append({
                    "run_id":     row.get("run_id", ""),
                    "model_name": row.get("tags.mlflow.runName", "Inconnu"),
                    "model_type": row.get("tags.mlflow.runName", "Inconnu"),
                    "status":     row.get("status", "FINISHED"),
                    "start_time": str(row.get("start_time", "")),
                    "metrics": {
                        "accuracy":  sanitize_mlflow_value(row.get("metrics.accuracy")),
                        "precision": sanitize_mlflow_value(row.get("metrics.precision")),
                        "recall":    sanitize_mlflow_value(row.get("metrics.recall")),
                        "f1_score":  sanitize_mlflow_value(row.get("metrics.f1_score")),
                    },
                    "params": {
                        k.replace("params.", ""): sanitize_mlflow_value(v)
                        for k, v in row.items()
                        if k.startswith("params.")
                    },
                })
        else:
            experiments = []
        return {"status": "success", "experiments": jsonable_encoder(experiments)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Run ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)

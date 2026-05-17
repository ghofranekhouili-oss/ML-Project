import numpy as np
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, AdaBoostClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
import joblib
import os

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

class MLModel:
    """Wrapper for ML model training and evaluation"""
    
    MODELS = {
        'svm': SVC,
        'random_forest': RandomForestClassifier,
        'knn': KNeighborsClassifier,
        'logistic_regression': LogisticRegression,
        'neural_network': MLPClassifier,
        'gradient_boosting': GradientBoostingClassifier,
        'adaboost': AdaBoostClassifier,
        'xgboost': xgb.XGBClassifier if XGBOOST_AVAILABLE else None
    }
    
    DEFAULT_PARAMS = {
        'svm': {'kernel': 'rbf', 'C': 1.0},
        'random_forest': {'n_estimators': 100, 'max_depth': 10},
        'knn': {'n_neighbors': 5},
        'logistic_regression': {'max_iter': 200},
        'neural_network': {'hidden_layer_sizes': (100, 50), 'max_iter': 200},
        'gradient_boosting': {'n_estimators': 100, 'learning_rate': 0.1},
        'adaboost': {
            'n_estimators': 100,
            'learning_rate': 1.0,
            'random_state': 42
        
        Args:
            model_type (str): Type of model to create
            params (dict): Model parameters
        """
        if model_type not in self.MODELS:
            raise ValueError(f"Model type '{model_type}' not supported")
        
        if model_type == 'xgboost' and not XGBOOST_AVAILABLE:
            raise ValueError("XGBoost is not installed. Install with: pip install xgboost
            'n_estimators': 100,
            'learning_rate': 0.1,
            'max_depth': 5,
            'random_state': 42,
            'eval_metric': 'logloss'
        }
    }
    
    def __init__(self, model_type='random_forest', params=None):
        """Initialize ML model"""
        if model_type not in self.MODELS:
            raise ValueError(f"Model type '{model_type}' not supported")
        
        self.model_type = model_type
        self.model = None
        self.trained = False
        self.metrics = {}
        self.params = params or self.DEFAULT_PARAMS[model_type]
        
        # Create model with params
        try:
            self.model = self.MODELS[model_type](**self.params)
        except Exception as e:
            # Fallback to default params if there's an error
            self.model = self.MODELS[model_type](**self.DEFAULT_PARAMS[model_type])
    
    def train(self, X_train, y_train):
        """Train the model"""
        try:
            self.model.fit(X_train, y_train)
            self.trained = True
            return {'status': 'success', 'message': f'{self.model_type} model trained'}
        except Exception as e:
            raise Exception(f"Error training model: {str(e)}")
    
    def predict(self, X):
        """Make predictions"""
        if not self.trained:
            raise Exception("Model not trained. Call train() first.")
        return self.model.predict(X)
    
    def predict_proba(self, X):
        """Get prediction probabilities"""
        if not self.trained:
            raise Exception("Model not trained")
        
        if not hasattr(self.model, 'predict_proba'):
            # Some models don't have predict_proba, use decision_function
            return self.model.decision_function(X)
        
        return self.model.predict_proba(X)
    
    def evaluate(self, X_test, y_test):
        """Evaluate model on test set"""
        if not self.trained:
            raise Exception("Model not trained")
        
        y_pred = self.predict(X_test)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        self.metrics = {
            'accuracy': float(accuracy),
            'precision': float(precision),
            'recall': float(recall),
            'f1_score': float(f1),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
        }
        
        # Add ROC-AUC if binary classification
        try:
            if len(np.unique(y_test)) == 2:
                y_proba = self.predict_proba(X_test)
                if y_proba.ndim > 1:
                    y_proba = y_proba[:, 1]
                roc_auc = roc_auc_score(y_test, y_proba)
                self.metrics['roc_auc'] = float(roc_auc)
        except:
            pass
        
        return self.metrics
    
    def save(self, filepath):
        """Save model to disk"""
        try:
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            joblib.dump(self, filepath)
            return {'status': 'success', 'path': filepath}
        except Exception as e:
            raise Exception(f"Error saving model: {str(e)}")
    
    @staticmethod
    def load(filepath):
        """Load model from disk"""
        try:
            return joblib.load(filepath)
        except Exception as e:
            raise Exception(f"Error loading model: {str(e)}")

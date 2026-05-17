"""
Example Script - AdaBoost and XGBoost Usage
=============================================

This script demonstrates how to use AdaBoost and XGBoost models
with the ML backend for classification tasks.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import matplotlib.pyplot as plt
import seaborn as sns

# Import our MLModel wrapper
from backend.ml_model import MLModel


def example_1_adaboost_basic():
    """Basic AdaBoost example"""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic AdaBoost Model")
    print("="*60)
    
    # Load data (assuming data.csv exists)
    df = pd.read_csv("backend/data/processed/data.csv")
    print(f"\n📊 Data shape: {df.shape}")
    print(f"📊 Columns: {df.columns.tolist()}")
    
    # Prepare data
    target_col = df.columns[-1]  # Assume last column is target
    X = df.drop(columns=[target_col])
    y = df[target_col]
    
    # Encode categorical variables
    for col in X.select_dtypes(include='object').columns:
        X[col] = LabelEncoder().fit_transform(X[col].astype(str))
    if y.dtype == object:
        y = LabelEncoder().fit_transform(y.astype(str))
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Normalize data
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    print(f"\n🔄 Training set: {X_train.shape}")
    print(f"🔄 Test set: {X_test.shape}")
    
    # Create and train AdaBoost model with default parameters
    print("\n🚀 Creating AdaBoost model with default parameters...")
    model = MLModel(model_type='adaboost')
    print(f"   Model type: {model.model_type}")
    print(f"   Parameters: {model.params}")
    
    print("\n📚 Training AdaBoost...")
    model.train(X_train, y_train)
    
    print("\n🎯 Evaluating on test set...")
    metrics = model.evaluate(X_test, y_test)
    
    print("\n✅ Results:")
    print(f"   Accuracy:  {metrics['accuracy']:.4f}")
    print(f"   Precision: {metrics['precision']:.4f}")
    print(f"   Recall:    {metrics['recall']:.4f}")
    print(f"   F1-Score:  {metrics['f1_score']:.4f}")
    
    return model, metrics


def example_2_xgboost_tuned():
    """XGBoost with custom parameters"""
    print("\n" + "="*60)
    print("EXAMPLE 2: XGBoost with Tuned Parameters")
    print("="*60)
    
    # Load data
    df = pd.read_csv("backend/data/processed/data.csv")
    
    # Prepare data (same as before)
    target_col = df.columns[-1]
    X = df.drop(columns=[target_col])
    y = df[target_col]
    
    for col in X.select_dtypes(include='object').columns:
        X[col] = LabelEncoder().fit_transform(X[col].astype(str))
    if y.dtype == object:
        y = LabelEncoder().fit_transform(y.astype(str))
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # Custom parameters for XGBoost
    custom_params = {
        'n_estimators': 200,      # More trees for better performance
        'learning_rate': 0.05,    # Smaller steps, more iterations
        'max_depth': 6,           # Slightly deeper trees
        'random_state': 42,
        'eval_metric': 'logloss'
    }
    
    print(f"\n🔧 Custom parameters:")
    for key, value in custom_params.items():
        print(f"   {key}: {value}")
    
    print("\n🚀 Creating XGBoost model with custom parameters...")
    model = MLModel(model_type='xgboost', params=custom_params)
    
    print("\n📚 Training XGBoost...")
    model.train(X_train, y_train)
    
    print("\n🎯 Evaluating on test set...")
    metrics = model.evaluate(X_test, y_test)
    
    print("\n✅ Results:")
    print(f"   Accuracy:  {metrics['accuracy']:.4f}")
    print(f"   Precision: {metrics['precision']:.4f}")
    print(f"   Recall:    {metrics['recall']:.4f}")
    print(f"   F1-Score:  {metrics['f1_score']:.4f}")
    
    return model, metrics


def example_3_comparison():
    """Compare AdaBoost vs XGBoost"""
    print("\n" + "="*60)
    print("EXAMPLE 3: AdaBoost vs XGBoost Comparison")
    print("="*60)
    
    # Load and prepare data
    df = pd.read_csv("backend/data/processed/data.csv")
    target_col = df.columns[-1]
    X = df.drop(columns=[target_col])
    y = df[target_col]
    
    for col in X.select_dtypes(include='object').columns:
        X[col] = LabelEncoder().fit_transform(X[col].astype(str))
    if y.dtype == object:
        y = LabelEncoder().fit_transform(y.astype(str))
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # Train both models
    results = {}
    
    print("\n🚀 Training AdaBoost...")
    ada_model = MLModel(model_type='adaboost')
    ada_model.train(X_train, y_train)
    ada_metrics = ada_model.evaluate(X_test, y_test)
    results['AdaBoost'] = ada_metrics
    
    print("\n🚀 Training XGBoost...")
    xgb_model = MLModel(model_type='xgboost')
    xgb_model.train(X_train, y_train)
    xgb_metrics = xgb_model.evaluate(X_test, y_test)
    results['XGBoost'] = xgb_metrics
    
    # Compare results
    print("\n📊 Comparison Results:")
    print("\n" + "-"*60)
    print(f"{'Metric':<15} {'AdaBoost':<15} {'XGBoost':<15} {'Winner':<15}")
    print("-"*60)
    
    for metric in ['accuracy', 'precision', 'recall', 'f1_score']:
        ada_val = results['AdaBoost'][metric]
        xgb_val = results['XGBoost'][metric]
        winner = 'XGBoost 🏆' if xgb_val > ada_val else 'AdaBoost 🏆'
        print(f"{metric:<15} {ada_val:<15.4f} {xgb_val:<15.4f} {winner:<15}")
    
    print("-"*60)
    
    return results


def example_4_predictions():
    """Make predictions with both models"""
    print("\n" + "="*60)
    print("EXAMPLE 4: Making Predictions")
    print("="*60)
    
    # Load and prepare data
    df = pd.read_csv("backend/data/processed/data.csv")
    target_col = df.columns[-1]
    X = df.drop(columns=[target_col])
    y = df[target_col]
    
    for col in X.select_dtypes(include='object').columns:
        X[col] = LabelEncoder().fit_transform(X[col].astype(str))
    if y.dtype == object:
        y = LabelEncoder().fit_transform(y.astype(str))
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # Train models
    ada_model = MLModel(model_type='adaboost')
    ada_model.train(X_train, y_train)
    
    xgb_model = MLModel(model_type='xgboost')
    xgb_model.train(X_train, y_train)
    
    # Get predictions for first 5 test samples
    print("\n🔮 Predictions for first 5 test samples:")
    print("-"*60)
    
    X_sample = X_test[:5]
    y_sample = y_test[:5]
    
    ada_pred = ada_model.predict(X_sample)
    xgb_pred = xgb_model.predict(X_sample)
    
    # Get probabilities if available
    try:
        ada_proba = ada_model.predict_proba(X_sample)
        xgb_proba = xgb_model.predict_proba(X_sample)
    except:
        ada_proba = None
        xgb_proba = None
    
    for i in range(5):
        print(f"\nSample {i+1}:")
        print(f"  True label:        {y_sample.iloc[i]}")
        print(f"  AdaBoost pred:     {ada_pred[i]}")
        print(f"  XGBoost pred:      {xgb_pred[i]}")
        
        if ada_proba is not None:
            if ada_proba.ndim > 1 and ada_proba.shape[1] > 1:
                print(f"  AdaBoost conf:     {max(ada_proba[i]):.4f}")
            else:
                print(f"  AdaBoost conf:     {ada_proba[i]:.4f}")
        
        if xgb_proba is not None:
            if xgb_proba.ndim > 1 and xgb_proba.shape[1] > 1:
                print(f"  XGBoost conf:      {max(xgb_proba[i]):.4f}")
            else:
                print(f"  XGBoost conf:      {xgb_proba[i]:.4f}")


def example_5_model_persistence():
    """Save and load models"""
    print("\n" + "="*60)
    print("EXAMPLE 5: Model Persistence (Save/Load)")
    print("="*60)
    
    # Load and prepare data
    df = pd.read_csv("backend/data/processed/data.csv")
    target_col = df.columns[-1]
    X = df.drop(columns=[target_col])
    y = df[target_col]
    
    for col in X.select_dtypes(include='object').columns:
        X[col] = LabelEncoder().fit_transform(X[col].astype(str))
    if y.dtype == object:
        y = LabelEncoder().fit_transform(y.astype(str))
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # Train and save model
    print("\n💾 Training and saving AdaBoost model...")
    model = MLModel(model_type='adaboost')
    model.train(X_train, y_train)
    
    save_path = "backend/models/adaboost_model.joblib"
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    result = model.save(save_path)
    print(f"   ✅ Model saved to: {result['path']}")
    
    # Load model
    print("\n📂 Loading model from disk...")
    loaded_model = MLModel.load(save_path)
    print(f"   ✅ Model loaded successfully")
    print(f"   Model type: {loaded_model.model_type}")
    print(f"   Model trained: {loaded_model.trained}")
    
    # Use loaded model
    print("\n🔮 Making predictions with loaded model...")
    predictions = loaded_model.predict(X_test[:5])
    print(f"   Predictions: {predictions}")
    
    # Save XGBoost model
    print("\n💾 Training and saving XGBoost model...")
    xgb_model = MLModel(model_type='xgboost')
    xgb_model.train(X_train, y_train)
    
    xgb_save_path = "backend/models/xgboost_model.joblib"
    xgb_result = xgb_model.save(xgb_save_path)
    print(f"   ✅ Model saved to: {xgb_result['path']}")


# ============================================================================
# Main execution
# ============================================================================

if __name__ == "__main__":
    print("\n🎓 ML Models - AdaBoost and XGBoost Examples")
    print("=" * 60)
    
    try:
        # Run examples
        example_1_adaboost_basic()
        example_2_xgboost_tuned()
        example_3_comparison()
        example_4_predictions()
        example_5_model_persistence()
        
        print("\n" + "="*60)
        print("✅ All examples completed successfully!")
        print("="*60)
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
        print("   Make sure 'backend/data/processed/data.csv' exists")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("   Make sure all dependencies are installed:")
        print("   pip install -r backend/requirements.txt")


#!/usr/bin/env python
"""
Script de Démonstration - AdaBoost et XGBoost
==============================================

Ce script démontre comment utiliser les nouveaux modèles
AdaBoost et XGBoost du projet ML.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

# Import des nécessités
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import pandas as pd
import numpy as np

# Import de notre modèle ML
from backend.ml_model import MLModel

def demo_adaboost():
    """Démonstration AdaBoost"""
    print("\n" + "="*60)
    print("DÉMONSTRATION 1 : AdaBoost")
    print("="*60)
    
    # Créer un dataset de test
    print("\n📊 Création d'un dataset synthétique...")
    X, y = make_classification(
        n_samples=500,
        n_features=20,
        n_informative=15,
        n_redundant=5,
        random_state=42
    )
    
    # Diviser les données
    print("🔄 Division train/test...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Normaliser
    print("📈 Normalisation des données...")
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # Créer le modèle AdaBoost
    print("\n🚀 Création du modèle AdaBoost...")
    model = MLModel(model_type='adaboost')
    print(f"   Type: {model.model_type}")
    print(f"   Paramètres: {model.params}")
    
    # Entraîner
    print("\n📚 Entraînement du modèle...")
    model.train(X_train, y_train)
    print("   ✅ Entraînement terminé!")
    
    # Évaluer
    print("\n🎯 Évaluation sur les données de test...")
    metrics = model.evaluate(X_test, y_test)
    
    print("\n✨ RÉSULTATS ADABOOST:")
    print(f"   Accuracy:  {metrics['accuracy']:.4f}")
    print(f"   Precision: {metrics['precision']:.4f}")
    print(f"   Recall:    {metrics['recall']:.4f}")
    print(f"   F1-Score:  {metrics['f1_score']:.4f}")
    
    return metrics


def demo_xgboost():
    """Démonstration XGBoost"""
    print("\n" + "="*60)
    print("DÉMONSTRATION 2 : XGBoost")
    print("="*60)
    
    try:
        # Créer un dataset de test
        print("\n📊 Création d'un dataset synthétique...")
        X, y = make_classification(
            n_samples=500,
            n_features=20,
            n_informative=15,
            n_redundant=5,
            random_state=42
        )
        
        # Diviser les données
        print("🔄 Division train/test...")
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Normaliser
        print("📈 Normalisation des données...")
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)
        
        # Créer le modèle XGBoost
        print("\n🚀 Création du modèle XGBoost...")
        model = MLModel(model_type='xgboost')
        print(f"   Type: {model.model_type}")
        print(f"   Paramètres: {model.params}")
        
        # Entraîner
        print("\n📚 Entraînement du modèle...")
        model.train(X_train, y_train)
        print("   ✅ Entraînement terminé!")
        
        # Évaluer
        print("\n🎯 Évaluation sur les données de test...")
        metrics = model.evaluate(X_test, y_test)
        
        print("\n✨ RÉSULTATS XGBOOST:")
        print(f"   Accuracy:  {metrics['accuracy']:.4f}")
        print(f"   Precision: {metrics['precision']:.4f}")
        print(f"   Recall:    {metrics['recall']:.4f}")
        print(f"   F1-Score:  {metrics['f1_score']:.4f}")
        
        return metrics
        
    except ValueError as e:
        print(f"\n❌ Erreur: {e}")
        print("   XGBoost n'est pas installé.")
        print("   Installation: pip install xgboost>=2.0.0")
        return None


def demo_comparison(ada_metrics, xgb_metrics):
    """Comparaison des deux modèles"""
    print("\n" + "="*60)
    print("DÉMONSTRATION 3 : Comparaison AdaBoost vs XGBoost")
    print("="*60)
    
    if xgb_metrics is None:
        print("\n❌ Impossible de comparer (XGBoost non disponible)")
        return
    
    print("\n📊 COMPARAISON DES PERFORMANCES:")
    print("-" * 60)
    print(f"{'Métrique':<15} {'AdaBoost':<15} {'XGBoost':<15} {'Gagnant':<15}")
    print("-" * 60)
    
    for metric in ['accuracy', 'precision', 'recall', 'f1_score']:
        ada_val = ada_metrics[metric]
        xgb_val = xgb_metrics[metric]
        winner = "✅ XGBoost" if xgb_val > ada_val else "✅ AdaBoost"
        print(f"{metric:<15} {ada_val:<15.4f} {xgb_val:<15.4f} {winner:<15}")
    
    print("-" * 60)


def main():
    """Fonction principale"""
    print("\n" + "🎓 DÉMONSTRATION - AdaBoost et XGBoost".center(60))
    print("=" * 60)
    
    try:
        # Exécuter les démonstrations
        ada_metrics = demo_adaboost()
        xgb_metrics = demo_xgboost()
        demo_comparison(ada_metrics, xgb_metrics)
        
        print("\n" + "="*60)
        print("✅ DÉMONSTRATION COMPLÈTE!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

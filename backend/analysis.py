"""
Analyse complète du modèle Random Forest et comparaison avec Decision Tree
Addresses all 5 requirements:
1. Feature importance analysis with visualization
2. Prediction stability analysis
3. Error analysis
4. Bias and Variance analysis with hyperparameter tuning
5. Random Forest vs Decision Tree comparison
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)
import os
import json
import warnings
warnings.filterwarnings('ignore')

# ═══════════════════════════════════════════════════════════════════════════════
# 1. FEATURE IMPORTANCE ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

class FeatureImportanceAnalyzer:
    """Analyze and visualize feature importance from Random Forest"""
    
    def __init__(self, model, feature_names, X_test=None, y_test=None):
        self.model = model
        self.feature_names = feature_names
        self.X_test = X_test
        self.y_test = y_test
        
    def get_importance(self):
        """Extract feature importances"""
        if hasattr(self.model, 'feature_importances_'):
            importances = self.model.feature_importances_
            indices = np.argsort(importances)[::-1]
            
            results = {
                'features': [self.feature_names[i] for i in indices],
                'importances': [float(importances[i]) for i in indices],
                'indices': [int(i) for i in indices]
            }
            return results, indices
        return None, None
    
    def visualize_importance(self, top_n=10, output_path='feature_importance.png'):
        """Create visualization of feature importance"""
        results, indices = self.get_importance()
        
        if results is None:
            print("Model does not support feature importance extraction")
            return
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # Bar plot
        top_indices = indices[:top_n]
        top_features = [results['features'][i] for i in range(top_n)]
        top_importances = [results['importances'][i] for i in range(top_n)]
        
        colors = plt.cm.viridis(np.linspace(0, 1, top_n))
        ax1.barh(range(top_n), top_importances[::-1], color=colors[::-1])
        ax1.set_yticks(range(top_n))
        ax1.set_yticklabels(top_features[::-1])
        ax1.set_xlabel('Importance Score', fontsize=12)
        ax1.set_title(f'Top {top_n} Feature Importances (Random Forest)', fontsize=14, fontweight='bold')
        ax1.invert_yaxis()
        
        # Pie chart of top 3
        top_3_features = results['features'][:3]
        top_3_importances = results['importances'][:3]
        other_importance = sum(results['importances'][3:])
        
        pie_features = top_3_features + ['Others']
        pie_importances = top_3_importances + [other_importance]
        colors_pie = plt.cm.Set3(np.linspace(0, 1, 4))
        
        wedges, texts, autotexts = ax2.pie(pie_importances, labels=pie_features, autopct='%1.1f%%',
                                             colors=colors_pie, startangle=90, textprops={'fontsize': 11})
        ax2.set_title('Distribution des 3 Features Principales', fontsize=14, fontweight='bold')
        
        for autotext in autotexts:
            autotext.set_color('black')
            autotext.set_fontweight('bold')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✓ Feature importance visualization saved: {output_path}")
        plt.close()
        
        return results
    
    def analyze_top_3(self, results):
        """Analyze top 3 most important features"""
        print("\n" + "="*80)
        print("ANALYSE DES 3 FEATURES LES PLUS IMPORTANTES")
        print("="*80)
        
        top_3 = results['features'][:3]
        top_3_importance = results['importances'][:3]
        
        for i, (feature, importance) in enumerate(zip(top_3, top_3_importance), 1):
            print(f"\n{i}. {feature}")
            print(f"   Importance Score: {importance:.4f} ({importance*100:.2f}%)")
            
            if self.X_test is not None:
                feature_idx = results['features'].index(feature)
                print(f"   Mean value: {self.X_test.iloc[:, feature_idx].mean():.2f}")
                print(f"   Std value: {self.X_test.iloc[:, feature_idx].std():.2f}")
        
        print("\n📝 Observations:")
        print(f"   - Les 3 features principales représentent {sum(top_3_importance)*100:.2f}% de l'importance totale")
        print(f"   - Cela suggère que le modèle dépend fortement de peu de variables")
        print(f"   - Les features '{top_3[0]}' et '{top_3[1]}' sont critiques pour la classification")


# ═══════════════════════════════════════════════════════════════════════════════
# 2. PREDICTION STABILITY ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

class PredictionStabilityAnalyzer:
    """Test prediction stability with different random_states"""
    
    def __init__(self, X_train, y_train, X_test, y_test):
        self.X_train = X_train
        self.y_train = y_train
        self.X_test = X_test
        self.y_test = y_test
        
    def test_stability(self, random_states=None, model_params=None):
        """Test model stability across different random seeds"""
        if random_states is None:
            random_states = [0, 42, 123, 456, 789]
        
        if model_params is None:
            model_params = {'n_estimators': 100, 'max_depth': 10}
        
        results = []
        
        print("\n" + "="*80)
        print("ANALYSE DE STABILITÉ DES PRÉDICTIONS")
        print("="*80)
        print(f"\nTest avec {len(random_states)} random_states différents...\n")
        
        for rs in random_states:
            model = RandomForestClassifier(random_state=rs, **model_params)
            model.fit(self.X_train, self.y_train)
            
            accuracy = accuracy_score(self.y_test, model.predict(self.X_test))
            f1 = f1_score(self.y_test, model.predict(self.X_test), average='weighted', zero_division=0)
            
            results.append({
                'random_state': rs,
                'accuracy': accuracy,
                'f1_score': f1
            })
            print(f"random_state={rs:3d}: Accuracy={accuracy:.4f}, F1-Score={f1:.4f}")
        
        df_results = pd.DataFrame(results)
        
        # Calculate statistics
        accuracy_std = df_results['accuracy'].std()
        accuracy_mean = df_results['accuracy'].mean()
        f1_std = df_results['f1_score'].std()
        
        print("\n" + "-"*80)
        print("STATISTIQUES DE STABILITÉ:")
        print("-"*80)
        print(f"Accuracy - Mean: {accuracy_mean:.4f}, Std: {accuracy_std:.4f}, CV: {accuracy_std/accuracy_mean*100:.2f}%")
        print(f"F1-Score - Mean: {df_results['f1_score'].mean():.4f}, Std: {f1_std:.4f}")
        
        # Visualization
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Plot 1: Accuracy across different random states
        axes[0].plot(df_results['random_state'].astype(str), df_results['accuracy'], 
                    marker='o', linewidth=2, markersize=8, color='#2E86AB')
        axes[0].axhline(y=accuracy_mean, color='red', linestyle='--', label=f'Mean: {accuracy_mean:.4f}')
        axes[0].fill_between(range(len(df_results)), 
                            accuracy_mean - accuracy_std, 
                            accuracy_mean + accuracy_std, 
                            alpha=0.2, color='red', label='±1 Std')
        axes[0].set_xlabel('Random State', fontsize=12)
        axes[0].set_ylabel('Accuracy', fontsize=12)
        axes[0].set_title('Stabilité des Prédictions (Accuracy)', fontsize=13, fontweight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        axes[0].set_ylim([accuracy_mean - 3*accuracy_std, accuracy_mean + 3*accuracy_std])
        
        # Plot 2: Distribution
        axes[1].hist(df_results['accuracy'], bins=5, color='#A23B72', alpha=0.7, edgecolor='black')
        axes[1].axvline(x=accuracy_mean, color='red', linestyle='--', linewidth=2, label='Mean')
        axes[1].set_xlabel('Accuracy', fontsize=12)
        axes[1].set_ylabel('Frequency', fontsize=12)
        axes[1].set_title('Distribution de l\'Accuracy', fontsize=13, fontweight='bold')
        axes[1].legend()
        
        plt.tight_layout()
        plt.savefig('prediction_stability.png', dpi=300, bbox_inches='tight')
        print(f"\n✓ Visualization saved: prediction_stability.png")
        plt.close()
        
        # Robustness assessment
        print("\n📊 ÉVALUATION DE LA ROBUSTESSE:")
        if accuracy_std < 0.02:
            print("   ✓ TRÈS ROBUSTE: Variabilité très faible (< 2%)")
        elif accuracy_std < 0.05:
            print("   ✓ ROBUSTE: Variabilité faible (< 5%)")
        else:
            print("   ⚠ INSTABLE: Variabilité importante (> 5%)")
        
        return df_results


# ═══════════════════════════════════════════════════════════════════════════════
# 3. ERROR ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

class ErrorAnalyzer:
    """Analyze misclassified examples"""
    
    def __init__(self, model, X_test, y_test, feature_names, X_test_original=None):
        self.model = model
        self.X_test = X_test
        self.y_test = y_test
        self.feature_names = feature_names
        self.X_test_original = X_test_original if X_test_original is not None else X_test
        
    def find_errors(self):
        """Find misclassified examples"""
        y_pred = self.model.predict(self.X_test)
        y_pred_proba = self.model.predict_proba(self.X_test)
        
        # Find errors
        errors = y_pred != self.y_test
        error_indices = np.where(errors)[0]
        
        print("\n" + "="*80)
        print("ANALYSE DES ERREURS DE CLASSIFICATION")
        print("="*80)
        print(f"\nNombre total d'erreurs: {len(error_indices)} / {len(self.y_test)} ({len(error_indices)/len(self.y_test)*100:.2f}%)")
        
        if len(error_indices) == 0:
            print("✓ Aucune erreur de classification!")
            return None
        
        return error_indices, y_pred, y_pred_proba
    
    def analyze_top_errors(self, n_examples=3):
        """Analyze top misclassified examples"""
        result = self.find_errors()
        if result is None:
            return
        
        error_indices, y_pred, y_pred_proba = result
        
        # Calculate error confidence
        error_confidences = []
        for idx in error_indices:
            pred_class = y_pred[idx]
            confidence = y_pred_proba[idx][pred_class]
            error_confidences.append(confidence)
        
        # Sort by confidence (high confidence errors are more interesting)
        sorted_indices = np.argsort(error_confidences)[::-1][:n_examples]
        
        print(f"\n📌 Analyse des {n_examples} erreurs les plus confiantes:")
        print("-"*80)
        
        for i, idx in enumerate(sorted_indices, 1):
            print(f"\n{i}. Exemple {idx + 1}")
            print(f"   Classe réelle: {self.y_test.iloc[idx]}")
            print(f"   Classe prédite: {y_pred[idx]}")
            print(f"   Confiance de la prédiction: {y_pred_proba[idx][y_pred[idx]]:.4f}")
            
            print(f"   Valeurs des features:")
            for j, feat in enumerate(self.feature_names):
                print(f"      - {feat}: {self.X_test_original.iloc[idx, j]:.2f}")
        
        # Pattern analysis
        print("\n📊 ANALYSE DES PATTERNS D'ERREURS:")
        print("-"*80)
        
        # Check if certain classes are more prone to errors
        class_error_rates = {}
        for class_label in np.unique(self.y_test):
            class_mask = self.y_test == class_label
            class_errors = errors[class_mask].sum()
            class_total = class_mask.sum()
            error_rate = class_errors / class_total if class_total > 0 else 0
            class_error_rates[class_label] = error_rate
        
        for class_label, error_rate in sorted(class_error_rates.items(), 
                                             key=lambda x: x[1], reverse=True):
            print(f"   Classe {class_label}: {error_rate*100:.2f}% mal classée")
        
        # Visualization
        self._visualize_errors(error_indices, y_pred, y_pred_proba)
    
    def _visualize_errors(self, error_indices, y_pred, y_pred_proba):
        """Visualize error analysis"""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Error distribution by predicted class
        error_pred_classes = y_pred[error_indices]
        error_counts = pd.Series(error_pred_classes).value_counts().sort_index()
        
        axes[0].bar(error_counts.index, error_counts.values, color='#E63946', alpha=0.7, edgecolor='black')
        axes[0].set_xlabel('Classe Prédite (Incorrecte)', fontsize=12)
        axes[0].set_ylabel('Nombre d\'Erreurs', fontsize=12)
        axes[0].set_title('Distribution des Erreurs par Classe Prédite', fontsize=13, fontweight='bold')
        axes[0].grid(True, alpha=0.3, axis='y')
        
        # Confidence distribution of errors
        error_confidences = [y_pred_proba[idx][y_pred[idx]] for idx in error_indices]
        
        axes[1].hist(error_confidences, bins=15, color='#F77F00', alpha=0.7, edgecolor='black')
        axes[1].set_xlabel('Confiance de la Prédiction', fontsize=12)
        axes[1].set_ylabel('Nombre d\'Erreurs', fontsize=12)
        axes[1].set_title('Confiance des Prédictions Erronées', fontsize=13, fontweight='bold')
        axes[1].axvline(x=np.mean(error_confidences), color='red', linestyle='--', 
                       linewidth=2, label=f'Mean: {np.mean(error_confidences):.3f}')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig('error_analysis.png', dpi=300, bbox_inches='tight')
        print(f"\n✓ Error visualization saved: error_analysis.png")
        plt.close()


# ═══════════════════════════════════════════════════════════════════════════════
# 4. BIAS AND VARIANCE ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

class BiasVarianceAnalyzer:
    """Analyze bias-variance tradeoff with different hyperparameters"""
    
    def __init__(self, X_train, y_train, X_test, y_test):
        self.X_train = X_train
        self.y_train = y_train
        self.X_test = X_test
        self.y_test = y_test
        
    def test_hyperparameters(self, n_estimators_list=None, max_depth_list=None):
        """Test various hyperparameter combinations"""
        if n_estimators_list is None:
            n_estimators_list = [10, 50, 100, 200, 300]
        if max_depth_list is None:
            max_depth_list = [3, 5, 10, 15, None]
        
        results = []
        
        print("\n" + "="*80)
        print("ANALYSE DU BIAIS ET DE LA VARIANCE")
        print("="*80)
        print(f"\nTest de {len(n_estimators_list) * len(max_depth_list)} configurations...\n")
        
        for n_est in n_estimators_list:
            for max_d in max_depth_list:
                model = RandomForestClassifier(
                    n_estimators=n_est, 
                    max_depth=max_d, 
                    random_state=42
                )
                
                model.fit(self.X_train, self.y_train)
                
                y_pred_train = model.predict(self.X_train)
                y_pred_test = model.predict(self.X_test)
                
                train_acc = accuracy_score(self.y_train, y_pred_train)
                test_acc = accuracy_score(self.y_test, y_pred_test)
                
                # Calculate bias and variance
                bias = 1 - test_acc  # Higher test error = higher bias
                variance = abs(train_acc - test_acc)  # Difference between train and test
                
                results.append({
                    'n_estimators': n_est,
                    'max_depth': max_d if max_d is not None else 'None',
                    'train_accuracy': train_acc,
                    'test_accuracy': test_acc,
                    'bias': bias,
                    'variance': variance
                })
                
                print(f"n_est={n_est:3d}, depth={str(max_d):5s} | Train: {train_acc:.4f}, Test: {test_acc:.4f} | "
                      f"Bias: {bias:.4f}, Var: {variance:.4f}")
        
        df_results = pd.DataFrame(results)
        
        # Create analysis table
        print("\n" + "="*80)
        print("TABLEAU D'ANALYSE")
        print("="*80)
        print("\n{:<15} {:<15} {:<18} {:<18} {:<12} {:<12}".format(
            "n_estimators", "max_depth", "Train Accuracy", "Test Accuracy", "Bias", "Variance"
        ))
        print("-"*100)
        
        for _, row in df_results.iterrows():
            print("{:<15} {:<15} {:<18.4f} {:<18.4f} {:<12.4f} {:<12.4f}".format(
                row['n_estimators'], 
                str(row['max_depth']), 
                row['train_accuracy'],
                row['test_accuracy'],
                row['bias'],
                row['variance']
            ))
        
        # Identify patterns
        print("\n" + "="*80)
        print("IDENTIFICATION DES PATTERNS")
        print("="*80)
        
        # Overfitting detection
        overfitting_threshold = 0.05
        overfitting_cases = df_results[df_results['variance'] > overfitting_threshold]
        
        if not overfitting_cases.empty:
            print("\n⚠ CONFIGURATIONS AVEC OVERFITTING (Variance > 0.05):")
            for _, row in overfitting_cases.iterrows():
                print(f"   - n_est={row['n_estimators']}, max_depth={row['max_depth']}")
        
        # Underfitting detection
        underfitting_threshold = 0.85
        underfitting_cases = df_results[df_results['test_accuracy'] < underfitting_threshold]
        
        if not underfitting_cases.empty:
            print("\n⚠ CONFIGURATIONS AVEC UNDERFITTING (Test Acc < 0.85):")
            for _, row in underfitting_cases.iterrows():
                print(f"   - n_est={row['n_estimators']}, max_depth={row['max_depth']} (Acc: {row['test_accuracy']:.4f})")
        
        # Balanced configuration
        balanced_cases = df_results[
            (df_results['test_accuracy'] > underfitting_threshold) &
            (df_results['variance'] < overfitting_threshold)
        ]
        
        if not balanced_cases.empty:
            print("\n✓ CONFIGURATIONS ÉQUILIBRÉES:")
            for _, row in balanced_cases.iterrows():
                print(f"   - n_est={row['n_estimators']}, max_depth={row['max_depth']}")
                print(f"     Accuracy: {row['test_accuracy']:.4f}, Variance: {row['variance']:.4f}")
        
        # Visualization
        self._visualize_bias_variance(df_results)
        
        return df_results
    
    def _visualize_bias_variance(self, df_results):
        """Visualize bias-variance analysis"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Get unique values for plotting
        n_est_unique = df_results['n_estimators'].unique()
        max_depth_unique = df_results['max_depth'].unique()
        
        # Plot 1: Test Accuracy vs n_estimators
        for depth in max_depth_unique:
            subset = df_results[df_results['max_depth'] == depth].sort_values('n_estimators')
            axes[0, 0].plot(subset['n_estimators'], subset['test_accuracy'], 
                           marker='o', label=f'max_depth={depth}', linewidth=2)
        
        axes[0, 0].set_xlabel('n_estimators', fontsize=11)
        axes[0, 0].set_ylabel('Test Accuracy', fontsize=11)
        axes[0, 0].set_title('Accuracy vs n_estimators', fontsize=12, fontweight='bold')
        axes[0, 0].legend(loc='best', fontsize=9)
        axes[0, 0].grid(True, alpha=0.3)
        
        # Plot 2: Bias vs Variance
        scatter = axes[0, 1].scatter(df_results['bias'], df_results['variance'], 
                                    s=200, c=df_results['test_accuracy'], 
                                    cmap='RdYlGn', alpha=0.7, edgecolors='black', linewidth=2)
        
        axes[0, 1].set_xlabel('Bias', fontsize=11)
        axes[0, 1].set_ylabel('Variance', fontsize=11)
        axes[0, 1].set_title('Bias-Variance Tradeoff', fontsize=12, fontweight='bold')
        axes[0, 1].grid(True, alpha=0.3)
        cbar = plt.colorbar(scatter, ax=axes[0, 1])
        cbar.set_label('Test Accuracy', fontsize=10)
        
        # Plot 3: Train vs Test Accuracy
        axes[1, 0].scatter(df_results['train_accuracy'], df_results['test_accuracy'],
                          s=150, alpha=0.6, c='#2E86AB', edgecolors='black', linewidth=2)
        
        # Add diagonal line
        min_acc = min(df_results['train_accuracy'].min(), df_results['test_accuracy'].min())
        max_acc = max(df_results['train_accuracy'].max(), df_results['test_accuracy'].max())
        axes[1, 0].plot([min_acc, max_acc], [min_acc, max_acc], 'r--', linewidth=2, label='Perfect Match')
        
        axes[1, 0].set_xlabel('Train Accuracy', fontsize=11)
        axes[1, 0].set_ylabel('Test Accuracy', fontsize=11)
        axes[1, 0].set_title('Train vs Test Accuracy', fontsize=12, fontweight='bold')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # Plot 4: Variance vs max_depth
        for n_est in n_est_unique[:3]:  # Plot only first 3 to avoid clutter
            subset = df_results[df_results['n_estimators'] == n_est].sort_values('max_depth')
            # Convert max_depth to numeric for plotting
            depths = [int(d) if d != 'None' else 30 for d in subset['max_depth']]
            axes[1, 1].plot(depths, subset['variance'], 
                           marker='o', label=f'n_est={n_est}', linewidth=2)
        
        axes[1, 1].set_xlabel('max_depth', fontsize=11)
        axes[1, 1].set_ylabel('Variance (|Train-Test|)', fontsize=11)
        axes[1, 1].set_title('Variance vs max_depth', fontsize=12, fontweight='bold')
        axes[1, 1].legend(loc='best', fontsize=9)
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('bias_variance_analysis.png', dpi=300, bbox_inches='tight')
        print(f"\n✓ Bias-Variance visualization saved: bias_variance_analysis.png")
        plt.close()


# ═══════════════════════════════════════════════════════════════════════════════
# 5. RANDOM FOREST vs DECISION TREE COMPARISON
# ═══════════════════════════════════════════════════════════════════════════════

class ModelComparison:
    """Compare Random Forest with Decision Tree"""
    
    def __init__(self, X_train, y_train, X_test, y_test, feature_names):
        self.X_train = X_train
        self.y_train = y_train
        self.X_test = X_test
        self.y_test = y_test
        self.feature_names = feature_names
        
    def compare_models(self, rf_params=None, dt_params=None):
        """Train and compare both models"""
        if rf_params is None:
            rf_params = {'n_estimators': 100, 'max_depth': 10, 'random_state': 42}
        if dt_params is None:
            dt_params = {'max_depth': 10, 'random_state': 42}
        
        print("\n" + "="*80)
        print("COMPARAISON: RANDOM FOREST vs DECISION TREE")
        print("="*80)
        
        # Train Random Forest
        print("\nEntraînement du Random Forest...")
        rf_model = RandomForestClassifier(**rf_params)
        rf_model.fit(self.X_train, self.y_train)
        
        # Train Decision Tree
        print("Entraînement du Decision Tree...")
        dt_model = DecisionTreeClassifier(**dt_params)
        dt_model.fit(self.X_train, self.y_train)
        
        # Evaluate both
        rf_metrics = self._evaluate_model(rf_model, 'Random Forest')
        dt_metrics = self._evaluate_model(dt_model, 'Decision Tree')
        
        # Compare
        print("\n" + "-"*80)
        print("COMPARAISON DES PERFORMANCES")
        print("-"*80)
        print(f"{'Métrique':<20} {'Random Forest':<20} {'Decision Tree':<20} {'Différence':<15}")
        print("-"*80)
        
        for metric in ['train_accuracy', 'test_accuracy', 'f1_score', 'precision', 'recall']:
            rf_val = rf_metrics[metric]
            dt_val = dt_metrics[metric]
            diff = rf_val - dt_val
            print(f"{metric:<20} {rf_val:<20.4f} {dt_val:<20.4f} {diff:+.4f}")
        
        # Visualization
        self._visualize_comparison(rf_metrics, dt_metrics)
        
        return {'random_forest': rf_metrics, 'decision_tree': dt_metrics}
    
    def _evaluate_model(self, model, name):
        """Evaluate a single model"""
        y_pred_train = model.predict(self.X_train)
        y_pred_test = model.predict(self.X_test)
        
        train_acc = accuracy_score(self.y_train, y_pred_train)
        test_acc = accuracy_score(self.y_test, y_pred_test)
        
        print(f"\n{name}:")
        print(f"  Train Accuracy: {train_acc:.4f}")
        print(f"  Test Accuracy:  {test_acc:.4f}")
        
        return {
            'train_accuracy': train_acc,
            'test_accuracy': test_acc,
            'precision': precision_score(self.y_test, y_pred_test, average='weighted', zero_division=0),
            'recall': recall_score(self.y_test, y_pred_test, average='weighted', zero_division=0),
            'f1_score': f1_score(self.y_test, y_pred_test, average='weighted', zero_division=0),
            'confusion_matrix': confusion_matrix(self.y_test, y_pred_test)
        }
    
    def _visualize_comparison(self, rf_metrics, dt_metrics):
        """Visualize model comparison"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        metrics = ['train_accuracy', 'test_accuracy', 'f1_score', 'precision', 'recall']
        rf_values = [rf_metrics[m] for m in metrics]
        dt_values = [dt_metrics[m] for m in metrics]
        
        x = np.arange(len(metrics))
        width = 0.35
        
        bars1 = axes[0, 0].bar(x - width/2, rf_values, width, label='Random Forest', color='#2E86AB', alpha=0.8, edgecolor='black')
        bars2 = axes[0, 0].bar(x + width/2, dt_values, width, label='Decision Tree', color='#A23B72', alpha=0.8, edgecolor='black')
        
        axes[0, 0].set_xlabel('Métriques', fontsize=12)
        axes[0, 0].set_ylabel('Score', fontsize=12)
        axes[0, 0].set_title('Comparaison des Performances', fontsize=13, fontweight='bold')
        axes[0, 0].set_xticks(x)
        axes[0, 0].set_xticklabels(metrics, rotation=45, ha='right')
        axes[0, 0].legend(fontsize=11)
        axes[0, 0].set_ylim([0, 1.1])
        axes[0, 0].grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                axes[0, 0].text(bar.get_x() + bar.get_width()/2., height,
                               f'{height:.3f}', ha='center', va='bottom', fontsize=8)
        
        # Confusion matrices
        cm_rf = rf_metrics['confusion_matrix']
        cm_dt = dt_metrics['confusion_matrix']
        
        sns.heatmap(cm_rf, annot=True, fmt='d', cmap='Blues', ax=axes[0, 1], cbar_kws={'label': 'Count'})
        axes[0, 1].set_title('Matrice de Confusion - Random Forest', fontsize=13, fontweight='bold')
        axes[0, 1].set_xlabel('Prédiction')
        axes[0, 1].set_ylabel('Réalité')
        
        sns.heatmap(cm_dt, annot=True, fmt='d', cmap='Purples', ax=axes[1, 0], cbar_kws={'label': 'Count'})
        axes[1, 0].set_title('Matrice de Confusion - Decision Tree', fontsize=13, fontweight='bold')
        axes[1, 0].set_xlabel('Prédiction')
        axes[1, 0].set_ylabel('Réalité')
        
        # Difference in accuracy
        metrics_diff = ['Train Accuracy', 'Test Accuracy', 'F1-Score']
        rf_diff = [rf_metrics['train_accuracy'] - dt_metrics['train_accuracy'],
                   rf_metrics['test_accuracy'] - dt_metrics['test_accuracy'],
                   rf_metrics['f1_score'] - dt_metrics['f1_score']]
        
        colors = ['green' if x > 0 else 'red' for x in rf_diff]
        axes[1, 1].bar(metrics_diff, rf_diff, color=colors, alpha=0.7, edgecolor='black')
        axes[1, 1].axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        axes[1, 1].set_ylabel('Différence (RF - DT)', fontsize=12)
        axes[1, 1].set_title('Avantage du Random Forest', fontsize=13, fontweight='bold')
        axes[1, 1].grid(True, alpha=0.3, axis='y')
        
        for i, v in enumerate(rf_diff):
            axes[1, 1].text(i, v, f'{v:+.4f}', ha='center', va='bottom' if v > 0 else 'top', fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('model_comparison.png', dpi=300, bbox_inches='tight')
        print(f"\n✓ Model comparison visualization saved: model_comparison.png")
        plt.close()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN ANALYSIS EXECUTION
# ═══════════════════════════════════════════════════════════════════════════════

def run_complete_analysis(data_path, target_column_strategy='binary_from_g3'):
    """Run complete analysis pipeline"""
    
    # Load and prepare data
    print("="*80)
    print("CHARGEMENT ET PRÉPARATION DES DONNÉES")
    print("="*80)
    
    df = pd.read_csv(data_path)
    print(f"\n✓ Données chargées: {df.shape[0]} lignes, {df.shape[1]} colonnes")
    print(f"Colonnes: {list(df.columns)}")
    
    # Create target variable (binary classification based on G3)
    if target_column_strategy == 'binary_from_g3':
        # Classify as pass (1) if G3 >= 12, fail (0) otherwise
        df['target'] = (df['G3'] >= 12).astype(int)
        target_col = 'target'
        print(f"\nVariable cible créée: 'target' (Pass/Fail based on G3 >= 12)")
    
    # Prepare features and target
    X = df.drop(['G3', target_col], axis=1, errors='ignore')
    if target_col not in df.columns:
        X = df.drop('G3', axis=1)
        y = None
    else:
        y = df[target_col]
    
    if y is None:
        print("⚠ Impossible de créer la variable cible")
        return
    
    print(f"Distribution de la cible: \n{y.value_counts()}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    X_train_scaled = pd.DataFrame(X_train_scaled, columns=X.columns, index=X_train.index)
    X_test_scaled = pd.DataFrame(X_test_scaled, columns=X.columns, index=X_test.index)
    
    print(f"\n✓ Données divisées: Train={X_train.shape[0]}, Test={X_test.shape[0]}")
    
    # ─────────────────────────────────────────────────────────────────────────────
    # 1. FEATURE IMPORTANCE
    # ─────────────────────────────────────────────────────────────────────────────
    print("\n\n" + "█"*80)
    print("█ ÉTAPE 1: ANALYSE DE L'IMPORTANCE DES FEATURES")
    print("█"*80)
    
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    rf_model.fit(X_train_scaled, y_train)
    
    importance_analyzer = FeatureImportanceAnalyzer(rf_model, list(X.columns), X_test_scaled, y_test)
    importance_results = importance_analyzer.visualize_importance()
    importance_analyzer.analyze_top_3(importance_results)
    
    # ─────────────────────────────────────────────────────────────────────────────
    # 2. PREDICTION STABILITY
    # ─────────────────────────────────────────────────────────────────────────────
    print("\n\n" + "█"*80)
    print("█ ÉTAPE 2: ANALYSE DE STABILITÉ DES PRÉDICTIONS")
    print("█"*80)
    
    stability_analyzer = PredictionStabilityAnalyzer(X_train_scaled, y_train, X_test_scaled, y_test)
    stability_results = stability_analyzer.test_stability()
    
    # ─────────────────────────────────────────────────────────────────────────────
    # 3. ERROR ANALYSIS
    # ─────────────────────────────────────────────────────────────────────────────
    print("\n\n" + "█"*80)
    print("█ ÉTAPE 3: ANALYSE DES ERREURS")
    print("█"*80)
    
    # Fix for error analysis
    errors = rf_model.predict(X_test_scaled) != y_test
    
    error_analyzer = ErrorAnalyzer(rf_model, X_test_scaled, y_test, list(X.columns), X_test)
    error_analyzer.analyze_top_errors(n_examples=3)
    
    # ─────────────────────────────────────────────────────────────────────────────
    # 4. BIAS AND VARIANCE
    # ─────────────────────────────────────────────────────────────────────────────
    print("\n\n" + "█"*80)
    print("█ ÉTAPE 4: ANALYSE DU BIAIS ET DE LA VARIANCE")
    print("█"*80)
    
    bv_analyzer = BiasVarianceAnalyzer(X_train_scaled, y_train, X_test_scaled, y_test)
    bv_results = bv_analyzer.test_hyperparameters(
        n_estimators_list=[10, 50, 100, 200, 300],
        max_depth_list=[3, 5, 10, 15, None]
    )
    
    # ─────────────────────────────────────────────────────────────────────────────
    # 5. MODEL COMPARISON
    # ─────────────────────────────────────────────────────────────────────────────
    print("\n\n" + "█"*80)
    print("█ ÉTAPE 5: COMPARAISON RANDOM FOREST vs DECISION TREE")
    print("█"*80)
    
    comparison = ModelComparison(X_train_scaled, y_train, X_test_scaled, y_test, list(X.columns))
    comparison_results = comparison.compare_models()
    
    # ─────────────────────────────────────────────────────────────────────────────
    # SUMMARY REPORT
    # ─────────────────────────────────────────────────────────────────────────────
    print("\n\n" + "█"*80)
    print("█ RÉSUMÉ DE L'ANALYSE COMPLÈTE")
    print("█"*80)
    
    print("\n✓ Analyses générées avec succès!")
    print("\nFichiers créés:")
    print("  1. feature_importance.png - Importance des features")
    print("  2. prediction_stability.png - Stabilité des prédictions")
    print("  3. error_analysis.png - Analyse des erreurs")
    print("  4. bias_variance_analysis.png - Analyse Biais-Variance")
    print("  5. model_comparison.png - Comparaison RF vs DT")
    
    print("\n" + "="*80)
    print("ANALYSE COMPLÈTE TERMINÉE!")
    print("="*80)


# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Chemin vers les données
    data_path = os.path.join(os.path.dirname(__file__), "data", "processed", "data.csv")
    
    # Exécuter l'analyse complète
    run_complete_analysis(data_path)

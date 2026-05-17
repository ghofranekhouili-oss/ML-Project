"""
Script pour générer tous les graphiques d'analyse ML
Execute ce script pour obtenir toutes les visualisations
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

def load_and_prepare_data():
    """Load and prepare the dataset"""
    data_path = os.path.join(os.path.dirname(__file__), "data", "processed", "data.csv")
    
    print("Loading data...")
    df = pd.read_csv(data_path)
    print(f"✓ Data loaded: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"Columns: {list(df.columns)}\n")
    
    # Create target variable
    df['target'] = (df['G3'] >= 12).astype(int)
    print(f"Target distribution:\n{df['target'].value_counts()}\n")
    
    # Prepare features and target
    X = df[['G1', 'G2', 'studytime', 'failures', 'absences']]
    y = df['target']
    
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
    
    print(f"Data split: Train={X_train.shape[0]}, Test={X_test.shape[0]}\n")
    
    return X_train_scaled, X_test_scaled, y_train, y_test, X, X_test


def generate_all_visualizations():
    """Generate all visualizations"""
    
    # Load data
    X_train, X_test, y_train, y_test, X, X_test_original = load_and_prepare_data()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 1. FEATURE IMPORTANCE
    # ═══════════════════════════════════════════════════════════════════════════
    print("="*80)
    print("1. GENERATING FEATURE IMPORTANCE VISUALIZATION")
    print("="*80)
    
    rf_model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    rf_model.fit(X_train, y_train)
    
    importances = rf_model.feature_importances_
    indices = np.argsort(importances)[::-1]
    feature_names = list(X_train.columns)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    
    # Bar plot
    n_features = len(feature_names)
    colors = plt.cm.viridis(np.linspace(0, 1, n_features))
    ax1.barh(range(n_features), importances[indices], color=colors)
    ax1.set_yticks(range(n_features))
    ax1.set_yticklabels([feature_names[i] for i in indices])
    ax1.set_xlabel('Importance Score', fontsize=12)
    ax1.set_title('Feature Importances (Random Forest)', fontsize=14, fontweight='bold')
    ax1.invert_yaxis()
    
    # Pie chart of top 3
    top_3_features = [feature_names[i] for i in indices[:3]]
    top_3_importances = importances[indices[:3]]
    other_importance = sum(importances[indices[3:]])
    
    pie_features = top_3_features + ['Others']
    pie_importances = list(top_3_importances) + [other_importance]
    colors_pie = plt.cm.Set3(np.linspace(0, 1, 4))
    
    wedges, texts, autotexts = ax2.pie(pie_importances, labels=pie_features, autopct='%1.1f%%',
                                         colors=colors_pie, startangle=90, textprops={'fontsize': 11})
    ax2.set_title('Top 3 Features Distribution', fontsize=14, fontweight='bold')
    
    for autotext in autotexts:
        autotext.set_color('black')
        autotext.set_fontweight('bold')
    
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: feature_importance.png\n")
    plt.close()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 2. PREDICTION STABILITY
    # ═══════════════════════════════════════════════════════════════════════════
    print("="*80)
    print("2. GENERATING PREDICTION STABILITY VISUALIZATION")
    print("="*80)
    
    random_states = [0, 42, 123, 456, 789]
    results = []
    
    for rs in random_states:
        model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=rs)
        model.fit(X_train, y_train)
        accuracy = accuracy_score(y_test, model.predict(X_test))
        f1 = f1_score(y_test, model.predict(X_test), average='weighted', zero_division=0)
        results.append({'random_state': rs, 'accuracy': accuracy, 'f1_score': f1})
    
    df_results = pd.DataFrame(results)
    accuracy_mean = df_results['accuracy'].mean()
    accuracy_std = df_results['accuracy'].std()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    ax1.plot(range(len(df_results)), df_results['accuracy'], marker='o', linewidth=2, markersize=8, color='#2E86AB')
    ax1.axhline(y=accuracy_mean, color='red', linestyle='--', label=f'Mean: {accuracy_mean:.4f}')
    ax1.fill_between(range(len(df_results)), accuracy_mean - accuracy_std, accuracy_mean + accuracy_std,
                     alpha=0.2, color='red', label='±1 Std')
    ax1.set_xlabel('Random State Index', fontsize=12)
    ax1.set_ylabel('Accuracy', fontsize=12)
    ax1.set_title('Prediction Stability Across Different Random States', fontsize=13, fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    ax1.set_xticks(range(len(df_results)))
    ax1.set_xticklabels([str(rs) for rs in df_results['random_state']])
    
    ax2.hist(df_results['accuracy'], bins=5, color='#A23B72', alpha=0.7, edgecolor='black')
    ax2.axvline(x=accuracy_mean, color='red', linestyle='--', linewidth=2, label='Mean')
    ax2.set_xlabel('Accuracy', fontsize=12)
    ax2.set_ylabel('Frequency', fontsize=12)
    ax2.set_title('Distribution of Accuracy', fontsize=13, fontweight='bold')
    ax2.legend()
    
    plt.tight_layout()
    plt.savefig('prediction_stability.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: prediction_stability.png\n")
    plt.close()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 3. ERROR ANALYSIS
    # ═══════════════════════════════════════════════════════════════════════════
    print("="*80)
    print("3. GENERATING ERROR ANALYSIS VISUALIZATION")
    print("="*80)
    
    y_pred = rf_model.predict(X_test)
    y_pred_proba = rf_model.predict_proba(X_test)
    errors = y_pred != y_test
    error_indices = np.where(errors)[0]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    if len(error_indices) > 0:
        error_pred_classes = y_pred[error_indices]
        error_counts = pd.Series(error_pred_classes).value_counts().sort_index()
        ax1.bar(error_counts.index, error_counts.values, color='#E63946', alpha=0.7, edgecolor='black')
    
    ax1.set_xlabel('Predicted Class (Incorrect)', fontsize=12)
    ax1.set_ylabel('Number of Errors', fontsize=12)
    ax1.set_title('Error Distribution by Predicted Class', fontsize=13, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='y')
    
    if len(error_indices) > 0:
        error_confidences = [y_pred_proba[idx][y_pred[idx]] for idx in error_indices]
        ax2.hist(error_confidences, bins=15, color='#F77F00', alpha=0.7, edgecolor='black')
        ax2.axvline(x=np.mean(error_confidences), color='red', linestyle='--', linewidth=2,
                   label=f'Mean: {np.mean(error_confidences):.3f}')
        ax2.legend()
    
    ax2.set_xlabel('Prediction Confidence', fontsize=12)
    ax2.set_ylabel('Number of Errors', fontsize=12)
    ax2.set_title('Confidence of Incorrect Predictions', fontsize=13, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('error_analysis.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: error_analysis.png\n")
    plt.close()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 4. BIAS AND VARIANCE
    # ═══════════════════════════════════════════════════════════════════════════
    print("="*80)
    print("4. GENERATING BIAS-VARIANCE ANALYSIS VISUALIZATION")
    print("="*80)
    
    n_estimators_list = [10, 50, 100, 200, 300]
    max_depth_list = [3, 5, 10, 15, None]
    
    bv_results = []
    for n_est in n_estimators_list:
        for max_d in max_depth_list:
            model = RandomForestClassifier(n_estimators=n_est, max_depth=max_d, random_state=42)
            model.fit(X_train, y_train)
            
            train_acc = accuracy_score(y_train, model.predict(X_train))
            test_acc = accuracy_score(y_test, model.predict(X_test))
            
            bv_results.append({
                'n_estimators': n_est,
                'max_depth': max_d if max_d is not None else 'None',
                'train_accuracy': train_acc,
                'test_accuracy': test_acc,
                'variance': abs(train_acc - test_acc)
            })
    
    df_bv = pd.DataFrame(bv_results)
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Plot 1: Test Accuracy vs n_estimators
    for depth in [3, 5, 10, 15, 'None']:
        subset = df_bv[df_bv['max_depth'] == depth].copy()
        subset = subset.sort_values('n_estimators')
        axes[0, 0].plot(subset['n_estimators'], subset['test_accuracy'], marker='o', label=f'max_depth={depth}', linewidth=2)
    
    axes[0, 0].set_xlabel('n_estimators', fontsize=11)
    axes[0, 0].set_ylabel('Test Accuracy', fontsize=11)
    axes[0, 0].set_title('Accuracy vs n_estimators', fontsize=12, fontweight='bold')
    axes[0, 0].legend(loc='best', fontsize=9)
    axes[0, 0].grid(True, alpha=0.3)
    
    # Plot 2: Bias-Variance Tradeoff
    scatter = axes[0, 1].scatter(1 - df_bv['test_accuracy'], df_bv['variance'], s=200, c=df_bv['test_accuracy'],
                                cmap='RdYlGn', alpha=0.7, edgecolors='black', linewidth=2)
    axes[0, 1].set_xlabel('Bias (1 - Test Accuracy)', fontsize=11)
    axes[0, 1].set_ylabel('Variance (|Train - Test|)', fontsize=11)
    axes[0, 1].set_title('Bias-Variance Tradeoff', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3)
    cbar = plt.colorbar(scatter, ax=axes[0, 1])
    cbar.set_label('Test Accuracy', fontsize=10)
    
    # Plot 3: Train vs Test Accuracy
    axes[1, 0].scatter(df_bv['train_accuracy'], df_bv['test_accuracy'], s=150, alpha=0.6, c='#2E86AB', edgecolors='black', linewidth=2)
    min_acc = min(df_bv['train_accuracy'].min(), df_bv['test_accuracy'].min())
    max_acc = max(df_bv['train_accuracy'].max(), df_bv['test_accuracy'].max())
    axes[1, 0].plot([min_acc, max_acc], [min_acc, max_acc], 'r--', linewidth=2, label='Perfect Match')
    axes[1, 0].set_xlabel('Train Accuracy', fontsize=11)
    axes[1, 0].set_ylabel('Test Accuracy', fontsize=11)
    axes[1, 0].set_title('Train vs Test Accuracy', fontsize=12, fontweight='bold')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    # Plot 4: Variance vs max_depth
    for n_est in [10, 100, 300]:
        subset = df_bv[df_bv['n_estimators'] == n_est].copy()
        depths = []
        variances = []
        
        # Sort by converting max_depth to numeric
        temp_list = []
        for _, row in subset.iterrows():
            d = int(row['max_depth']) if row['max_depth'] != 'None' else 30
            temp_list.append((d, row['variance']))
        
        temp_list.sort(key=lambda x: x[0])
        for d, v in temp_list:
            depths.append(d)
            variances.append(v)
        
        axes[1, 1].plot(depths, variances, marker='o', label=f'n_est={n_est}', linewidth=2)
    
    axes[1, 1].set_xlabel('max_depth', fontsize=11)
    axes[1, 1].set_ylabel('Variance (|Train-Test|)', fontsize=11)
    axes[1, 1].set_title('Variance vs max_depth', fontsize=12, fontweight='bold')
    axes[1, 1].legend(loc='best', fontsize=9)
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('bias_variance_analysis.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: bias_variance_analysis.png\n")
    plt.close()
    
    # ═══════════════════════════════════════════════════════════════════════════
    # 5. MODEL COMPARISON
    # ═══════════════════════════════════════════════════════════════════════════
    print("="*80)
    print("5. GENERATING MODEL COMPARISON VISUALIZATION")
    print("="*80)
    
    # Train Decision Tree
    dt_model = DecisionTreeClassifier(max_depth=10, random_state=42)
    dt_model.fit(X_train, y_train)
    
    # Evaluate both models
    rf_y_pred = rf_model.predict(X_test)
    dt_y_pred = dt_model.predict(X_test)
    
    rf_metrics = {
        'train_accuracy': accuracy_score(y_train, rf_model.predict(X_train)),
        'test_accuracy': accuracy_score(y_test, rf_y_pred),
        'precision': precision_score(y_test, rf_y_pred, average='weighted', zero_division=0),
        'recall': recall_score(y_test, rf_y_pred, average='weighted', zero_division=0),
        'f1_score': f1_score(y_test, rf_y_pred, average='weighted', zero_division=0),
        'confusion_matrix': confusion_matrix(y_test, rf_y_pred)
    }
    
    dt_metrics = {
        'train_accuracy': accuracy_score(y_train, dt_model.predict(X_train)),
        'test_accuracy': accuracy_score(y_test, dt_y_pred),
        'precision': precision_score(y_test, dt_y_pred, average='weighted', zero_division=0),
        'recall': recall_score(y_test, dt_y_pred, average='weighted', zero_division=0),
        'f1_score': f1_score(y_test, dt_y_pred, average='weighted', zero_division=0),
        'confusion_matrix': confusion_matrix(y_test, dt_y_pred)
    }
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Performance comparison
    metrics = ['train_accuracy', 'test_accuracy', 'f1_score', 'precision', 'recall']
    rf_values = [rf_metrics[m] for m in metrics]
    dt_values = [dt_metrics[m] for m in metrics]
    
    x = np.arange(len(metrics))
    width = 0.35
    
    bars1 = axes[0, 0].bar(x - width/2, rf_values, width, label='Random Forest', color='#2E86AB', alpha=0.8, edgecolor='black')
    bars2 = axes[0, 0].bar(x + width/2, dt_values, width, label='Decision Tree', color='#A23B72', alpha=0.8, edgecolor='black')
    
    axes[0, 0].set_xlabel('Metrics', fontsize=12)
    axes[0, 0].set_ylabel('Score', fontsize=12)
    axes[0, 0].set_title('Performance Comparison', fontsize=13, fontweight='bold')
    axes[0, 0].set_xticks(x)
    axes[0, 0].set_xticklabels(metrics, rotation=45, ha='right')
    axes[0, 0].legend(fontsize=11)
    axes[0, 0].set_ylim([0, 1.1])
    axes[0, 0].grid(True, alpha=0.3, axis='y')
    
    # Confusion matrices
    sns.heatmap(rf_metrics['confusion_matrix'], annot=True, fmt='d', cmap='Blues', ax=axes[0, 1], cbar_kws={'label': 'Count'})
    axes[0, 1].set_title('Confusion Matrix - Random Forest', fontsize=13, fontweight='bold')
    axes[0, 1].set_xlabel('Prediction')
    axes[0, 1].set_ylabel('Reality')
    
    sns.heatmap(dt_metrics['confusion_matrix'], annot=True, fmt='d', cmap='Purples', ax=axes[1, 0], cbar_kws={'label': 'Count'})
    axes[1, 0].set_title('Confusion Matrix - Decision Tree', fontsize=13, fontweight='bold')
    axes[1, 0].set_xlabel('Prediction')
    axes[1, 0].set_ylabel('Reality')
    
    # Difference
    metrics_diff = ['Train Acc', 'Test Acc', 'F1-Score']
    rf_diff = [rf_metrics['train_accuracy'] - dt_metrics['train_accuracy'],
               rf_metrics['test_accuracy'] - dt_metrics['test_accuracy'],
               rf_metrics['f1_score'] - dt_metrics['f1_score']]
    
    colors = ['green' if x > 0 else 'red' for x in rf_diff]
    axes[1, 1].bar(metrics_diff, rf_diff, color=colors, alpha=0.7, edgecolor='black')
    axes[1, 1].axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    axes[1, 1].set_ylabel('Difference (RF - DT)', fontsize=12)
    axes[1, 1].set_title('Random Forest Advantage', fontsize=13, fontweight='bold')
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('model_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: model_comparison.png\n")
    plt.close()
    
    print("="*80)
    print("✓ ALL VISUALIZATIONS GENERATED SUCCESSFULLY!")
    print("="*80)
    print("\nGenerated files:")
    print("  1. feature_importance.png - Feature importance analysis")
    print("  2. prediction_stability.png - Prediction stability across random states")
    print("  3. error_analysis.png - Error analysis and patterns")
    print("  4. bias_variance_analysis.png - Bias-Variance tradeoff")
    print("  5. model_comparison.png - Random Forest vs Decision Tree")


if __name__ == "__main__":
    generate_all_visualizations()

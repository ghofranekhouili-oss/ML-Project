"""
ANALYSE APPROFONDIE DE LA STABILITÉ DES PRÉDICTIONS
====================================================

Teste:
1. Variabilité avec différents random_state (30+ seeds)
2. Stabilité des prédictions individuelles
3. Cross-validation stratifiée
4. Sensibilité aux hyperparamètres
5. Bootstrap resampling
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score
)
import warnings
warnings.filterwarnings('ignore')

# ════════════════════════════════════════════════════════════════════════════
# CHARGEMENT DES DONNÉES
# ════════════════════════════════════════════════════════════════════════════

BASE_DIR = '/'.join(__file__.split('/')[:-1])
DATA_PATH = f"{BASE_DIR}/data/processed/data.csv"

# Charger les données
df = pd.read_csv(DATA_PATH)
print(f"Dataset shape: {df.shape}")

# Features et target
X = df[['G1', 'G2', 'studytime', 'failures', 'absences']].values
y = (df['G3'] >= 12).astype(int).values

print(f"\nDistribution des classes:")
print(f"  Pass (1): {sum(y)} ({sum(y)/len(y)*100:.1f}%)")
print(f"  Fail (0): {len(y)-sum(y)} ({(len(y)-sum(y))/len(y)*100:.1f}%)")

# Split 80-20
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\nTrain set: {X_train.shape[0]}, Test set: {X_test.shape[0]}")


# ════════════════════════════════════════════════════════════════════════════
# 1. ANALYSE AVEC 30+ RANDOM STATES
# ════════════════════════════════════════════════════════════════════════════

print("\n" + "="*80)
print("ANALYSE 1: VARIABILITÉ AVEC 30+ RANDOM STATES")
print("="*80)

random_states = list(range(0, 100, 3))  # 0, 3, 6, 9, ..., 99
results_stability = []

print(f"\nTest avec {len(random_states)} différents random_state...")

for rs in random_states:
    model = RandomForestClassifier(
        n_estimators=100, 
        max_depth=10, 
        random_state=rs
    )
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    results_stability.append({
        'random_state': rs,
        'accuracy': accuracy_score(y_test, y_pred),
        'precision': precision_score(y_test, y_pred, zero_division=0),
        'recall': recall_score(y_test, y_pred, zero_division=0),
        'f1_score': f1_score(y_test, y_pred, zero_division=0),
        'roc_auc': roc_auc_score(y_test, y_pred_proba) if len(np.unique(y_test)) > 1 else 0
    })

df_stability = pd.DataFrame(results_stability)

# Statistiques
print("\n" + "-"*80)
print("STATISTIQUES DE STABILITÉ:")
print("-"*80)

for metric in ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']:
    mean = df_stability[metric].mean()
    std = df_stability[metric].std()
    cv = (std / mean * 100) if mean > 0 else 0
    min_val = df_stability[metric].min()
    max_val = df_stability[metric].max()
    range_val = max_val - min_val
    
    print(f"\n{metric.upper()}:")
    print(f"  Mean:     {mean:.4f}")
    print(f"  Std Dev:  {std:.4f}")
    print(f"  CV:       {cv:.2f}%")
    print(f"  Min:      {min_val:.4f}")
    print(f"  Max:      {max_val:.4f}")
    print(f"  Range:    {range_val:.4f}")
    
    # Interprétation
    if std < 0.01:
        print(f"  ✓ TRÈS STABLE (Variabilité < 1%)")
    elif std < 0.03:
        print(f"  ✓ STABLE (Variabilité < 3%)")
    elif std < 0.05:
        print(f"  ⚠ MODÉRÉMENT STABLE (Variabilité < 5%)")
    else:
        print(f"  ⚠ INSTABLE (Variabilité > 5%)")


# ════════════════════════════════════════════════════════════════════════════
# 2. ANALYSE DE LA STABILITÉ DES PRÉDICTIONS INDIVIDUELLES
# ════════════════════════════════════════════════════════════════════════════

print("\n" + "="*80)
print("ANALYSE 2: STABILITÉ DES PRÉDICTIONS INDIVIDUELLES")
print("="*80)

print(f"\nVérification: Est-ce que chaque exemple est classé de la même manière?")

predictions_by_sample = {i: [] for i in range(len(X_test))}
probabilities_by_sample = {i: [] for i in range(len(X_test))}

for rs in random_states:
    model = RandomForestClassifier(
        n_estimators=100, 
        max_depth=10, 
        random_state=rs
    )
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]
    
    for i in range(len(X_test)):
        predictions_by_sample[i].append(y_pred[i])
        probabilities_by_sample[i].append(y_proba[i])

# Analyze consistency of predictions for each sample
consistency_data = []
for sample_idx in range(len(X_test)):
    preds = np.array(predictions_by_sample[sample_idx])
    probas = np.array(probabilities_by_sample[sample_idx])
    
    consistency = (preds == preds[0]).sum() / len(preds) * 100
    proba_std = probas.std()
    proba_mean = probas.mean()
    
    consistency_data.append({
        'sample_idx': sample_idx,
        'true_label': y_test[sample_idx],
        'consistency_percent': consistency,
        'proba_mean': proba_mean,
        'proba_std': proba_std,
        'prediction_variance': np.var(preds)
    })

df_consistency = pd.DataFrame(consistency_data)

print("\nConsistance des prédictions par exemple de test:")
print("-"*80)
for _, row in df_consistency.iterrows():
    label = "Pass" if row['true_label'] == 1 else "Fail"
    print(f"\nSample {row['sample_idx']} (True: {label}):")
    print(f"  Prédictions identiques: {row['consistency_percent']:.1f}%")
    print(f"  Prob moyenne:          {row['proba_mean']:.4f}")
    print(f"  Std des probabilités:  {row['proba_std']:.4f}")
    
    if row['consistency_percent'] == 100:
        print(f"  ✓ TOTALEMENT STABLE")
    elif row['consistency_percent'] >= 90:
        print(f"  ✓ TRÈS STABLE")
    elif row['consistency_percent'] >= 70:
        print(f"  ⚠ MODÉRÉMENT STABLE")
    else:
        print(f"  ⚠ INSTABLE")

overall_consistency = df_consistency['consistency_percent'].mean()
print(f"\n{'='*80}")
print(f"Consistance GLOBALE: {overall_consistency:.2f}%")
print(f"{'='*80}")


# ════════════════════════════════════════════════════════════════════════════
# 3. CROSS-VALIDATION STRATIFIÉE
# ════════════════════════════════════════════════════════════════════════════

print("\n" + "="*80)
print("ANALYSE 3: CROSS-VALIDATION STRATIFIÉE (5-Fold)")
print("="*80)

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

cv_results = []
fold = 1

for train_idx, val_idx in skf.split(X, y):
    X_fold_train, X_fold_val = X[train_idx], X[val_idx]
    y_fold_train, y_fold_val = y[train_idx], y[val_idx]
    
    model = RandomForestClassifier(
        n_estimators=100, 
        max_depth=10, 
        random_state=42
    )
    model.fit(X_fold_train, y_fold_train)
    
    y_pred = model.predict(X_fold_val)
    
    cv_results.append({
        'fold': fold,
        'accuracy': accuracy_score(y_fold_val, y_pred),
        'precision': precision_score(y_fold_val, y_pred, zero_division=0),
        'recall': recall_score(y_fold_val, y_pred, zero_division=0),
        'f1_score': f1_score(y_fold_val, y_pred, zero_division=0)
    })
    
    print(f"\nFold {fold}:")
    print(f"  Accuracy:  {cv_results[-1]['accuracy']:.4f}")
    print(f"  Precision: {cv_results[-1]['precision']:.4f}")
    print(f"  Recall:    {cv_results[-1]['recall']:.4f}")
    print(f"  F1-Score:  {cv_results[-1]['f1_score']:.4f}")
    
    fold += 1

df_cv = pd.DataFrame(cv_results)

print("\n" + "-"*80)
print("STATISTIQUES CROSS-VALIDATION:")
print("-"*80)

for metric in ['accuracy', 'precision', 'recall', 'f1_score']:
    mean = df_cv[metric].mean()
    std = df_cv[metric].std()
    print(f"{metric.upper():12} - Mean: {mean:.4f}, Std: {std:.4f}")


# ════════════════════════════════════════════════════════════════════════════
# 4. SENSIBILITÉ AUX HYPERPARAMÈTRES
# ════════════════════════════════════════════════════════════════════════════

print("\n" + "="*80)
print("ANALYSE 4: SENSIBILITÉ AUX HYPERPARAMÈTRES")
print("="*80)

# Tester différentes combinaisons d'hyperparamètres
hyperparams_tests = [
    {'n_estimators': 10, 'max_depth': 3},
    {'n_estimators': 50, 'max_depth': 5},
    {'n_estimators': 100, 'max_depth': 10},
    {'n_estimators': 200, 'max_depth': 15},
    {'n_estimators': 100, 'max_depth': None},  # No limit
]

hyperparam_results = []

print("\nTest de stabilité pour différentes configurations:")
for params in hyperparams_tests:
    accuracies = []
    
    for rs in range(0, 50, 5):  # 10 different random states
        model = RandomForestClassifier(random_state=rs, **params)
        model.fit(X_train, y_train)
        acc = accuracy_score(y_test, model.predict(X_test))
        accuracies.append(acc)
    
    mean_acc = np.mean(accuracies)
    std_acc = np.std(accuracies)
    
    hyperparam_results.append({
        'config': f"n_est={params['n_estimators']}, depth={params['max_depth']}",
        'mean_accuracy': mean_acc,
        'std_accuracy': std_acc,
        'cv_percent': std_acc / mean_acc * 100 if mean_acc > 0 else 0
    })
    
    print(f"\n{params}:")
    print(f"  Mean Accuracy: {mean_acc:.4f}")
    print(f"  Std:           {std_acc:.4f}")
    print(f"  CV:            {std_acc / mean_acc * 100 if mean_acc > 0 else 0:.2f}%")

df_hyperparam = pd.DataFrame(hyperparam_results)


# ════════════════════════════════════════════════════════════════════════════
# 5. VISUALISATIONS
# ════════════════════════════════════════════════════════════════════════════

print("\n" + "="*80)
print("GÉNÉRATION DES VISUALISATIONS")
print("="*80)

fig = plt.figure(figsize=(16, 12))

# Plot 1: Accuracy across random states
ax1 = plt.subplot(2, 3, 1)
ax1.scatter(df_stability['random_state'], df_stability['accuracy'], 
            alpha=0.6, s=50, color='#2E86AB')
ax1.axhline(y=df_stability['accuracy'].mean(), color='red', 
            linestyle='--', linewidth=2, label='Mean')
ax1.fill_between(range(len(df_stability)), 
                 df_stability['accuracy'].mean() - df_stability['accuracy'].std(),
                 df_stability['accuracy'].mean() + df_stability['accuracy'].std(),
                 alpha=0.2, color='red')
ax1.set_xlabel('Random State')
ax1.set_ylabel('Accuracy')
ax1.set_title('1. Accuracy vs Random State')
ax1.legend()
ax1.grid(True, alpha=0.3)

# Plot 2: Distribution of metrics
ax2 = plt.subplot(2, 3, 2)
metrics = ['accuracy', 'precision', 'recall', 'f1_score']
means = [df_stability[m].mean() for m in metrics]
stds = [df_stability[m].std() for m in metrics]
ax2.bar(metrics, means, yerr=stds, capsize=5, color=['#2E86AB', '#A23B72', '#F18F01', '#C73E1D'])
ax2.set_ylabel('Score')
ax2.set_title('2. Mean Metrics avec Std Dev')
ax2.set_ylim([0, 1])
for i, (mean, std) in enumerate(zip(means, stds)):
    ax2.text(i, mean + std + 0.02, f'{mean:.3f}', ha='center', fontsize=9)

# Plot 3: Consistency by sample
ax3 = plt.subplot(2, 3, 3)
colors = ['green' if x == 100 else 'orange' if x >= 90 else 'red' for x in df_consistency['consistency_percent']]
ax3.bar(df_consistency['sample_idx'], df_consistency['consistency_percent'], color=colors)
ax3.axhline(y=90, color='orange', linestyle='--', linewidth=1, alpha=0.5, label='90% threshold')
ax3.axhline(y=100, color='green', linestyle='--', linewidth=1, alpha=0.5, label='100% threshold')
ax3.set_xlabel('Sample Index')
ax3.set_ylabel('Consistency (%)')
ax3.set_title('3. Consistency des Prédictions par Sample')
ax3.set_ylim([0, 105])
ax3.legend()
ax3.grid(True, alpha=0.3, axis='y')

# Plot 4: Probability std for each sample
ax4 = plt.subplot(2, 3, 4)
ax4.scatter(df_consistency['sample_idx'], df_consistency['proba_std'], 
            s=100, alpha=0.6, c=df_consistency['proba_mean'], cmap='RdYlGn')
ax4.set_xlabel('Sample Index')
ax4.set_ylabel('Std of Predicted Probabilities')
ax4.set_title('4. Variabilité des Probabilités')
cbar = plt.colorbar(ax4.collections[0], ax=ax4)
cbar.set_label('Mean Probability')
ax4.grid(True, alpha=0.3)

# Plot 5: Cross-validation results
ax5 = plt.subplot(2, 3, 5)
folds = df_cv['fold'].values
ax5.plot(folds, df_cv['accuracy'], marker='o', label='Accuracy', linewidth=2)
ax5.plot(folds, df_cv['f1_score'], marker='s', label='F1-Score', linewidth=2)
ax5.axhline(y=df_cv['accuracy'].mean(), color='blue', linestyle='--', alpha=0.5)
ax5.axhline(y=df_cv['f1_score'].mean(), color='orange', linestyle='--', alpha=0.5)
ax5.set_xlabel('Fold')
ax5.set_ylabel('Score')
ax5.set_title('5. Cross-Validation Scores')
ax5.legend()
ax5.grid(True, alpha=0.3)
ax5.set_ylim([0, 1])

# Plot 6: Hyperparameter sensitivity
ax6 = plt.subplot(2, 3, 6)
x_pos = range(len(df_hyperparam))
ax6.bar(x_pos, df_hyperparam['mean_accuracy'], 
        yerr=df_hyperparam['std_accuracy'], capsize=5, color='#2E86AB')
ax6.set_xticks(x_pos)
ax6.set_xticklabels([f"Config {i+1}" for i in x_pos], rotation=45)
ax6.set_ylabel('Accuracy')
ax6.set_title('6. Sensibilité aux Hyperparamètres')
ax6.set_ylim([0, 1])
ax6.grid(True, alpha=0.3, axis='y')

plt.tight_layout()
plt.savefig(f'{BASE_DIR}/stability_analysis_detailed.png', dpi=300, bbox_inches='tight')
print(f"✓ Visualization saved: stability_analysis_detailed.png")
plt.close()


# ════════════════════════════════════════════════════════════════════════════
# 6. RAPPORT FINAL
# ════════════════════════════════════════════════════════════════════════════

print("\n" + "="*80)
print("RAPPORT FINAL: ÉVALUATION DE LA ROBUSTESSE")
print("="*80)

print("\n🔍 RÉSUMÉ DES ANALYSES:")

print("\n1. VARIABILITÉ AVEC DIFFÉRENTS RANDOM STATES:")
acc_std = df_stability['accuracy'].std()
acc_cv = (df_stability['accuracy'].std() / df_stability['accuracy'].mean() * 100)
print(f"   - Accuracy Std Dev: {acc_std:.4f}")
print(f"   - Coefficient de Variation: {acc_cv:.2f}%")
if acc_std < 0.01:
    print("   - Conclusion: ✓ TRÈS STABLE (variabilité < 1%)")
elif acc_std < 0.03:
    print("   - Conclusion: ✓ STABLE (variabilité < 3%)")
else:
    print("   - Conclusion: ⚠ INSTABLE (variabilité > 3%)")

print("\n2. STABILITÉ DES PRÉDICTIONS INDIVIDUELLES:")
avg_consistency = df_consistency['consistency_percent'].mean()
stable_samples = (df_consistency['consistency_percent'] == 100).sum()
print(f"   - Consistance moyenne: {avg_consistency:.2f}%")
print(f"   - Samples totalement stables: {stable_samples}/{len(df_consistency)}")
if avg_consistency >= 95:
    print("   - Conclusion: ✓ TRÈS STABLE")
elif avg_consistency >= 80:
    print("   - Conclusion: ✓ STABLE")
else:
    print("   - Conclusion: ⚠ MODÉRÉMENT STABLE")

print("\n3. PERFORMANCE EN CROSS-VALIDATION:")
cv_std = df_cv['accuracy'].std()
print(f"   - Accuracy Std Dev: {cv_std:.4f}")
if cv_std < 0.05:
    print("   - Conclusion: ✓ BONNE GÉNÉRALISATION")
else:
    print("   - Conclusion: ⚠ VARIABILITÉ EN GÉNÉRALISATION")

print("\n4. SENSIBILITÉ AUX HYPERPARAMÈTRES:")
max_hp_std = df_hyperparam['std_accuracy'].max()
min_hp_std = df_hyperparam['std_accuracy'].min()
print(f"   - Range Std Dev: {min_hp_std:.4f} à {max_hp_std:.4f}")
if max_hp_std < 0.05:
    print("   - Conclusion: ✓ MODÉRÉMENT ROBUSTE")
else:
    print("   - Conclusion: ⚠ SENSIBLE AUX HYPERPARAMÈTRES")

print("\n" + "="*80)
print("ÉVALUATION GLOBALE DE LA ROBUSTESSE")
print("="*80)

robustness_score = 0

# Scoring
if acc_std < 0.01: robustness_score += 3
elif acc_std < 0.03: robustness_score += 2
else: robustness_score += 1

if avg_consistency >= 95: robustness_score += 3
elif avg_consistency >= 80: robustness_score += 2
else: robustness_score += 1

if cv_std < 0.05: robustness_score += 3
else: robustness_score += 1

if max_hp_std < 0.05: robustness_score += 2
else: robustness_score += 1

total_score = robustness_score / 10 * 100

print(f"\nScore de Robustesse: {total_score:.1f}/100")

if total_score >= 80:
    print("✓✓ MODÈLE TRÈS ROBUSTE - Fiable pour déploiement")
elif total_score >= 60:
    print("✓ MODÈLE ROBUSTE - Acceptable avec monitoring")
elif total_score >= 40:
    print("⚠ MODÈLE MODÉRÉMENT ROBUSTE - Nécessite amélioration")
else:
    print("⚠⚠ MODÈLE PEU ROBUSTE - À améliorer avant déploiement")

print("\n" + "="*80)

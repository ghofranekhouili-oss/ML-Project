import os
import sys
import matplotlib
matplotlib.use('Agg')

# Change to the backend directory to match expected paths
os.chdir('backend')
sys.path.insert(0, os.getcwd())

# Import analysis module
import analysis

# Patch the visualize_importance method to handle small feature sets
original_visualize = analysis.FeatureImportanceAnalyzer.visualize_importance

def patched_visualize(self, top_n=10, output_path='feature_importance.png'):
    results, indices = self.get_importance()
    
    if results is None:
        print("Model does not support feature importance extraction")
        return None
    
    # Use minimum of top_n and actual number of features
    top_n = min(top_n, len(results['features']))
    
    # Call original with patched top_n
    import matplotlib.pyplot as plt
    import numpy as np
    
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
    ax1.grid(axis='x', alpha=0.3)
    
    # Line plot
    ax2.plot(range(len(results['importances'])), results['importances'], 'bo-', linewidth=2, markersize=8)
    ax2.set_xlabel('Feature Rank', fontsize=12)
    ax2.set_ylabel('Importance Score', fontsize=12)
    ax2.set_title('Feature Importance Distribution', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"✓ Feature importance plot saved: {output_path}")
    plt.close()
    
    return results

analysis.FeatureImportanceAnalyzer.visualize_importance = patched_visualize

# Import and run the analysis
from analysis import run_complete_analysis

# Use the data path from the backend directory
data_path = os.path.join("data", "processed", "data.csv")
run_complete_analysis(data_path)

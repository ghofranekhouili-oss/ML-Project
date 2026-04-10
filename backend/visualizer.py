import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import seaborn as sns
import numpy as np
import io
import base64
from sklearn.metrics import confusion_matrix, roc_curve, auc

class Visualizer:
    """Generate visualizations for ML models"""
    
    def __init__(self):
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (10, 6)
    
    def confusion_matrix_plot(self, y_true, y_pred, title="Confusion Matrix"):
        """Generate confusion matrix heatmap"""
        fig, ax = plt.subplots(figsize=(8, 6))
        
        cm = confusion_matrix(y_true, y_pred)
        sns.heatmap(
            cm, annot=True, fmt='d', cmap='Blues', ax=ax,
            cbar_kws={'label': 'Count'}, square=True
        )
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_ylabel('Actual', fontsize=12)
        ax.set_xlabel('Predicted', fontsize=12)
        
        plt.tight_layout()
        return fig
    
    def metrics_comparison_plot(self, metrics, model_name="Model"):
        """Generate metrics bar chart"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        metric_names = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
        metric_values = [
            metrics.get('accuracy', 0),
            metrics.get('precision', 0),
            metrics.get('recall', 0),
            metrics.get('f1_score', 0)
        ]
        
        colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444']
        bars = ax.bar(metric_names, metric_values, color=colors, alpha=0.8)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}', ha='center', va='bottom', fontsize=10)
        
        ax.set_ylim(0, 1.1)
        ax.set_title(f'Model Performance - {model_name}', fontsize=14, fontweight='bold')
        ax.set_ylabel('Score', fontsize=12)
        
        plt.tight_layout()
        return fig
    
    def model_comparison_plot(self, comparison_data, metric='accuracy'):
        """Generate multi-model comparison chart"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        models = list(comparison_data.keys())
        values = [comparison_data[model].get(metric, 0) for model in models]
        
        colors = plt.cm.viridis(np.linspace(0, 1, len(models)))
        bars = ax.bar(models, values, color=colors, alpha=0.8)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.3f}', ha='center', va='bottom', fontsize=10)
        
        ax.set_title(f'Model Comparison - {metric.capitalize()}', fontsize=14, fontweight='bold')
        ax.set_ylabel(metric.capitalize(), fontsize=12)
        ax.set_ylim(0, max(values) * 1.15)
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        return fig
    
    def roc_curve_plot(self, y_true, y_proba, model_name="Model"):
        """Generate ROC curve"""
        fig, ax = plt.subplots(figsize=(8, 6))
        
        try:
            # Handle multi-class by using first class
            if y_proba.ndim > 1:
                y_proba = y_proba[:, 1]
            
            fpr, tpr, _ = roc_curve(y_true, y_proba)
            roc_auc = auc(fpr, tpr)
            
            ax.plot(fpr, tpr, color='#3B82F6', lw=2, 
                   label=f'ROC Curve (AUC = {roc_auc:.3f})')
            ax.plot([0, 1], [0, 1], color='gray', lw=2, linestyle='--', label='Random')
            
            ax.set_xlim([0.0, 1.0])
            ax.set_ylim([0.0, 1.05])
            ax.set_xlabel('False Positive Rate', fontsize=12)
            ax.set_ylabel('True Positive Rate', fontsize=12)
            ax.set_title(f'ROC Curve - {model_name}', fontsize=14, fontweight='bold')
            ax.legend(loc="lower right")
            
            plt.tight_layout()
        except Exception as e:
            ax.text(0.5, 0.5, f'ROC Curve not available', ha='center', va='center')
        
        return fig
    
    @staticmethod
    def figure_to_base64(fig):
        """Convert matplotlib figure to base64 encoded PNG"""
        buffer = io.BytesIO()
        fig.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        
        image_base64 = base64.b64encode(buffer.read()).decode()
        
        plt.close(fig)
        buffer.close()
        
        return image_base64
    
    @staticmethod
    def get_image_url(fig):
        """Get data URI for direct HTML embedding"""
        img_base64 = Visualizer.figure_to_base64(fig)
        return f'data:image/png;base64,{img_base64}'

#!/usr/bin/env python3
"""
Script pour générer un tableau comparatif des modèles ML
Utilise les données MLflow stockées dans le projet
"""

import os
import pandas as pd
import requests
import json
from typing import Dict, List

def get_experiments_data() -> List[Dict]:
    """Récupère les données des expériences depuis l'API"""
    try:
        response = requests.get("http://localhost:8000/experiments/history")
        if response.status_code == 200:
            data = response.json()
            return data.get("experiments", [])
        else:
            print(f"Erreur API: {response.status_code}")
            return []
    except Exception as e:
        print(f"Erreur de connexion: {e}")
        return []

def create_comparison_table(experiments: List[Dict]) -> str:
    """Crée un tableau Markdown comparatif"""
    if not experiments:
        return "Aucune expérience trouvée. Entraînez d'abord des modèles via l'interface web."

    # Grouper par model_type et prendre la meilleure run pour chaque
    model_groups = {}
    for exp in experiments:
        model_type = exp.get("model_type", "Unknown")
        accuracy = exp.get("metrics", {}).get("accuracy", 0)

        if model_type not in model_groups or accuracy > model_groups[model_type]["accuracy"]:
            model_groups[model_type] = {
                "model_name": exp.get("model_name", model_type),
                "accuracy": accuracy,
                "precision": exp.get("metrics", {}).get("precision", 0),
                "recall": exp.get("metrics", {}).get("recall", 0),
                "f1_score": exp.get("metrics", {}).get("f1_score", 0),
                "params": exp.get("params", {})
            }

    # Créer le tableau Markdown
    table = """# 📊 Comparaison des Modèles ML

| Modèle | Paramètres | Accuracy | Precision | Recall | F1-Score |
|--------|------------|----------|-----------|--------|----------|
"""

    for model_type, data in model_groups.items():
        params_str = ", ".join([f"{k}={v}" for k, v in data["params"].items()])
        if len(params_str) > 50:
            params_str = params_str[:47] + "..."

        table += f"| {model_type} | {params_str} | {data['accuracy']:.3f} | {data['precision']:.3f} | {data['recall']:.3f} | {data['f1_score']:.3f} |\n"

    # Ajouter analyse
    table += "\n## 🔍 Analyse des Résultats\n\n"

    if model_groups:
        best_model = max(model_groups.items(), key=lambda x: x[1]["accuracy"])
        table += f"**Meilleur modèle** : {best_model[0]} (Accuracy: {best_model[1]['accuracy']:.3f})\n\n"

        # Moyennes
        avg_accuracy = sum([d["accuracy"] for d in model_groups.values()]) / len(model_groups)
        table += f"**Accuracy moyenne** : {avg_accuracy:.3f}\n\n"

    return table

def save_comparison_report():
    """Génère et sauvegarde le rapport comparatif"""
    experiments = get_experiments_data()
    report = create_comparison_table(experiments)

    # Sauvegarder dans le projet
    report_path = os.path.join(os.path.dirname(__file__), "..", "RAPPORT_COMPARAISON.md")
    report_path = os.path.abspath(report_path)

    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"Rapport sauvegardé : {report_path}")
    print("\n" + report)

if __name__ == "__main__":
    save_comparison_report()
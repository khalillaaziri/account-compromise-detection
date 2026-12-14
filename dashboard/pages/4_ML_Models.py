from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.predict import load_artifacts

st.header("4. ML Models — Comparaison et importance des variables")

try:
    artifacts = load_artifacts(ROOT_DIR / "models")
except Exception as exc:
    st.error(f"Impossible de charger les artefacts : {exc}")
    st.stop()

st.subheader("Synthèse comparative des modèles (référence validation / test)")
comparison_df = pd.DataFrame(
    [
        {
            "Modèle": "Random Forest",
            "Type": "Supervisé (classification)",
            "Precision (Val)": 0.8850,
            "Recall (Val)": 0.9380,
            "F1 (Val)": 0.9107,
            "PR-AUC (Val)": 0.9687,
        },
        {
            "Modèle": "XGBoost",
            "Type": "Supervisé (gradient boosting)",
            "Precision (Val)": 0.8882,
            "Recall (Val)": 0.9312,
            "F1 (Val)": 0.9092,
            "PR-AUC (Val)": 0.9693,
        },
        {
            "Modèle": "Isolation Forest",
            "Type": "Non supervisé (anomalies)",
            "Precision (Val)": None,
            "Recall (Val)": None,
            "F1 (Val)": None,
            "PR-AUC (Val)": 0.5402,
        },
    ]
)
st.dataframe(comparison_df, use_container_width=True)

st.caption(
    "Isolation Forest est entraîné sans étiquettes (`is_malicious`) : il produit un score "
    "d'anomalie complémentaire plutôt qu'une classification supervisée directe."
)

feature_cols = artifacts["metadata"].get("feature_columns", [])
model_choice = st.selectbox(
    "Choisir un modèle pour afficher l'importance des variables",
    options=["Random Forest", "XGBoost"],
)

model_obj = artifacts["rf"] if model_choice == "Random Forest" else artifacts["xgb"]
if hasattr(model_obj, "feature_importances_") and len(feature_cols) == len(model_obj.feature_importances_):
    imp_series = (
        pd.Series(model_obj.feature_importances_, index=feature_cols)
        .sort_values(ascending=False)
        .head(15)
    )
    st.subheader(f"Top 15 variables — {model_choice}")
    st.bar_chart(imp_series)
else:
    st.info("L'importance des variables n'est pas disponible pour ce modèle.")
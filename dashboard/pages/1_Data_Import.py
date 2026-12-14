from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.feature_engineering import add_behavioral_features, build_feature_matrix
from src.predict import load_artifacts, predict_events
from src.preprocessing import preprocess_logs
from src.risk_scoring import compute_risk_scores


@st.cache_resource
def get_artifacts():
    return load_artifacts(ROOT_DIR / "models")


def run_pipeline(raw_df: pd.DataFrame) -> pd.DataFrame:
    artifacts = get_artifacts()
    metadata = artifacts["metadata"]

    prep_df = preprocess_logs(raw_df)
    feat_df = add_behavioral_features(prep_df)
    X_mat = build_feature_matrix(feat_df, metadata)
    preds_df = predict_events(X_mat, artifacts)
    risks_df = compute_risk_scores(X_mat, preds_df, metadata)

    return pd.concat([feat_df, preds_df, risks_df], axis=1)


def main() -> None:
    st.header("1. Import et préparation des données")
    st.write(
        "Importez un fichier CSV de journaux d'authentification pour valider sa structure "
        "et calculer les scores de risque."
    )

    uploaded_file = st.file_uploader("Choisir un fichier CSV", type=["csv"])

    default_path = ROOT_DIR / "data" / "raw" / "auth_logs.csv"
    use_local = False
    if default_path.exists():
        use_local = st.checkbox(
            f"Utiliser le fichier local ({default_path.relative_to(ROOT_DIR)})",
            value=uploaded_file is None,
        )

    raw_df: pd.DataFrame | None = None
    if uploaded_file is not None:
        raw_df = pd.read_csv(uploaded_file)
    elif use_local and default_path.exists():
        raw_df = pd.read_csv(default_path)

    if raw_df is None:
        st.info("Chargez un fichier CSV ou cochez l'option locale pour commencer.")
        return

    st.write(f"Dimensions chargées : **{raw_df.shape[0]} lignes** × **{raw_df.shape[1]} colonnes**")
    st.dataframe(raw_df.head(10), use_container_width=True)

    if st.button("Lancer l'analyse", type="primary"):
        try:
            with st.spinner("Traitement, calcul des variables et inférence en cours..."):
                analyzed_df = run_pipeline(raw_df)
            st.session_state["analyzed_df"] = analyzed_df
            st.success(
                f"Analyse terminée sur {len(analyzed_df)} événements. "
                "Consultez le tableau de bord ou la page Threat Detection."
            )
        except Exception as exc:
            st.error(f"Erreur lors de l'analyse : {exc}")


if __name__ == "__main__":
    main()
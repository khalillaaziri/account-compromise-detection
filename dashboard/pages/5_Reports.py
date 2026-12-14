from __future__ import annotations

import pandas as pd
import streamlit as st

st.header("5. Reports — Synthèse et export des résultats")

if "analyzed_df" not in st.session_state:
    st.warning("Aucune donnée analysée. Commencez par la page **1_Data_Import**.")
    st.stop()

df: pd.DataFrame = st.session_state["analyzed_df"]

only_alerts = st.checkbox(
    "Exporter uniquement les événements de niveau Moyen ou Élevé",
    value=True,
)

export_df = df.copy()
if only_alerts and "risk_level" in export_df.columns:
    export_df = export_df[export_df["risk_level"].isin(["Moyen", "Élevé"])]

st.write(f"Nombre de lignes prêtes à l'export : **{len(export_df)}**")

if "risk_level" in df.columns:
    summary = (
        df.groupby("risk_level")
        .agg(
            evenements=("risk_score", "count"),
            score_moyen=("risk_score", "mean"),
            score_max=("risk_score", "max"),
        )
        .round(2)
    )
    st.subheader("Résumé par niveau de risque")
    st.dataframe(summary, use_container_width=True)

csv_bytes = export_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Télécharger les résultats (CSV)",
    data=csv_bytes,
    file_name="account_compromise_analysis.csv",
    mime="text/csv",
)
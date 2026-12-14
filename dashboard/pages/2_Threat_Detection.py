from __future__ import annotations

import pandas as pd
import streamlit as st

st.header("2. Threat Detection — Sessions suspectes")

if "analyzed_df" not in st.session_state:
    st.warning("Aucune donnée analysée. Commencez par la page **1_Data_Import**.")
    st.stop()

df: pd.DataFrame = st.session_state["analyzed_df"]

col_f1, col_f2, col_f3 = st.columns(3)

levels = ["Élevé", "Moyen", "Faible"]
selected_levels = col_f1.multiselect(
    "Niveaux de risque",
    options=levels,
    default=["Élevé", "Moyen"],
)

min_score = col_f2.slider(
    "Score de risque minimum",
    min_value=0.0,
    max_value=100.0,
    value=40.0,
    step=5.0,
)

users = ["Tous"] + sorted(df["user_id"].dropna().unique().tolist()) if "user_id" in df.columns else ["Tous"]
selected_user = col_f3.selectbox("Utilisateur", options=users)

filtered = df.copy()
if selected_levels and "risk_level" in filtered.columns:
    filtered = filtered[filtered["risk_level"].isin(selected_levels)]
if "risk_score" in filtered.columns:
    filtered = filtered[filtered["risk_score"] >= min_score]
if selected_user != "Tous" and "user_id" in filtered.columns:
    filtered = filtered[filtered["user_id"] == selected_user]

filtered = filtered.sort_values("risk_score", ascending=False)

st.write(f"**{len(filtered)}** événement(s) correspondent aux filtres.")

display_cols = [
    c
    for c in [
        "event_id",
        "timestamp",
        "user_id",
        "user_role",
        "src_host",
        "src_subnet",
        "dst_host",
        "logon_type",
        "auth_protocol",
        "proba_rf",
        "proba_xgb",
        "iso_norm_score",
        "risk_score",
        "risk_level",
        "risk_reasons",
    ]
    if c in filtered.columns
]

st.dataframe(filtered[display_cols].head(200), use_container_width=True)

if not filtered.empty:
    st.subheader("Détail d'une alerte sélectionnée")
    idx_choice = st.selectbox(
        "Choisir l'index de ligne à inspecter",
        options=filtered.index.tolist()[:200],
    )
    row = filtered.loc[idx_choice]
    c1, c2, c3 = st.columns(3)
    c1.metric("Score de risque", f"{row.get('risk_score', 'N/A')} / 100")
    c2.metric("Niveau", str(row.get("risk_level", "N/A")))
    c3.metric("Probabilité moyenne (RF/XGB)", str(row.get("proba_moy", "N/A")))
    st.write("**Signaux explicatifs :**", row.get("risk_reasons", "Aucun détail"))
    st.caption(
        "Rappel : ce signalement aide à prioriser l'investigation et ne vaut pas preuve "
        "définitive de compromission."
    )
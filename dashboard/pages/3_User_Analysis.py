from __future__ import annotations

import pandas as pd
import streamlit as st

st.header("3. User Analysis — Profil et activité d'un compte")

if "analyzed_df" not in st.session_state:
    st.warning("Aucune donnée analysée. Commencez par la page **1_Data_Import**.")
    st.stop()

df: pd.DataFrame = st.session_state["analyzed_df"]

if "user_id" not in df.columns or df["user_id"].empty:
    st.error("La colonne `user_id` est absente des données analysées.")
    st.stop()

user_list = sorted(df["user_id"].dropna().unique().tolist())
selected_user = st.selectbox("Sélectionner un identifiant utilisateur", options=user_list)

user_df = df[df["user_id"] == selected_user].sort_values("timestamp_dt" if "timestamp_dt" in df.columns else df.index)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Événements du compte", len(user_df))
m2.metric("Rôle(s)", ", ".join(map(str, user_df["user_role"].unique())) if "user_role" in user_df.columns else "N/A")
m3.metric("Score moyen", f"{user_df['risk_score'].mean():.1f}" if "risk_score" in user_df.columns else "N/A")
m4.metric(
    "Alertes Élevées",
    int((user_df["risk_level"] == "Élevé").sum()) if "risk_level" in user_df.columns else 0,
)

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Machines destinations (dst_host)")
    if "dst_host" in user_df.columns:
        st.dataframe(user_df["dst_host"].value_counts().head(10), use_container_width=True)

with col_b:
    st.subheader("Sous-réseaux sources (src_subnet)")
    if "src_subnet" in user_df.columns:
        st.dataframe(user_df["src_subnet"].value_counts().head(10), use_container_width=True)

if "hour" in user_df.columns:
    st.subheader("Répartition horaire (0h - 23h)")
    hour_counts = user_df["hour"].value_counts().reindex(range(24), fill_value=0)
    st.bar_chart(hour_counts)

st.subheader("Historique des événements et sessions signalées")
hist_cols = [
    c
    for c in [
        "timestamp",
        "src_host",
        "src_subnet",
        "dst_host",
        "logon_type",
        "auth_protocol",
        "user_events_last_1h",
        "risk_score",
        "risk_level",
        "risk_reasons",
    ]
    if c in user_df.columns
]
st.dataframe(user_df[hist_cols], use_container_width=True)
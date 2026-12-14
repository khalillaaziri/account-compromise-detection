from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.predict import load_artifacts

st.set_page_config(
    page_title="Account Compromise Detection",
    page_icon="🛡️",
    layout="wide",
)


@st.cache_resource
def get_artifacts():
    return load_artifacts(ROOT_DIR / "models")


def main() -> None:
    st.title("Account Compromise Detection")
    st.caption(
        "Outil d'aide à l'analyse des journaux d'authentification par Machine Learning"
    )

    st.info(
        "Limite d'interprétation : un score ou une alerte signale un comportement atypique "
        "ou suspect ; il ne constitue pas une preuve formelle de compromission et doit "
        "être vérifié par un analyste."
    )

    try:
        artifacts = get_artifacts()
        st.success(
            f"Artefacts chargés : {len(artifacts['metadata']['feature_columns'])} variables "
            "prêtes pour l'analyse."
        )
    except Exception as exc:
        st.error(f"Impossible de charger les modèles dans `models/` : {exc}")
        return

    if "analyzed_df" not in st.session_state:
        st.warning(
            "Aucun jeu de données analysé en mémoire. Rendez-vous sur la page "
            "**1_Data_Import** pour importer un fichier CSV et lancer l'analyse."
        )
        return

    df_res = st.session_state["analyzed_df"]
    total_events = len(df_res)
    unique_users = df_res["user_id"].nunique() if "user_id" in df_res.columns else 0
    high_risk = int((df_res["risk_level"] == "Élevé").sum())
    med_risk = int((df_res["risk_level"] == "Moyen").sum())
    avg_score = float(df_res["risk_score"].mean())

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Événements analysés", f"{total_events:,}".replace(",", " "))
    col2.metric("Comptes concernés", f"{unique_users}")
    col3.metric("Alertes Élevées / Moyennes", f"{high_risk} / {med_risk}")
    col4.metric("Score de risque moyen", f"{avg_score:.1f} / 100")

    st.subheader("Répartition des niveaux de risque")
    st.bar_chart(df_res["risk_level"].value_counts())

    st.subheader("Top 15 événements les plus risqués")
    cols_to_show = [
        c
        for c in [
            "timestamp",
            "user_id",
            "user_role",
            "src_host",
            "dst_host",
            "logon_type",
            "auth_protocol",
            "risk_score",
            "risk_level",
            "risk_reasons",
        ]
        if c in df_res.columns
    ]
    st.dataframe(
        df_res.sort_values("risk_score", ascending=False)[cols_to_show].head(15),
        use_container_width=True,
    )


if __name__ == "__main__":
    main()
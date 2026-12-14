from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def compute_risk_scores(
    X_features: pd.DataFrame,
    predictions_df: pd.DataFrame,
    metadata: dict[str, Any],
) -> pd.DataFrame:
    """Calcule un score de risque (0-100), un niveau et une explication par événement."""
    weights = metadata.get("risk_weights", {})
    sup_max = float(weights.get("supervised_max_points", 65.0))
    iso_max = float(weights.get("isolation_max_points", 15.0))
    dc_bonus = float(weights.get("dc_target_bonus", 8.0))
    new_dst_bonus = float(weights.get("new_dst_host_bonus", 6.0))
    burst_threshold = int(weights.get("burst_1h_threshold", 5))
    burst_bonus = float(weights.get("burst_1h_bonus", 6.0))

    proba_moy = predictions_df["proba_moy"].to_numpy(dtype=float)
    iso_norm = predictions_df["iso_norm_score"].to_numpy(dtype=float)

    is_dc = (
        X_features["is_dc_target_int"].to_numpy(dtype=float)
        if "is_dc_target_int" in X_features.columns
        else np.zeros(len(X_features))
    )
    is_new_dst = (
        X_features["is_new_dst_host"].to_numpy(dtype=float)
        if "is_new_dst_host" in X_features.columns
        else np.zeros(len(X_features))
    )
    events_1h = (
        X_features["user_events_last_1h"].to_numpy(dtype=float)
        if "user_events_last_1h" in X_features.columns
        else np.zeros(len(X_features))
    )
    is_burst = (events_1h >= burst_threshold).astype(float)

    behavioral_points = (is_dc * dc_bonus) + (is_new_dst * new_dst_bonus) + (is_burst * burst_bonus)
    raw_score = (sup_max * proba_moy) + (iso_max * iso_norm) + behavioral_points
    risk_score = np.round(np.clip(raw_score, 0.0, 100.0), 1)

    risk_level = np.where(
        risk_score >= 70.0,
        "Élevé",
        np.where(risk_score >= 40.0, "Moyen", "Faible"),
    )

    reasons: list[str] = []
    for idx in range(len(X_features)):
        active_reasons: list[str] = []
        if proba_moy[idx] >= 0.7:
            active_reasons.append(f"Probabilité supervisée élevée ({proba_moy[idx]:.2f})")
        if iso_norm[idx] >= 0.6:
            active_reasons.append("Score d'anomalie Isolation Forest élevé")
        if is_dc[idx] > 0:
            active_reasons.append("Cible : contrôleur de domaine")
        if is_new_dst[idx] > 0:
            active_reasons.append("Nouvelle machine de destination pour l'utilisateur")
        if is_burst[idx] > 0:
            active_reasons.append(f"Activité fréquente ({int(events_1h[idx])} événements / 1h)")

        reasons.append(" ; ".join(active_reasons) if active_reasons else "Activité sans signal majeur")

    return pd.DataFrame(
        {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "risk_reasons": reasons,
        },
        index=X_features.index,
    )
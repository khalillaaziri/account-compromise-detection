from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd


def load_artifacts(models_dir: str | Path = "models") -> dict[str, Any]:
    """Charge les modèles entraînés et les métadonnées depuis le dossier models/."""
    base_dir = Path(models_dir)

    metadata_path = base_dir / "metadata.json"
    if not metadata_path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {metadata_path}")

    with open(metadata_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    artifacts: dict[str, Any] = {"metadata": metadata}
    model_files = {
        "rf": "random_forest.pkl",
        "xgb": "xgboost.pkl",
        "iso": "isolation_forest.pkl",
    }

    for key, filename in model_files.items():
        path = base_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Modèle introuvable : {path}")
        artifacts[key] = joblib.load(path)

    return artifacts


def predict_events(
    X: pd.DataFrame,
    artifacts: dict[str, Any],
    threshold: float = 0.5,
) -> pd.DataFrame:
    """Calcule les probabilités, prédictions et scores d'anomalie sur la matrice X."""
    feature_columns: list[str] = artifacts["metadata"]["feature_columns"]
    X_aligned = X.reindex(columns=feature_columns, fill_value=0)

    rf_model = artifacts["rf"]
    xgb_model = artifacts["xgb"]
    iso_model = artifacts["iso"]

    proba_rf = rf_model.predict_proba(X_aligned)[:, 1]
    proba_xgb = xgb_model.predict_proba(X_aligned)[:, 1]
    proba_moy = 0.5 * (proba_rf + proba_xgb)

    pred_rf = (proba_rf >= threshold).astype(int)
    pred_xgb = (proba_xgb >= threshold).astype(int)

    # Isolation Forest : decision_function plus faible => plus anormal
    iso_anomaly_raw = -iso_model.decision_function(X_aligned)
    iso_min = float(np.min(iso_anomaly_raw))
    iso_max = float(np.max(iso_anomaly_raw))
    iso_norm = (iso_anomaly_raw - iso_min) / (iso_max - iso_min + 1e-9)

    return pd.DataFrame(
        {
            "proba_rf": np.round(proba_rf, 4),
            "proba_xgb": np.round(proba_xgb, 4),
            "proba_moy": np.round(proba_moy, 4),
            "pred_rf": pred_rf,
            "pred_xgb": pred_xgb,
            "iso_anomaly_score": np.round(iso_anomaly_raw, 4),
            "iso_norm_score": np.round(iso_norm, 4),
        },
        index=X.index,
    )
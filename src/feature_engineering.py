from __future__ import annotations

from typing import Any

import pandas as pd


def add_behavioral_features(df_sorted: pd.DataFrame) -> pd.DataFrame:
    """Calcule des variables comportementales sans fuite temporelle sur un DataFrame trié."""
    out = df_sorted.sort_values(["timestamp_dt", "event_id"]).reset_index(drop=True).copy()

    out["is_new_dst_host"] = (
        out.groupby("user_id")["dst_host"]
        .transform(lambda s: ~s.duplicated())
        .astype(int)
    )

    out["is_new_src_subnet"] = (
        out.groupby("user_id")["src_subnet"]
        .transform(lambda s: ~s.duplicated())
        .astype(int)
    )

    out["user_prev_events"] = out.groupby("user_id").cumcount()

    # Nombre d'événements de l'utilisateur dans la fenêtre glissante d'1 heure
    indexed = out.set_index("timestamp_dt").sort_index()
    counts_1h = (
        indexed.groupby("user_id")["event_id"]
        .rolling("1h")
        .count()
        .reset_index(level=0, drop=True)
    )
    # Réaligner sur l'ordre original de `out`
    counts_aligned = counts_1h.reindex(out["timestamp_dt"])
    out["user_events_last_1h"] = counts_aligned.to_numpy()

    return out


def build_feature_matrix(
    df_features: pd.DataFrame, metadata: dict[str, Any]
) -> pd.DataFrame:
    """Construit la matrice X alignée sur `metadata['feature_columns']`."""
    num_cols: list[str] = metadata["num_cols"]
    onehot_cols: list[str] = metadata["onehot_cols"]
    freq_cols: list[str] = metadata["freq_cols"]
    freq_maps: dict[str, dict[str, float]] = metadata["freq_maps"]
    feature_columns: list[str] = metadata["feature_columns"]

    parts: list[pd.DataFrame] = []

    missing_num = [c for c in num_cols if c not in df_features.columns]
    if missing_num:
        raise ValueError(f"Colonnes numériques manquantes avant encodage : {missing_num}")
    parts.append(df_features[num_cols].copy())

    freq_df = pd.DataFrame(index=df_features.index)
    for col in freq_cols:
        mapping = freq_maps.get(col, {})
        freq_df[f"{col}_freq"] = df_features[col].map(mapping).fillna(0.0)
    parts.append(freq_df)

    existing_onehot = [c for c in onehot_cols if c in df_features.columns]
    if existing_onehot:
        dummies = pd.get_dummies(df_features[existing_onehot], dtype=int)
        parts.append(dummies)

    X = pd.concat(parts, axis=1)
    X = X.reindex(columns=feature_columns, fill_value=0)
    return X
from __future__ import annotations

import pandas as pd

REQUIRED_RAW_COLUMNS = [
    "event_id",
    "timestamp",
    "user_id",
    "user_role",
    "src_host",
    "src_subnet",
    "dst_host",
    "auth_protocol",
    "logon_type",
    "auth_result",
    "is_domain_controller_target",
]


def validate_raw_columns(df: pd.DataFrame) -> None:
    """Vérifie que les colonnes attendues sont présentes dans le fichier d'entrée."""
    missing = [col for col in REQUIRED_RAW_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes dans les données : {missing}")


def preprocess_logs(df: pd.DataFrame) -> pd.DataFrame:
    """Nettoie les logs d'authentification, trie par date et ajoute les variables temporelles."""
    validate_raw_columns(df)

    out = df.copy()
    out["timestamp_dt"] = pd.to_datetime(out["timestamp"], errors="coerce")
    invalid_ts = int(out["timestamp_dt"].isna().sum())
    if invalid_ts > 0:
        raise ValueError(f"{invalid_ts} ligne(s) ont un timestamp invalide.")

    out = out.sort_values(["timestamp_dt", "event_id"]).reset_index(drop=True)

    out["hour"] = out["timestamp_dt"].dt.hour
    out["day_of_week"] = out["timestamp_dt"].dt.day_of_week
    out["is_weekend"] = out["day_of_week"].isin([4, 5, 6]).astype(int)

    # Conversion booléenne robuste (gère bool ou chaîne 'True'/'False')
    if out["is_domain_controller_target"].dtype == bool:
        dc_bool = out["is_domain_controller_target"]
    else:
        dc_bool = (
            out["is_domain_controller_target"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin(["true", "1", "yes"])
        )
    out["is_dc_target_int"] = dc_bool.astype(int)

    return out
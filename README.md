# Account Compromise Detection

Système modulaire d'aide à l'analyse des journaux d'authentification par Machine Learning pour détecter des comportements atypiques ou suspects liés à une éventuelle compromission de compte.

> **Limite d'interprétation :** un score ou une alerte signale une activité atypique ou suspecte ; il ne constitue pas une preuve formelle de compromission et doit être vérifié par un analyste sécurité.

---

## 1. Vue d'ensemble et méthodologie

* **Données :** journaux d'authentification synthétiques d'entreprise (180 000 événements, 14 variables initiales).
* **Audit de *data leakage* :** exclusion des variables révélant directement l'attaque (`attack_chain_id`, `mitre_technique`) afin d'éviter toute fuite d'information à l'inférence.
* **Découpage temporel :** séparation chronologique *Train / Validation / Test* respectant l'ordre des événements.
* **Ingénierie des variables :** extraction temporelle (`hour`, `day_of_week`, `is_weekend`, `is_dc_target_int`), signaux comportementaux (`is_new_dst_host`, `is_new_src_subnet`, `user_prev_events`, `user_events_last_1h`), encodage *one-hot* et encodage par fréquence calculé sur *Train*.
* **Modélisation et score de risque :** combinaison de modèles supervisés (**Random Forest**, **XGBoost**) et non supervisé (**Isolation Forest**) pour produire un score de risque sur **0–100**, un niveau (`Faible`, `Moyen`, `Élevé`) et une explication lisible des signaux.

### Résultats clés (jeu de Test — Random Forest, seuil 0,50)

* **Precision :** `0,8871` | **Recall :** `0,9365` | **F1-score :** `0,9111` | **PR-AUC :** `0,9702`
* **Score de risque moyen :** `62,8` (malveillants) vs `12,7` (normaux)

---

## 2. Structure du projet

```text
account-compromise-detection/
├── dashboard/
│   ├── app.py
│   └── pages/
│       ├── 1_Data_Import.py
│       ├── 2_Threat_Detection.py
│       ├── 3_User_Analysis.py
│       ├── 4_ML_Models.py
│       └── 5_Reports.py
├── data/
│   ├── raw/
│   └── processed/
├── models/
│   ├── random_forest.pkl
│   ├── xgboost.pkl
│   ├── isolation_forest.pkl
│   └── metadata.json
├── notebooks/
├── src/
│   ├── __init__.py
│   ├── preprocessing.py
│   ├── feature_engineering.py
│   ├── predict.py
│   └── risk_scoring.py
├── tests/
│   ├── test_preprocessing.py
│   ├── test_prediction.py
│   └── test_risk_scoring.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── README.md
└── requirements.txt
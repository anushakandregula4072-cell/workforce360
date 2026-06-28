"""
WorkForce360 — Prediction Utility
models/predict.py

Used by Streamlit Churn Predictor page for real-time employee risk scoring.
"""

import pandas as pd
import numpy as np
import joblib
import os

BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
ARTIFACT_DIR = os.path.join(BASE_DIR, 'artifacts')


def load_artifacts():
    """Load model, encoders, and feature list from artifacts directory."""
    model        = joblib.load(os.path.join(ARTIFACT_DIR, 'xgb_model.pkl'))
    encoders     = joblib.load(os.path.join(ARTIFACT_DIR, 'label_encoders.pkl'))
    feature_cols = joblib.load(os.path.join(ARTIFACT_DIR, 'feature_columns.pkl'))
    return model, encoders, feature_cols


def predict_attrition(input_dict: dict) -> dict:
    """
    Predict attrition probability for a single employee.

    Parameters
    ----------
    input_dict : dict
        Raw (pre-encoding) feature values matching the training schema.

    Returns
    -------
    dict with keys:
        probability  : float  — attrition probability [0, 1]
        risk_label   : str    — 'HIGH RISK' | 'MEDIUM RISK' | 'LOW RISK'
        risk_color   : str    — hex color for UI badge
        risk_emoji   : str    — emoji for UI display
    """
    model, encoders, feature_cols = load_artifacts()

    df = pd.DataFrame([input_dict])

    # Encode categorical columns using saved LabelEncoders
    for col, le in encoders.items():
        if col in df.columns:
            try:
                df[col] = le.transform(df[col].astype(str))
            except ValueError:
                # Unseen label — fall back to most common class
                df[col] = le.transform([le.classes_[0]])

    # Ensure all training features are present in correct order
    for col in feature_cols:
        if col not in df.columns:
            df[col] = 0
    df = df[feature_cols]

    prob = float(model.predict_proba(df)[0][1])

    if prob >= 0.65:
        label, color, emoji = 'HIGH RISK',    '#e74c3c', '🔴'
    elif prob >= 0.35:
        label, color, emoji = 'MEDIUM RISK',  '#f39c12', '🟡'
    else:
        label, color, emoji = 'LOW RISK',     '#2ecc71', '🟢'

    return {
        'probability': prob,
        'risk_label':  label,
        'risk_color':  color,
        'risk_emoji':  emoji,
    }


def artifacts_exist() -> bool:
    """Check if all three required model artifacts are present."""
    required = ['xgb_model.pkl', 'label_encoders.pkl', 'feature_columns.pkl']
    return all(
        os.path.exists(os.path.join(ARTIFACT_DIR, f)) for f in required
    )

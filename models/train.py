"""
WorkForce360 — XGBoost Attrition Predictor
Training Script | models/train.py

Run: python models/train.py
Expected AUC: >= 0.80
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend — Windows compatibility
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (roc_auc_score, classification_report,
                             confusion_matrix, roc_curve)
import xgboost as xgb
import shap
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────────────────────────────────────
# PATHS
# ─────────────────────────────────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
DATA_PATH    = os.path.join(BASE_DIR, '..', 'data', 'processed', 'hr_clean.csv')
ARTIFACT_DIR = os.path.join(BASE_DIR, 'artifacts')
FIGURE_DIR   = os.path.join(BASE_DIR, '..', 'data', 'processed', 'figures')

os.makedirs(ARTIFACT_DIR, exist_ok=True)
os.makedirs(FIGURE_DIR, exist_ok=True)

# ─────────────────────────────────────────────────────────────────────────────
# LOAD DATA
# ─────────────────────────────────────────────────────────────────────────────
print("=" * 55)
print("  WorkForce360 — XGBoost Attrition Model Training")
print("=" * 55)

df = pd.read_csv(DATA_PATH)
print(f"\n[1/7] Loaded: {df.shape[0]} rows × {df.shape[1]} columns")

# ─────────────────────────────────────────────────────────────────────────────
# FEATURE ENGINEERING
# ─────────────────────────────────────────────────────────────────────────────
# Drop columns irrelevant to modelling
df.drop(columns=['EmployeeNumber', 'EmployeeCount', 'Over18', 'StandardHours'],
        inplace=True, errors='ignore')

# Target: AttritionBinary (0/1) — never use raw 'Attrition' string in model
if 'AttritionBinary' not in df.columns:
    df['AttritionBinary'] = (df['Attrition'] == 'Yes').astype(int)
df.drop(columns=['Attrition'], inplace=True, errors='ignore')

# Drop helper columns added in EDA (e.g. AgeGroup categorical)
df.drop(columns=['AgeGroup'], inplace=True, errors='ignore')

# Label-encode all remaining categorical features
categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
label_encoders = {}

for col in categorical_cols:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    label_encoders[col] = le

joblib.dump(label_encoders, os.path.join(ARTIFACT_DIR, 'label_encoders.pkl'))
print(f"[2/7] Encoded {len(categorical_cols)} categorical columns: {categorical_cols}")

# ─────────────────────────────────────────────────────────────────────────────
# TRAIN / TEST SPLIT  (stratify=y — required by ML rules)
# ─────────────────────────────────────────────────────────────────────────────
X = df.drop(columns=['AttritionBinary'])
y = df['AttritionBinary']

joblib.dump(X.columns.tolist(), os.path.join(ARTIFACT_DIR, 'feature_columns.pkl'))

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=100, stratify=y
)

print(f"[3/7] Split — Train: {X_train.shape}, Test: {X_test.shape}")
print(f"       Class balance — Train: {y_train.mean():.3f} | Test: {y_test.mean():.3f}")

# ─────────────────────────────────────────────────────────────────────────────
# MODEL — XGBoost with scale_pos_weight for class imbalance (~1:5.2)
# ─────────────────────────────────────────────────────────────────────────────
scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
print(f"\n[4/7] Training XGBoost (scale_pos_weight={scale_pos_weight:.2f})...")

model = xgb.XGBClassifier(
    n_estimators=300,
    max_depth=4,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    scale_pos_weight=scale_pos_weight,
    eval_metric='logloss',
    random_state=42,
    n_jobs=-1
)

model.fit(
    X_train, y_train,
    eval_set=[(X_test, y_test)],
    verbose=50
)

# ─────────────────────────────────────────────────────────────────────────────
# EVALUATION
# ─────────────────────────────────────────────────────────────────────────────
y_pred_proba = model.predict_proba(X_test)[:, 1]
y_pred       = model.predict(X_test)
auc          = roc_auc_score(y_test, y_pred_proba)

print(f"\n[5/7] Evaluation:")
print(f"{'='*55}")
print(f"  TEST AUC  :  {auc:.4f}  {'✓ PASS' if auc >= 0.80 else '✗ Below target 0.80'}")
print(f"{'='*55}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred, target_names=['Stayed', 'Left']))

# 5-Fold Cross-Validation
cv      = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
cv_aucs = cross_val_score(model, X, y, cv=cv, scoring='roc_auc', n_jobs=-1)
print(f"5-Fold CV AUC: {cv_aucs.mean():.4f} ± {cv_aucs.std():.4f}")

# ─────────────────────────────────────────────────────────────────────────────
# ROC CURVE
# ─────────────────────────────────────────────────────────────────────────────
fpr, tpr, _ = roc_curve(y_test, y_pred_proba)
plt.figure(figsize=(7, 5))
plt.plot(fpr, tpr, 'b-', linewidth=2, label=f'XGBoost (AUC = {auc:.3f})')
plt.plot([0, 1], [0, 1], 'r--', linewidth=1, label='Random (AUC = 0.500)')
plt.fill_between(fpr, tpr, alpha=0.15)
plt.xlabel('False Positive Rate', fontsize=12)
plt.ylabel('True Positive Rate', fontsize=12)
plt.title('ROC Curve — Attrition Prediction', fontsize=14, fontweight='bold')
plt.legend(fontsize=11)
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_DIR, 'ml_roc_curve.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: ml_roc_curve.png")

# ─────────────────────────────────────────────────────────────────────────────
# FEATURE IMPORTANCE
# ─────────────────────────────────────────────────────────────────────────────
feat_imp = pd.DataFrame({
    'Feature':    X.columns,
    'Importance': model.feature_importances_
}).sort_values('Importance', ascending=False).head(20)

plt.figure(figsize=(9, 7))
plt.barh(feat_imp['Feature'][::-1], feat_imp['Importance'][::-1], color='#3498db')
plt.xlabel('Feature Importance (XGBoost gain)', fontsize=12)
plt.title('Top 20 Feature Importances — Attrition Model', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_DIR, 'ml_feature_importance.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: ml_feature_importance.png")

feat_imp.to_csv(os.path.join(ARTIFACT_DIR, 'feature_importance.csv'), index=False)

# ─────────────────────────────────────────────────────────────────────────────
# SHAP — TreeExplainer (required by ML rules; faster & deterministic)
# ─────────────────────────────────────────────────────────────────────────────
print("\n[6/7] Computing SHAP values (may take 1-2 minutes)...")
explainer   = shap.TreeExplainer(model)
shap_values = explainer.shap_values(X_test)

# SHAP Summary Plot
plt.figure(figsize=(10, 8))
shap.summary_plot(shap_values, X_test, show=False, max_display=20)
plt.title('SHAP Feature Impact on Attrition Prediction', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_DIR, 'ml_shap_summary.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: ml_shap_summary.png")

# SHAP Waterfall — highest-risk employee
high_risk_idx     = int(np.argmax(y_pred_proba))
shap_explanation  = explainer(X_test)

plt.figure(figsize=(10, 6))
shap.waterfall_plot(shap_explanation[high_risk_idx], max_display=15, show=False)
plt.title('SHAP Waterfall — Highest Risk Employee', fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig(os.path.join(FIGURE_DIR, 'ml_shap_waterfall.png'), dpi=150, bbox_inches='tight')
plt.close()
print("Saved: ml_shap_waterfall.png")

# ─────────────────────────────────────────────────────────────────────────────
# SAVE MODEL ARTIFACTS (all three required by ML rules)
# ─────────────────────────────────────────────────────────────────────────────
joblib.dump(model, os.path.join(ARTIFACT_DIR, 'xgb_model.pkl'))
print("\n[7/7] Artifacts saved:")
print(f"  models/artifacts/xgb_model.pkl")
print(f"  models/artifacts/label_encoders.pkl")
print(f"  models/artifacts/feature_columns.pkl")
print(f"  models/artifacts/feature_importance.csv")

print(f"\n{'='*55}")
print(f"  TRAINING COMPLETE")
print(f"  Final Test AUC : {auc:.4f}  {'✓ TARGET MET (>= 0.80)' if auc >= 0.80 else '✗ Below target'}")
print(f"{'='*55}")

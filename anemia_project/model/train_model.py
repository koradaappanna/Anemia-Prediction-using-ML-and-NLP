"""
Anemia Prediction - Model Training Script
Trains Random Forest, Logistic Regression, Decision Tree, XGBoost, SVM
Saves the best model (Random Forest) as anemia_model.pkl
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
import pickle
import os

# ─────────────────────────────────────────────
# 1. Generate Synthetic Dataset
# ─────────────────────────────────────────────
np.random.seed(42)
n_samples = 1000

# Simulate anemic patients (lower HB, RBC, MCV, MCH)
n_anemic = 400
anemic = pd.DataFrame({
    'HB':     np.random.normal(9.5, 1.5, n_anemic).clip(5, 12),
    'RBC':    np.random.normal(3.5, 0.5, n_anemic).clip(2.0, 4.5),
    'MCV':    np.random.normal(72, 8, n_anemic).clip(55, 85),
    'MCH':    np.random.normal(22, 3, n_anemic).clip(14, 28),
    'Gender': np.random.choice([0, 1], n_anemic),  # 0=Female, 1=Male
    'Age':    np.random.randint(5, 80, n_anemic),
    'Result': 1  # Anemic
})

# Simulate normal patients (normal ranges)
n_normal = 600
normal = pd.DataFrame({
    'HB':     np.random.normal(13.5, 1.2, n_normal).clip(12, 18),
    'RBC':    np.random.normal(4.8, 0.4, n_normal).clip(4.0, 6.5),
    'MCV':    np.random.normal(88, 6, n_normal).clip(80, 100),
    'MCH':    np.random.normal(29, 2, n_normal).clip(26, 34),
    'Gender': np.random.choice([0, 1], n_normal),
    'Age':    np.random.randint(5, 80, n_normal),
    'Result': 0  # Normal
})

df = pd.concat([anemic, normal], ignore_index=True).sample(frac=1, random_state=42).reset_index(drop=True)

# Save dataset
df.to_csv(os.path.join(os.path.dirname(__file__), 'anemia_dataset.csv'), index=False)
print(f"Dataset created: {len(df)} samples | Anemic: {df['Result'].sum()} | Normal: {(df['Result']==0).sum()}")

# ─────────────────────────────────────────────
# 2. Preprocessing
# ─────────────────────────────────────────────
X = df[['HB', 'RBC', 'MCV', 'MCH', 'Gender', 'Age']]
y = df['Result']

scaler = MinMaxScaler()
X_scaled = scaler.fit_transform(X)

X_train, X_test, y_train, y_test = train_test_split(X_scaled, y, test_size=0.2, random_state=42, stratify=y)

# ─────────────────────────────────────────────
# 3. Train & Evaluate All Models
# ─────────────────────────────────────────────
models = {
    'Random Forest':      RandomForestClassifier(n_estimators=100, random_state=42),
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
    'Decision Tree':      DecisionTreeClassifier(random_state=42),
    'SVM':                SVC(probability=True, random_state=42),
}

print("\n" + "="*60)
print("MODEL PERFORMANCE COMPARISON")
print("="*60)

results = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    acc  = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec  = recall_score(y_test, y_pred)
    f1   = f1_score(y_test, y_pred)
    results[name] = {'model': model, 'accuracy': acc, 'precision': prec, 'recall': rec, 'f1': f1}
    print(f"{name:<22} | Acc: {acc:.4f} | Prec: {prec:.4f} | Rec: {rec:.4f} | F1: {f1:.4f}")

print("="*60)

# ─────────────────────────────────────────────
# 4. Save Best Model + Scaler
# ─────────────────────────────────────────────
best_model = results['Random Forest']['model']
model_dir  = os.path.dirname(__file__)

with open(os.path.join(model_dir, 'anemia_model.pkl'), 'wb') as f:
    pickle.dump(best_model, f)

with open(os.path.join(model_dir, 'scaler.pkl'), 'wb') as f:
    pickle.dump(scaler, f)

print("\nSaved: anemia_model.pkl  (Random Forest)")
print("Saved: scaler.pkl")
print("\nTraining complete!")

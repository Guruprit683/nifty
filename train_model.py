import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from xgboost import XGBClassifier
import joblib
import json

# =============================
# LOAD DATA
# =============================
df = pd.read_csv("processed_nse_data.csv")
print("Data Shape:", df.shape)

# =============================
# SELECT FEATURES
# =============================
features = [
    "Open", "High", "Low", "Close", "Volume",
    "Return", "MA5", "MA20", "Prev_Close", "Price_Change"
]

X = df[features]
y = df["Target"]

# =============================
# TRAIN TEST SPLIT (TIME SERIES)
# =============================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, shuffle=False
)

# =============================
# DECISION TREE
# =============================
dt = DecisionTreeClassifier(max_depth=10, random_state=42)
dt.fit(X_train, y_train)
dt_pred = dt.predict(X_test)
dt_acc = accuracy_score(y_test, dt_pred)
print("\n🌳 Decision Tree Accuracy:", round(dt_acc, 4))

# =============================
# RANDOM FOREST
# =============================
rf = RandomForestClassifier(
    n_estimators=200,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)
rf.fit(X_train, y_train)
rf_pred = rf.predict(X_test)
rf_acc = accuracy_score(y_test, rf_pred)
print("\n🌲 Random Forest Accuracy:", round(rf_acc, 4))

# =============================
# XGBOOST
# =============================
xgb = XGBClassifier(
    n_estimators=200,
    max_depth=5,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    eval_metric="logloss"
)
xgb.fit(X_train, y_train)
xgb_pred = xgb.predict(X_test)
xgb_acc = accuracy_score(y_test, xgb_pred)
print("\n🚀 XGBoost Accuracy:", round(xgb_acc, 4))

# =============================
# ENSEMBLE (OPTIONAL METRIC)
# =============================
ensemble_sum = dt_pred + rf_pred + xgb_pred
ensemble_pred = np.where(ensemble_sum >= 2, 1, 0)
ensemble_acc = accuracy_score(y_test, ensemble_pred)
print("\n🧠 Ensemble Accuracy:", round(ensemble_acc, 4))

# =============================
# CLASSIFICATION REPORT
# =============================
print("\n Classification Report (Random Forest):\n")
print(classification_report(y_test, rf_pred))

# =============================
# FORCE BEST MODEL = RANDOM FOREST
# =============================
best_model = rf
best_name = "Random Forest"
best_acc = rf_acc

print(f"\n✅ Best model fixed as: {best_name} with accuracy {round(best_acc, 4)}")

'''
# =============================
# AUTO SELECT BEST MODEL
# =============================

models = {
    "Decision Tree": (dt, dt_acc),
    "Random Forest": (rf, rf_acc),
    "XGBoost": (xgb, xgb_acc)
}

# highest accuracy wala model
best_name = max(models, key=lambda k: models[k][1])
best_model, best_acc = models[best_name]

print(f"\n🏆 Best model selected: {best_name} with accuracy {round(best_acc, 4)}")
'''
# =============================
# SAVE MODEL
# =============================
joblib.dump(best_model, "best_stock_model.pkl")
print(" Model saved as best_stock_model.pkl")

# =============================
# SAVE METRICS (FOR DASHBOARD)
# =============================
metrics = {
    "Decision Tree": dt_acc,
    "Random Forest": rf_acc,
    "XGBoost": xgb_acc,
    "Ensemble": ensemble_acc,
    "Best Model": best_name
}

with open("model_metrics.json", "w") as f:
    json.dump(metrics, f, indent=4)

print(" Metrics saved to model_metrics.json")

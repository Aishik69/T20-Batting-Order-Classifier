import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, precision_score, f1_score, classification_report

# Import the "Ensemble 7" Models
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier, 
    AdaBoostClassifier, 
    GradientBoostingClassifier, 
    StackingClassifier
)
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression

# --- 1. LOAD DATA ---
print("📂 Loading raw dataset...")
df = pd.read_csv("ready_for_training.csv").fillna(0)

# --- 2. FIX THE LABEL MISMATCH ---
print("⚙️ Aligning Labels with Career Stats...")

# We DROP the 15-match scraped columns because they confuse the career stats
cols_to_drop = [
    'Name', 
    'Calculated_Role', 
    'Calculated_Role_Numeric', 
    'Mean Batting Position', 
    'y_target' # We separate this below
]
existing_cols = [col for col in cols_to_drop if col in df.columns]

# X = All career batting stats
X = df.drop(columns=existing_cols)

# y = The Career Labels generated originally (1=Top, 2=Mid, etc.)
# XGBoost requires labels to start at 0, so we use LabelEncoder
encoder = LabelEncoder()
y = encoder.fit_transform(df['y_target']) 

# --- 3. TRAIN-TEST SPLIT & SCALING ---
print("🔀 Splitting and Scaling data...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# We must scale the data for the SVM to work properly
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# --- 4. ASSEMBLE "MODEL 7" FROM THE PAPER ---
print("🧠 Assembling the Stacking Ensemble Model (May take 10-20 seconds)...")

base_models = [
    ('svm', SVC(kernel='rbf', probability=True, random_state=42)),
    ('dt', DecisionTreeClassifier(random_state=42)),
    ('rf', RandomForestClassifier(n_estimators=100, random_state=42)),
    ('ada', AdaBoostClassifier(n_estimators=50, algorithm='SAMME', random_state=42)),
    ('gb', GradientBoostingClassifier(n_estimators=100, random_state=42)),
    ('xgb', XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', random_state=42))
]

# The Meta-Learner Boss
meta_learner = LogisticRegression(max_iter=1000)

ensemble_model = StackingClassifier(
    estimators=base_models, 
    final_estimator=meta_learner,
    cv=5 
)

# --- 5. TRAIN & PREDICT ---
print("🔥 Training the Final Ensemble Model...")
ensemble_model.fit(X_train_scaled, y_train)

print("🔮 Making predictions...")
y_pred = ensemble_model.predict(X_test_scaled)

# --- 6. EVALUATE ---
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

print("\n" + "="*50)
print("🏆 FINAL 'CAREER' ENSEMBLE EVALUATION METRICS")
print("="*50)
print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")
print("="*50)

print("\nDetailed Breakdown:")
# Because we used LabelEncoder, 0=Top, 1=Mid, 2=Low, 3=Tailender (approx)
target_names = ['Top Order', 'Middle Order', 'Lower Order', 'Tailender']
print(classification_report(y_test, y_pred, target_names=target_names, zero_division=0))

import joblib

# 1. Save the trained ensemble model
model_filename = "cricket_ensemble_model.pkl"
joblib.dump(ensemble_model, model_filename)

# 2. Save the scaler (Crucial!)
# We MUST save the scaler so future raw inputs can be scaled the exact same way
scaler_filename = "cricket_scaler.pkl"
joblib.dump(scaler, scaler_filename)

print("\n" + "="*50)
print(f"💾 SUCCESS! Model saved as: {model_filename}")
print(f"⚖️ SUCCESS! Scaler saved as: {scaler_filename}")
print("="*50)
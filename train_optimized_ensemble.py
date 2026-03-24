import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, precision_score, f1_score, classification_report

# Import the models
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
print("📂 Loading dataset...")
# We load the raw unscaled data so we can do math on it first
df = pd.read_csv("ready_for_training.csv").fillna(0)

# --- 2. ADVANCED FEATURE ENGINEERING (The Secret to 90%+) ---
print("⚙️ Engineering advanced 'Per Inning' features...")

# Avoid dividing by zero
df['Innings Played'] = df['Innings Played'].replace(0, 1)
df['Total Runs'] = df['Total Runs'].replace(0, 1)

# Create powerful rate-based features
df['Runs_Per_Inning'] = df['Total Runs'] / df['Innings Played']
df['Balls_Per_Inning'] = df['Balls Faced'] / df['Innings Played']
df['Boundary_Percentage'] = ((df['Fours'] * 4) + (df['Sixes'] * 6)) / df['Total Runs']

# --- 3. REMOVE NOISY FEATURES ---
# We drop the absolute totals that confuse the model
cols_to_drop = [
    'Name', 'Calculated_Role', 'y_target', 'Mean Batting Position', 'Calculated_Role_Numeric',
    'Matches Played', 'Innings Played', 'Total Runs', 'Balls Faced', 'Fours', 'Sixes', 'Highest Score (HS)'
]
existing_cols = [col for col in cols_to_drop if col in df.columns]
X = df.drop(columns=existing_cols)

# Look at our new, highly optimized features!
print(f"📊 Final Features being used: {X.columns.tolist()}")

# Encode Target
encoder = LabelEncoder()
y = encoder.fit_transform(df['Calculated_Role_Numeric'])

# --- 4. TRAIN-TEST SPLIT & SCALING ---
print("🔀 Splitting and Scaling data...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# --- 5. BUILD THE TUNED ENSEMBLE ---
print("🧠 Assembling the Tuned Stacking Ensemble...")

# We apply "Hyperparameter Tuning" here. We restrict the depth of trees 
# so they don't memorize the training data (preventing overfitting).
base_models = [
    ('svm', SVC(kernel='rbf', C=1.5, gamma='scale', probability=True, random_state=42)),
    ('dt', DecisionTreeClassifier(max_depth=5, random_state=42)),
    ('rf', RandomForestClassifier(n_estimators=200, max_depth=6, class_weight='balanced', random_state=42)),
    ('ada', AdaBoostClassifier(n_estimators=100, algorithm='SAMME', random_state=42)),
    ('gb', GradientBoostingClassifier(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=42)),
    ('xgb', XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', max_depth=4, learning_rate=0.05, random_state=42))
]

meta_learner = LogisticRegression(max_iter=2000, class_weight='balanced')

ensemble_model = StackingClassifier(
    estimators=base_models, 
    final_estimator=meta_learner,
    cv=5 
)

# --- 6. TRAIN & PREDICT ---
print("🔥 Training the Optimized Ensemble Model...")
ensemble_model.fit(X_train_scaled, y_train)

print("🔮 Making final predictions...")
y_pred = ensemble_model.predict(X_test_scaled)

# --- 7. EVALUATE ---
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

print("\n" + "="*50)
print("🚀 OPTIMIZED ENSEMBLE EVALUATION METRICS")
print("="*50)
print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")
print("="*50)

print("\nDetailed Breakdown:")
target_names = ['Top Order', 'Middle Order', 'Lower Order', 'Tailender']
print(classification_report(y_test, y_pred, target_names=target_names, zero_division=0))
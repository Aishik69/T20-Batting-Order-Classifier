import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, f1_score, classification_report

# Import the "All-Star Team" of models (Same as Ensemble Model 7)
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

# --- 1. LOAD THE SCALED DATA ---
print("📂 Loading scaled dataset...")
# We use the scaled data because SVM is in our ensemble team!
df = pd.read_csv("scaled_for_svm.csv").fillna(0)

# --- 2. PREPARE FEATURES & TARGET ---
cols_to_drop = ['Name', 'Calculated_Role', 'y_target', 'Mean Batting Position', 'Calculated_Role_Numeric']
existing_cols = [col for col in cols_to_drop if col in df.columns]
X = df.drop(columns=existing_cols)

# XGBoost is very strict: it requires labels to be 0, 1, 2, 3 (Not 1, 2, 3, 4)
# LabelEncoder safely shifts our labels to start at 0
encoder = LabelEncoder()
y = encoder.fit_transform(df['Calculated_Role_Numeric'])

# --- 3. TRAIN-TEST SPLIT ---
print("🔀 Splitting data (80% Train, 20% Test)...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# --- 4. BUILD "ENSEMBLE MODEL 7" ---
print("🧠 Assembling the Stacking Ensemble Model (This may take 10-20 seconds)...")

# These are the exact 6 models used in the paper's best performing Ensemble Model 7
base_models = [
    ('svm', SVC(kernel='rbf', probability=True, random_state=42)),
    ('dt', DecisionTreeClassifier(random_state=42)),
    ('rf', RandomForestClassifier(n_estimators=100, random_state=42)),
    ('ada', AdaBoostClassifier(n_estimators=50, random_state=42, algorithm='SAMME')),
    ('gb', GradientBoostingClassifier(n_estimators=100, random_state=42)),
    ('xgb', XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', random_state=42))
]

# The "Boss" model that looks at the 6 votes above and makes the final decision
meta_learner = LogisticRegression(max_iter=1000)

# Create the Stacking Classifier
ensemble_model = StackingClassifier(
    estimators=base_models, 
    final_estimator=meta_learner,
    cv=5 # Cross-validation prevents overfitting
)

# --- 5. TRAIN & PREDICT ---
print("🔥 Training the Ensemble Model...")
ensemble_model.fit(X_train, y_train)

print("🔮 Making final predictions...")
y_pred = ensemble_model.predict(X_test)

# --- 6. EVALUATE ---
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

print("\n" + "="*45)
print("🏆 ENSEMBLE MODEL 7 EVALUATION METRICS")
print("="*45)
print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")
print("="*45)

print("\nDetailed Breakdown:")
# Our original labels were 1=Top, 2=Mid, 3=Low, 4=Tail
target_names = ['Top Order', 'Middle Order', 'Lower Order', 'Tailender']
print(classification_report(y_test, y_pred, target_names=target_names, zero_division=0))
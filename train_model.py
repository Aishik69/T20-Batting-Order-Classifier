import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, f1_score

# --- 1. LOAD THE DATA ---
print("📂 Loading dataset...")
df = pd.read_csv("ready_for_training.csv")

# Fill any stray missing values with 0 to prevent errors
df = df.fillna(0)

# --- 2. PREPARE FEATURES (X) AND TARGET (y) ---
# We must drop columns that aren't stats.
# CRITICAL: We MUST drop 'Mean Batting Position' because that is what we used
# to calculate the role. Leaving it in would be "cheating" (Data Leakage).
cols_to_drop = [
    'Name',
    'Calculated_Role',
    'y_target',
    'Mean Batting Position',
    'Calculated_Role_Numeric'
]

# Only drop the ones that actually exist in the file
existing_cols_to_drop = [col for col in cols_to_drop if col in df.columns]

# X contains our input features (Runs, Strike Rate, Average, etc.)
X = df.drop(columns=existing_cols_to_drop)

# y contains our target labels (1=Top, 2=Mid, 3=Low, 4=Tail)
y = df['Calculated_Role_Numeric']

# --- 3. TRAIN-TEST SPLIT (80-20) ---
print("🔀 Splitting data into 80% Training and 20% Testing...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# --- 4. TRAIN THE RANDOM FOREST MODEL ---
print("🌲 Training the Random Forest Classifier...")
# n_estimators=100 means we are building 100 decision trees
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

# --- 5. MAKE PREDICTIONS ON TEST DATA ---
print("🔮 Making predictions on the unseen test data...")
y_pred = rf_model.predict(X_test)

# --- 6. EVALUATE THE MODEL ---
# We use average='weighted' because this is a multi-class problem (4 classes)
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

print("\n" + "="*30)
print(f"🎯 MODEL EVALUATION METRICS")
print("="*30)
print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")
print("="*30)
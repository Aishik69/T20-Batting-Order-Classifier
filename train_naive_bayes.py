import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, precision_score, f1_score, classification_report

# --- 1. LOAD THE DATA ---
print("📂 Loading dataset...")
# We can use the unscaled data for Naive Bayes, as scaling doesn't change its probability distribution shape
df = pd.read_csv("ready_for_training.csv").fillna(0)

# --- 2. PREPARE FEATURES (X) AND TARGET (y) ---
cols_to_drop = [
    'Name',
    'Calculated_Role',
    'y_target',
    'Mean Batting Position',
    'Calculated_Role_Numeric'
]
existing_cols = [col for col in cols_to_drop if col in df.columns]
X = df.drop(columns=existing_cols)
y = df['Calculated_Role_Numeric']

# --- 3. TRAIN-TEST SPLIT (80-20) ---
print("🔀 Splitting data into 80% Training and 20% Testing...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# --- 4. TRAIN THE NAÏVE BAYES MODEL ---
print("🧠 Training the Gaussian Naïve Bayes Classifier...")
nb_model = GaussianNB()
nb_model.fit(X_train, y_train)

# --- 5. MAKE PREDICTIONS ---
print("🔮 Making predictions on the test data...")
y_pred = nb_model.predict(X_test)

# --- 6. EVALUATE THE MODEL ---
accuracy = accuracy_score(y_test, y_pred)
precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

print("\n" + "="*40)
print("📊 NAÏVE BAYES EVALUATION METRICS")
print("="*40)
print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")
print("="*40)

# Show detailed breakdown
print("\nDetailed Breakdown:")
target_names = ['Top Order', 'Middle Order', 'Lower Order', 'Tailender']
# y_test contains 1, 2, 3, 4. We map them to the names for the report.
print(classification_report(y_test, y_pred, target_names=target_names, zero_division=0))
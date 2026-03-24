import pandas as pd
from sklearn.preprocessing import StandardScaler

# --- 1. CONFIGURATION ---
input_file = "ready_for_training.csv"
output_file = "scaled_for_svm.csv"

# --- 2. LOAD DATA ---
print(f"📂 Loading '{input_file}'...")
try:
    df = pd.read_csv(input_file).fillna(0)
except FileNotFoundError:
    print(f"❌ Error: '{input_file}' not found.")
    exit()

# --- 3. SEPARATE FEATURES TO SCALE ---
# We ONLY want to scale the heavy mathematical numbers.
# We DO NOT scale Names, Labels, or 0/1 (Yes/No) columns.
cols_to_scale = [
    'Matches Played', 'Innings Played', 'Total Runs', 
    'Highest Score (HS)', 'Strike Rate', 'Average', 
    'Balls Faced', 'Not-outs', 'Fours', 'Sixes'
]

# Create our scaler tool
scaler = StandardScaler()

# --- 4. APPLY SCALING ---
print("⚖️ Applying StandardScaler to numerical stats...")
# This transforms the heavy numbers into standardized values (mostly between -3 and +3)
df[cols_to_scale] = scaler.fit_transform(df[cols_to_scale])

# --- 5. SAVE THE NEW DATASET ---
try:
    df.to_csv(output_file, index=False)
    print("✅ Success! Features have been scaled.")
    print(f"💾 Saved strictly scaled dataset as: '{output_file}'")
    
    # Show a quick "Before & After" peek of the Average column to prove it worked
    print("\n🔍 Example of the new scaled values (Notice they are small decimals now!):")
    print(df[['Name', 'Average', 'Total Runs', 'Calculated_Role']].head())

except PermissionError:
    print(f"❌ Error: Could not save '{output_file}'. Is it open in Excel?")
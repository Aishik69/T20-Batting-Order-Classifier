import pandas as pd

# --- CONFIGURATION ---
input_file = "labled_cleaned_final.csv"
output_file = "ready_for_training.csv"

# --- 1. LOAD DATA ---
print(f"📂 Loading {input_file}...")
try:
    df = pd.read_csv(input_file)
except FileNotFoundError:
    print(f"❌ Error: '{input_file}' not found.")
    exit()

# --- 2. ONE-HOT ENCODING (All-round Ability) ---
# This converts 'All-round Ability' into two columns: 
# 'All-round Ability_No' (0 or 1) and 'All-round Ability_Yes' (0 or 1)
print("⚙️ Applying One-Hot Encoding to 'All-round Ability'...")
df = pd.get_dummies(df, columns=['All-round Ability'], prefix='All-round Ability')

# --- 3. MAP ROLES TO NUMBERS (Calculated_Role) ---
print("🔢 Converting 'Calculated_Role' to numeric labels...")

role_mapping = {
    "Top Order": 1,
    "Middle Order": 2,
    "Lower Order": 3,
    "Tailender": 4
}

# Apply the mapping
df['Calculated_Role_Numeric'] = df['Calculated_Role'].map(role_mapping)

# Option: Drop the original text column if you only want numbers
# df = df.drop(columns=['Calculated_Role'])

# --- 4. SAVE ---
try:
    df.to_csv(output_file, index=False)
    print(f"✅ Success! Data encoded and saved.")
    print(f"💾 Final File: {output_file}")
    
    # Show a preview
    print("\nPreview of new columns:")
    print(df[['Name', 'All-round Ability_Yes', 'Calculated_Role', 'Calculated_Role_Numeric']].head())

except PermissionError:
    print(f"❌ Error: Could not save '{output_file}'. Is it open?")
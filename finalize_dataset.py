import pandas as pd
import os

# --- CONFIGURATION ---
input_file = "labeled_data_cleaned.csv"
output_file = "labled_cleaned_final.csv"

# --- 1. LOAD DATA ---
print(f"📂 Loading {input_file}...")
try:
    df = pd.read_csv(input_file)
except FileNotFoundError:
    print(f"❌ Error: '{input_file}' not found. Make sure it is in the same folder.")
    exit()

# --- 2. IDENTIFY COLUMNS TO DROP ---
# Exact names based on your file
cols_to_drop = [
    "Ducks (0 runs)", 
    "Cluster_Label", 
    "Batting Order Label"
]

# --- 3. DROP COLUMNS ---
print("✂️ Removing columns...")
# 'errors=ignore' prevents crashing if a column is already gone
df_final = df.drop(columns=cols_to_drop, errors='ignore')

# --- 4. SAVE FINAL FILE ---
try:
    df_final.to_csv(output_file, index=False)
    print(f"✅ Success! Columns removed.")
    print(f"💾 Saved FINAL dataset as: {output_file}")
except PermissionError:
    print(f"❌ Error: Could not save '{output_file}'. Is it open in Excel?")

# Verify the final columns
print("\nFinal Columns:")
print(df_final.columns.tolist())
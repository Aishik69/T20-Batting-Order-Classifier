import pandas as pd
import os

# --- CONFIGURATION ---
input_file = "labeled_data_with_mean_pos.csv"
output_file = "labeled_data_cleaned.csv"  # We'll save it as a new file to be safe

# --- 1. LOAD DATA ---
print(f"📂 Loading {input_file}...")
try:
    df = pd.read_csv(input_file)
except FileNotFoundError:
    print(f"❌ Error: '{input_file}' not found. Make sure it is in the same folder.")
    exit()

# --- 2. IDENTIFY COLUMNS TO DROP ---
# Based on your file's actual headers:
cols_to_drop = [
    "Centuries (100s)",      # Corresponds to "Centuries"
    "Half-centuries (50s)",  # Corresponds to "Half-Centuries"
    "Bowling Ability"        # Exact match
]

# --- 3. DROP COLUMNS ---
print("✂️ Removing columns...")
# 'errors=ignore' ensures the script doesn't crash if a column is already missing
df_cleaned = df.drop(columns=cols_to_drop, errors='ignore')

# --- 4. SAVE ---
try:
    df_cleaned.to_csv(output_file, index=False)
    print(f"✅ Success! Columns removed.")
    print(f"💾 Saved clean file as: {output_file}")
    
    # Optional: Overwrite the original file if you prefer
    # df_cleaned.to_csv(input_file, index=False)
    # print(f"💾 Overwritten original file: {input_file}")

except PermissionError:
    print(f"❌ Error: Could not save '{output_file}'. Is the file open in Excel? Close it and try again.")

# Print the remaining columns to verify
print("\nRemaining Columns:")
print(df_cleaned.columns.tolist())
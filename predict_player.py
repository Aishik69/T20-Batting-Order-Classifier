import pandas as pd
import joblib

# --- 1. LOAD THE SAVED AI BRAIN ---
print("🧠 Loading the 96% accurate Ensemble Model...")
try:
    model = joblib.load("cricket_ensemble_model.pkl")
    scaler = joblib.load("cricket_scaler.pkl")
except FileNotFoundError:
    print("❌ Error: Could not find the .pkl files. Make sure you ran the save script!")
    exit()

# --- 2. DEFINE EXPECTED FEATURES ---
# The model needs the exact same columns, in the exact same order as training
expected_columns = [
    'Matches Played', 'Innings Played', 'Total Runs', 'Highest Score (HS)', 
    'Strike Rate', 'Average', 'Balls Faced', 'Not-outs', 'Fours', 'Sixes', 
    'All-round Ability_No', 'All-round Ability_Yes'
]

def predict_batting_role(player_name, stats_dict):
    print(f"\n📊 Analyzing stats for: {player_name}...")

    # Convert the single dictionary into a Pandas DataFrame
    df_input = pd.DataFrame([stats_dict])

    # Ensure the columns are in the perfect order
    df_input = df_input[expected_columns]

    # --- 3. SCALE THE INPUT ---
    # We must translate these raw numbers into the scaled decimals the model understands
    scaled_input = scaler.transform(df_input)

    # --- 4. MAKE PREDICTION ---
    # predict() gives us the class number (0, 1, 2, or 3)
    prediction_num = model.predict(scaled_input)[0]
    
    # predict_proba() gives us the confidence percentage for all 4 classes
    probabilities = model.predict_proba(scaled_input)[0]

    # Map the numbers back to readable text
    role_map = {
        0: "Top Order (1-3)",
        1: "Middle Order (4-6)",
        2: "Lower Order (7-9)",
        3: "Tailender (10-11)"
    }

    predicted_role = role_map[prediction_num]
    confidence = probabilities[prediction_num] * 100

    # --- 5. DISPLAY RESULTS ---
    print("="*40)
    print(f"🏏 PREDICTED ROLE: {predicted_role}")
    print(f"🎯 CONFIDENCE:     {confidence:.2f}%")
    print("="*40)


# ==========================================
# 🏏 TEST YOUR MODEL HERE
# ==========================================

# Example 1: A hypothetical aggressive opener
player_1_stats = {
    'Matches Played': 45,
    'Innings Played': 43,
    'Total Runs': 1350,
    'Highest Score (HS)': 105,
    'Strike Rate': 152.5,
    'Average': 33.7,
    'Balls Faced': 885,
    'Not-outs': 3,
    'Fours': 140,
    'Sixes': 65,
    'All-round Ability_No': 1,  # 1 means True (They are NOT an all-rounder)
    'All-round Ability_Yes': 0  # 0 means False
}

# Example 2: A hypothetical bowling all-rounder (Lower Order)
player_2_stats = {
    'Matches Played': 60,
    'Innings Played': 35,
    'Total Runs': 420,
    'Highest Score (HS)': 45,
    'Strike Rate': 125.0,
    'Average': 16.5,
    'Balls Faced': 336,
    'Not-outs': 12,
    'Fours': 30,
    'Sixes': 15,
    'All-round Ability_No': 0,  # 0 means False
    'All-round Ability_Yes': 1  # 1 means True (They ARE an all-rounder)
}

# Run the predictions
predict_batting_role("Hypothetical Power Hitter", player_1_stats)
predict_batting_role("Hypothetical Bowling All-Rounder", player_2_stats)
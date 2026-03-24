from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
import re

# --- CONFIGURATION ---
input_csv = "labeled_t20_data.csv"
output_granular_csv = "player_granular_history.csv" # The 15-match breakdown
output_final_csv = "labeled_data_with_mean_pos.csv" # The main file with new labels

# --- CONNECT TO CHROME ---
print("🚀 Connecting to Chrome...")
try:
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    print("✅ Connected!")
except Exception as e:
    print(f"❌ Error: {e}\nDid you run the 'chrome.exe ...' command?")
    exit()

# --- FUNCTIONS ---

def get_player_id_and_url(player_name):
    """Searches Google/Cricinfo to find the unique Player ID."""
    try:
        # Search Google specifically for the Cricinfo profile
        query = f"site:espncricinfo.com/cricketers/ {player_name}"
        driver.get("https://www.google.com")
        
        search_box = driver.find_element(By.NAME, "q")
        search_box.clear()
        search_box.send_keys(query)
        search_box.send_keys(Keys.RETURN)
        time.sleep(2) # Wait for results

        # Find first link containing 'cricketers'
        links = driver.find_elements(By.CSS_SELECTOR, "a")
        for link in links:
            href = link.get_attribute("href")
            if href and "espncricinfo.com/cricketers/" in href:
                # Extract ID from URL (e.g., .../virat-kohli-253802)
                # The ID is the numbers at the end
                match = re.search(r'-(\d+)$', href)
                if match:
                    player_id = match.group(1)
                    return player_id, href
        return None, None
    except:
        return None, None

def scrape_last_15_innings(player_id, player_name):
    """Visits the Statsguru Innings page and grabs the last 15 rows."""
    # Statsguru URL for T20I Innings (Class 3), Batting, Chronological Order
    url = f"https://stats.espncricinfo.com/ci/engine/player/{player_id}.html?class=3;template=results;type=batting;view=innings"
    
    driver.get(url)
    time.sleep(2) # Fast wait
    
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    
    # Find the main data table
    tables = soup.find_all('table', class_='engineTable')
    stats_table = None
    
    # The correct table usually has 'Runs' and 'Mins' in headers
    for table in tables:
        if 'Runs' in table.text and 'Pos' in table.text and 'Opposition' in table.text:
            stats_table = table
            break
            
    if not stats_table:
        return []

    # Extract rows
    rows = stats_table.find_all('tr')
    innings_data = []
    
    # Iterate backwards (most recent matches are usually at bottom/top depending on sort)
    # Statsguru default: Oldest first. So we take the LAST 15 rows.
    # Note: Rows often contain headers, so filter carefully.
    
    valid_rows = []
    for row in rows:
        cols = row.find_all('td')
        # specific check for data row (length usually > 10) and not 'DNB' if possible
        if len(cols) > 10 and cols[0].text.strip().isdigit(): # First col is usually 'Runs' or 'Inns' check
            # Check if 'Pos' column (usually index 6 or 7) is a number
            # Columns: Runs, Mins, BF, 4s, 6s, SR, Pos, Dismissal, Inns, Opp, Ground, Date
            # Pos is index 6
            pos = cols[6].text.strip()
            opp = cols[9].text.strip() # Opposition usually index 9 ("v India")
            date = cols[11].text.strip()
            
            if pos.isdigit():
                valid_rows.append({
                    "Player": player_name,
                    "Match Date": date,
                    "Batting Position": int(pos),
                    "Opponent": opp
                })

    # Get LAST 15 (Most Recent)
    recent_15 = valid_rows[-15:]
    
    # Reverse them so newest is first in your file (optional)
    recent_15.reverse()
    
    return recent_15

# --- MAIN LOGIC ---

# 1. Load your existing data
print(f"📂 Loading {input_csv}...")
try:
    df_main = pd.read_csv(input_csv)
except:
    print("❌ CSV not found. Make sure 'labeled_t20_data.csv' is in the folder.")
    exit()

all_granular_data = []
mean_positions = []

print(f"🎯 Processing {len(df_main)} players. This may take ~20-30 mins.")

for index, row in df_main.iterrows():
    name = row['Name']
    print(f"\n[{index+1}/{len(df_main)}] Processing: {name}...")
    
    # A. Get ID
    pid, url = get_player_id_and_url(name)
    
    if not pid:
        print("   ⚠️ Could not find Player ID. Skipping.")
        mean_positions.append(None)
        continue
        
    print(f"   🔹 ID Found: {pid}")
    
    # B. Get History
    history = scrape_last_15_innings(pid, name)
    
    if history:
        # Calculate Mean
        positions = [x['Batting Position'] for x in history]
        avg_pos = sum(positions) / len(positions)
        mean_positions.append(avg_pos)
        
        # Add to granular list
        all_granular_data.extend(history)
        print(f"   ✅ Scraped {len(history)} matches. Mean Pos: {avg_pos:.2f}")
    else:
        print("   ⚠️ No batting innings found (Tailender/Newbie).")
        mean_positions.append(None) # Can assume tailender later

# --- SAVE RESULTS ---

# 1. Save Granular Data (The 15 rows per player file)
df_granular = pd.DataFrame(all_granular_data)
df_granular.to_csv(output_granular_csv, index=False)
print(f"\n✅ Granular history saved to: {output_granular_csv}")

# 2. Update Main Data with Mean Position
df_main['Mean Batting Position'] = mean_positions

# Auto-Label based on Mean Position (Better Accuracy!)
def get_label_from_mean(pos):
    if pd.isna(pos): return "Tailender" # Assumption: No innings = Bowler
    if pos <= 3.5: return "Top Order"
    if pos <= 6.5: return "Middle Order"
    if pos <= 9.0: return "Lower Order"
    return "Tailender"

df_main['Calculated_Role'] = df_main['Mean Batting Position'].apply(get_label_from_mean)

df_main.to_csv(output_final_csv, index=False)
print(f"✅ Updated main dataset saved to: {output_final_csv}")
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
import re
import sys

# --- TARGET PLAYERS ---
target_players = [
    "Rohit Sharma",
    "Virat Kohli",
    "Suryakumar Yadav",
    "Hardik Pandya",
    "Rishabh Pant",
    "Jasprit Bumrah"
]

# --- FILES ---
main_csv_file = "labeled_data_with_mean_pos.csv"
granular_csv_file = "player_granular_history.csv"

# --- CONNECT TO CHROME ---
print("🚀 Connecting to Chrome...")
try:
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    print("✅ Connected!")
except Exception as e:
    print(f"❌ Error: {e}\nDid you run the 'chrome.exe ...' command?")
    sys.exit()

# --- FUNCTIONS ---

def get_player_id_and_url(player_name):
    """Robust search for Player ID using Google."""
    try:
        # Search Google
        query = f"site:espncricinfo.com/cricketers {player_name}"
        driver.get("https://www.google.com")
        
        # Simple wait for search box
        time.sleep(1)
        try:
            search_box = driver.find_element(By.NAME, "q")
            search_box.clear()
            search_box.send_keys(query)
            search_box.send_keys(Keys.RETURN)
        except:
            # Fallback for different Google layouts
            search_box = driver.find_element(By.CSS_SELECTOR, "textarea[name='q']")
            search_box.clear()
            search_box.send_keys(query)
            search_box.send_keys(Keys.RETURN)
            
        time.sleep(2)

        # Parse results with BS4 (More robust than Selenium selectors)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Look for ANY link containing 'espncricinfo.com/cricketers/'
        links = soup.find_all('a', href=True)
        
        for link in links:
            href = link['href']
            # Match strictly the profile structure
            if "espncricinfo.com/cricketers/" in href and not "google" in href:
                # Extract ID (digits at end of slug)
                match = re.search(r'-(\d+)$', href)
                if match:
                    return match.group(1), href
                    
        return None, None
    except Exception as e:
        print(f"   ⚠️ Search Error for {player_name}: {e}")
        return None, None

def scrape_last_15_innings(player_id, player_name):
    """Visits Statsguru and grabs the last 15 innings."""
    url = f"https://stats.espncricinfo.com/ci/engine/player/{player_id}.html?class=3;template=results;type=batting;view=innings"
    driver.get(url)
    time.sleep(2)
    
    soup = BeautifulSoup(driver.page_source, 'html.parser')
    tables = soup.find_all('table', class_='engineTable')
    
    stats_table = None
    for table in tables:
        # Tighter check for the correct table
        if 'Runs' in table.text and 'Pos' in table.text and 'Opposition' in table.text:
            stats_table = table
            break
            
    if not stats_table:
        return []

    rows = stats_table.find_all('tr')
    valid_rows = []
    
    for row in rows:
        cols = row.find_all('td')
        # Check for valid data row
        if len(cols) > 10 and cols[0].text.strip().isdigit(): 
            # Col 6 is usually Position (Pos)
            pos = cols[6].text.strip()
            opp = cols[9].text.strip()
            date = cols[11].text.strip()
            
            if pos.isdigit():
                valid_rows.append({
                    "Player": player_name,
                    "Match Date": date,
                    "Batting Position": int(pos),
                    "Opponent": opp
                })

    # Return LAST 15 (Most Recent)
    return valid_rows[-15:][::-1]

def get_label_from_mean(pos):
    """Classifies player based on mean position."""
    if pd.isna(pos): return "Tailender"
    if pos <= 3.5: return "Top Order"
    if pos <= 6.5: return "Middle Order"
    if pos <= 9.0: return "Lower Order"
    return "Tailender"

# --- MAIN LOGIC ---

# 1. Load Main CSV
print(f"📂 Loading {main_csv_file}...")
try:
    df_main = pd.read_csv(main_csv_file)
except FileNotFoundError:
    print(f"❌ {main_csv_file} not found! Please ensure it is in the folder.")
    sys.exit()

new_granular_data = []

print(f"🎯 Processing {len(target_players)} specific players...")

for player in target_players:
    print(f"\nProcessing: {player}...")
    
    # 1. Update Main CSV Check
    if player not in df_main['Name'].values:
        print(f"   ⚠️ Name mismatch! '{player}' not found in main CSV. Skipping update.")
        continue

    # 2. Get ID
    pid, url = get_player_id_and_url(player)
    if not pid:
        # Fallback: Hardcoded IDs for these specific stars if search fails
        # This guarantees it works for these 6 even if Google blocks automation
        manual_ids = {
            "Rohit Sharma": "34102",
            "Virat Kohli": "253802",
            "Suryakumar Yadav": "446507",
            "Hardik Pandya": "625371",
            "Rishabh Pant": "931581",
            "Jasprit Bumrah": "625383"
        }
        if player in manual_ids:
            pid = manual_ids[player]
            print(f"   🔹 Used Backup ID: {pid}")
        else:
            print("   ❌ Could not find ID. Skipping.")
            continue
    else:
        print(f"   🔹 Found ID: {pid}")

    # 3. Scrape History
    history = scrape_last_15_innings(pid, player)
    
    if history:
        # Calculate Mean
        positions = [x['Batting Position'] for x in history]
        avg_pos = sum(positions) / len(positions)
        role = get_label_from_mean(avg_pos)
        
        print(f"   ✅ Scraped {len(history)} matches.")
        print(f"   📊 Mean Pos: {avg_pos:.2f} -> {role}")

        # Update Main Data Frame
        mask = df_main['Name'] == player
        df_main.loc[mask, 'Mean Batting Position'] = avg_pos
        df_main.loc[mask, 'Calculated_Role'] = role

        # Add to Granular List
        new_granular_data.extend(history)
    else:
        print("   ⚠️ No batting innings found.")
        # Default to Tailender
        mask = df_main['Name'] == player
        df_main.loc[mask, 'Mean Batting Position'] = 11.0
        df_main.loc[mask, 'Calculated_Role'] = "Tailender"

# --- SAVING ---

# 1. Update Main File
df_main.to_csv(main_csv_file, index=False)
print(f"\n✅ Updated {main_csv_file} with new labels.")

# 2. Append to Granular File
if new_granular_data:
    df_new_gran = pd.DataFrame(new_granular_data)
    
    # Check if file exists to determine header
    header_needed = not os.path.exists(granular_csv_file)
    
    df_new_gran.to_csv(granular_csv_file, mode='a', header=header_needed, index=False)
    print(f"✅ Appended {len(new_granular_data)} rows to {granular_csv_file}")
else:
    print("⚠️ No granular data collected to append.")

print("\n🎉 Done!")
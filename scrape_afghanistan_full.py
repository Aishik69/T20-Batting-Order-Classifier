from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
import sys

# --- DATASET: Afghanistan Active T20 Players (25+ Players) ---
afghanistan_players = [
    # -- T20 World Cup 2024 Squad --
    "https://www.espncricinfo.com/cricketers/rashid-khan-793463",          # Captain
    "https://www.espncricinfo.com/cricketers/rahmanullah-gurbaz-979788",    # WK / Opener
    "https://www.espncricinfo.com/cricketers/ibrahim-zadran-935341",
    "https://www.espncricinfo.com/cricketers/azmatullah-omarzai-935825",
    "https://www.espncricinfo.com/cricketers/najibullah-zadran-524049",
    "https://www.espncricinfo.com/cricketers/mohammad-nabi-25913",
    "https://www.espncricinfo.com/cricketers/gulbadin-naib-352048",
    "https://www.espncricinfo.com/cricketers/karim-janat-524037",
    "https://www.espncricinfo.com/cricketers/nangeyalia-kharote-1286699",
    "https://www.espncricinfo.com/cricketers/mujeeb-ur-rahman-974109",
    "https://www.espncricinfo.com/cricketers/noor-ahmad-1173772",
    "https://www.espncricinfo.com/cricketers/naveen-ul-haq-793447",
    "https://www.espncricinfo.com/cricketers/fazalhaq-farooqi-974175",
    "https://www.espncricinfo.com/cricketers/fareed-ahmad-572777",
    "https://www.espncricinfo.com/cricketers/mohammad-ishaq-1173769",
    
    # -- Reserves & Recent Active Players --
    "https://www.espncricinfo.com/cricketers/sediqullah-atal-1173768",
    "https://www.espncricinfo.com/cricketers/hazratullah-zazai-793457",
    "https://www.espncricinfo.com/cricketers/mohammad-saleem-1161203",
    "https://www.espncricinfo.com/cricketers/qais-ahmad-914171",
    "https://www.espncricinfo.com/cricketers/hashmatullah-shahidi-440970",
    "https://www.espncricinfo.com/cricketers/darwish-rasooli-793461",
    "https://www.espncricinfo.com/cricketers/usman-ghani-668041",
    "https://www.espncricinfo.com/cricketers/sharafuddin-ashraf-793469",
    "https://www.espncricinfo.com/cricketers/zahir-khan-712219",
    "https://www.espncricinfo.com/cricketers/nijat-masood-974179",
    "https://www.espncricinfo.com/cricketers/ikram-alikhil-935325",
    "https://www.espncricinfo.com/cricketers/wafadar-momand-974177",
    "https://www.espncricinfo.com/cricketers/ijaz-ahmadzai-1286697"
]

teams = { "Afghanistan": afghanistan_players }
target_file = "india_t20_stats.csv"

# --- CONNECT TO CHROME ---
print("🚀 Connecting to your OPEN Chrome window on port 9222...")
try:
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    print("✅ Connected successfully!")
except Exception as e:
    print(f"❌ Connection Failed: {e}\nDid you run the 'chrome.exe ...' command?")
    sys.exit()

def scrape_player(url):
    try:
        driver.get(url)
        # --- WAIT 3 SECONDS AS REQUESTED ---
        print("   ⏳ Waiting 3s for load...")
        time.sleep(3)
        
        # --- 1. ACCESS DENIED CHECK ---
        if "Access Denied" in driver.title or "403" in driver.title:
            print("\n🛑 BLOCKED! Please fix in Chrome manually.")
            input("👉 Press ENTER here once the profile is visible...")
        
        # --- 2. NAME CHECK ---
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        name_tag = soup.find('h1')
        if not name_tag:
            print("   ⚠️ Name (H1) not found. Page didn't load correctly.")
            return None
        name = name_tag.text.strip()

        # --- 3. ROLE ---
        player_role = "Unknown"
        role_div = soup.find('div', string="Playing Role")
        if role_div:
            player_role = role_div.find_next_sibling('div').text.strip()
        else:
            for p in soup.find_all('p'):
                if "batter" in p.text.lower() or "bowler" in p.text.lower():
                    player_role = p.text.strip()
                    break

        # --- 4. STATS INIT ---
        stats = {
            "Name": name, "Matches Played": 0, "Innings Played": 0, "Total Runs": 0,
            "Highest Score (HS)": 0, "Average": 0.0, "Balls Faced": 0, "Strike Rate": 0.0,
            "Not-outs": 0, "Fours": 0, "Sixes": 0, "Centuries (100s)": 0,
            "Half-centuries (50s)": 0, "Ducks (0 runs)": 0, "Bowling Ability": player_role,
            "All-round Ability": "Yes" if "allrounder" in str(player_role).lower() else "No"
        }

        # --- 5. TABLE PARSING ---
        try:
            tables = pd.read_html(driver.page_source)
        except Exception:
            return None

        for table in tables:
            # Look for 'Runs' and 'HS' columns to find batting table
            if 'Runs' in table.columns and 'HS' in table.columns:
                # Look for T20Is row
                t20_row = table[table.iloc[:, 0] == 'T20Is']
                
                if not t20_row.empty:
                    row = t20_row.iloc[0]
                    def get_val(col): return row.get(col, 0)

                    stats["Matches Played"] = get_val("Mat")
                    stats["Innings Played"] = get_val("Inns")
                    stats["Total Runs"] = get_val("Runs")
                    stats["Highest Score (HS)"] = str(get_val("HS")).replace('*', '')
                    stats["Average"] = get_val("Ave")
                    stats["Balls Faced"] = get_val("BF")
                    stats["Strike Rate"] = get_val("SR")
                    stats["Not-outs"] = get_val("NO")
                    stats["Fours"] = get_val("4s")
                    stats["Sixes"] = get_val("6s")
                    stats["Centuries (100s)"] = get_val("100")
                    stats["Half-centuries (50s)"] = get_val("50")
                    stats["Ducks (0 runs)"] = get_val("0")
                    return stats
        return stats

    except Exception as e:
        print(f"   ⚠️ Error: {e}")
        return None

# --- MAIN LOOP ---
for team_name, players in teams.items():
    print(f"\n--- Scraping Team: {team_name} ---")
    for i, url in enumerate(players):
        print(f"[{i+1}/{len(players)}] Visiting: {url}...")
        data = scrape_player(url)
        
        if data:
            print(f"   ✅ Collected: {data['Name']}")
            df = pd.DataFrame([data])
            df = df.replace('-', 0)
            cols = ["Name", "Matches Played", "Innings Played", "Total Runs", "Highest Score (HS)", "Strike Rate", "Average", "Balls Faced", "Not-outs", "Ducks (0 runs)", "Fours", "Sixes", "Centuries (100s)", "Half-centuries (50s)", "Bowling Ability", "All-round Ability"]
            df = df.reindex(columns=cols, fill_value=0)
            
            # Robust Save
            while True:
                try:
                    df.to_csv(target_file, mode='a', header=not os.path.exists(target_file), index=False)
                    break
                except PermissionError:
                    input("❌ File is open! Close CSV and press Enter...")

print("\n✅ Done! You can now close the special Chrome window.")
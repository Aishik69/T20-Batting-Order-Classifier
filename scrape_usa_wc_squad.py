import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os

# --- DATASET: Official USA T20 World Cup 2024 Squad (15 Players) ---
# Source: Official ICC Squad List for T20 World Cup 2024
usa_wc_players = [
    "https://www.espncricinfo.com/cricketers/monank-patel-1159636",       # Captain
    "https://www.espncricinfo.com/cricketers/aaron-jones-1159635",        # Vice-Captain
    "https://www.espncricinfo.com/cricketers/andries-gous-600371",
    "https://www.espncricinfo.com/cricketers/corey-anderson-277662",
    "https://www.espncricinfo.com/cricketers/ali-khan-926795",
    "https://www.espncricinfo.com/cricketers/harmeet-singh-422617",
    "https://www.espncricinfo.com/cricketers/jasdeep-singh-926797",
    "https://www.espncricinfo.com/cricketers/milind-kumar-447164",
    "https://www.espncricinfo.com/cricketers/nisarg-patel-230557",
    "https://www.espncricinfo.com/cricketers/nitish-kumar-431816",
    "https://www.espncricinfo.com/cricketers/nosthush-kenjige-1094770",
    "https://www.espncricinfo.com/cricketers/saurabh-netravalkar-536976",
    "https://www.espncricinfo.com/cricketers/shadley-van-schalkwyk-339234",
    "https://www.espncricinfo.com/cricketers/steven-taylor-348128",
    "https://www.espncricinfo.com/cricketers/shayan-jahangir-636359"
]

teams = {
    "USA": usa_wc_players
}

target_file = "india_t20_stats.csv"

# --- HELPER FUNCTIONS ---

def init_driver():
    """Starts a new Chrome instance."""
    try:
        options = uc.ChromeOptions()
        # options.add_argument('--headless') # Keep visible to avoid detection
        driver = uc.Chrome(options=options, version_main=142)
        return driver
    except Exception as e:
        print(f"❌ Critical Error initializing Chrome: {e}")
        return None

def scrape_player_data(url, current_driver):
    """Visits a player URL and extracts stats."""
    try:
        current_driver.get(url)
        # Increased wait time to 8-12 seconds to prevent "Access Denied"
        time.sleep(random.uniform(8, 12))
        
        soup = BeautifulSoup(current_driver.page_source, 'html.parser')

        # 1. NAME
        try: name = soup.find('h1').text.strip()
        except: return None # Failed load

        # 2. ROLE
        player_role = "Unknown"
        role_div = soup.find('div', string="Playing Role")
        if role_div:
            player_role = role_div.find_next_sibling('div').text.strip()
        else:
            for p in soup.find_all('p'):
                if "batter" in p.text.lower() or "bowler" in p.text.lower():
                    player_role = p.text.strip()
                    break

        # 3. STATS
        stats = {
            "Name": name, "Matches Played": 0, "Innings Played": 0, "Total Runs": 0,
            "Highest Score (HS)": 0, "Average": 0.0, "Balls Faced": 0, "Strike Rate": 0.0,
            "Not-outs": 0, "Fours": 0, "Sixes": 0, "Centuries (100s)": 0,
            "Half-centuries (50s)": 0, "Ducks (0 runs)": 0, "Bowling Ability": player_role,
            "All-round Ability": "Yes" if "allrounder" in str(player_role).lower() else "No"
        }

        tables = pd.read_html(current_driver.page_source)
        for table in tables:
            if 'Runs' in table.columns and 'HS' in table.columns:
                # Filter for T20Is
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
    except:
        return None

# --- MAIN EXECUTION ---

print("🚀 Starting USA World Cup Squad Scraper...")
driver = init_driver()

for team_name, players in teams.items():
    print(f"\n==========================================")
    print(f"   PROCESSING TEAM: {team_name} ({len(players)} players)")
    print(f"==========================================")

    for i, url in enumerate(players):
        max_retries = 3
        success = False
        
        for attempt in range(max_retries):
            try:
                print(f"   [{i+1}/{len(players)}] Visiting: {url}...")
                
                if driver is None:
                    driver = init_driver()

                data = scrape_player_data(url, driver)
                
                if data:
                    print(f"   ✅ Collected: {data['Name']}")
                    
                    df = pd.DataFrame([data])
                    df = df.replace('-', 0)
                    cols = [
                        "Name", "Matches Played", "Innings Played", "Total Runs", "Highest Score (HS)",
                        "Strike Rate", "Average", "Balls Faced", "Not-outs", "Ducks (0 runs)",
                        "Fours", "Sixes", "Centuries (100s)", "Half-centuries (50s)",
                        "Bowling Ability", "All-round Ability"
                    ]
                    df = df.reindex(columns=cols, fill_value=0)
                    
                    # Save Mode
                    while True:
                        try:
                            df.to_csv(target_file, mode='a', header=not os.path.exists(target_file), index=False)
                            break
                        except PermissionError:
                            print(f"\n❌ ERROR: '{target_file}' is open! Close Excel and press Enter.")
                            input("👉 Press ENTER to try saving again...")
                    
                    success = True
                    break

            except Exception as e:
                print(f"   ⚠️ Error (Attempt {attempt+1}): {e}")
                print("   🔄 Restarting Driver...")
                try: driver.quit()
                except: pass
                time.sleep(5)
                driver = init_driver()

        if not success:
            print(f"   ❌ Failed to scrape {url}")

try:
    driver.quit()
except:
    pass
print(f"\n✅ All scraping complete! Data saved to {target_file}")
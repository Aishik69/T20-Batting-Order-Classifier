import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os

# --- DATASETS: Active T20I Players (2020-2025) ---

pakistan_players = [
    "https://www.espncricinfo.com/cricketers/babar-azam-348144",
    "https://www.espncricinfo.com/cricketers/mohammad-rizwan-323389",
    "https://www.espncricinfo.com/cricketers/shaheen-shah-afridi-1072470",
    "https://www.espncricinfo.com/cricketers/shadab-khan-922943",
    "https://www.espncricinfo.com/cricketers/haris-rauf-1161606",
    "https://www.espncricinfo.com/cricketers/fakhar-zaman-512191",
    "https://www.espncricinfo.com/cricketers/iftikhar-ahmed-480603",
    "https://www.espncricinfo.com/cricketers/imad-wasim-227758",
    "https://www.espncricinfo.com/cricketers/naseem-shah-1158088",
    "https://www.espncricinfo.com/cricketers/saim-ayub-1234977",
    "https://www.espncricinfo.com/cricketers/azam-khan-1158156",
    "https://www.espncricinfo.com/cricketers/mohammad-amir-290948",
    "https://www.espncricinfo.com/cricketers/usman-khan-1175376",
    "https://www.espncricinfo.com/cricketers/abbas-afridi-1205315",
    "https://www.espncricinfo.com/cricketers/abrar-ahmed-1071705",
    "https://www.espncricinfo.com/cricketers/zaman-khan-1279762",
    "https://www.espncricinfo.com/cricketers/mohammad-wasim-1185538",
    "https://www.espncricinfo.com/cricketers/shan-masood-31952",
    "https://www.espncricinfo.com/cricketers/haider-ali-1161605",
    "https://www.espncricinfo.com/cricketers/asif-ali-494230",
    "https://www.espncricinfo.com/cricketers/khushdil-shah-842453",
    "https://www.espncricinfo.com/cricketers/shahnawaz-dahani-1229377",
    "https://www.espncricinfo.com/cricketers/mohammad-nawaz-348148",
    "https://www.espncricinfo.com/cricketers/usama-mir-652675",
    "https://www.espncricinfo.com/cricketers/aamer-jamal-1158148",
    "https://www.espncricinfo.com/cricketers/sahibzada-farhan-943029",
    "https://www.espncricinfo.com/cricketers/irfan-khan-1244565"
]

bangladesh_players = [
    "https://www.espncricinfo.com/cricketers/shakib-al-hasan-56143",
    "https://www.espncricinfo.com/cricketers/mahmudullah-56025",
    "https://www.espncricinfo.com/cricketers/litton-das-536936",
    "https://www.espncricinfo.com/cricketers/najmul-hossain-shanto-629058",
    "https://www.espncricinfo.com/cricketers/towhid-hridoy-931627",
    "https://www.espncricinfo.com/cricketers/taskin-ahmed-538444",
    "https://www.espncricinfo.com/cricketers/mustafizur-rahman-330902",
    "https://www.espncricinfo.com/cricketers/shoriful-islam-990039",
    "https://www.espncricinfo.com/cricketers/mahedi-hasan-833075",
    "https://www.espncricinfo.com/cricketers/rishad-hossain-1163627",
    "https://www.espncricinfo.com/cricketers/tanzim-hasan-sakib-1163623",
    "https://www.espncricinfo.com/cricketers/soumya-sarkar-437592",
    "https://www.espncricinfo.com/cricketers/jaker-ali-1002369",
    "https://www.espncricinfo.com/cricketers/tanzid-hasan-931633",
    "https://www.espncricinfo.com/cricketers/afif-hossain-935285",
    "https://www.espncricinfo.com/cricketers/nasum-ahmed-433602",
    "https://www.espncricinfo.com/cricketers/nurul-hasan-569033",
    "https://www.espncricinfo.com/cricketers/shamim-hossain-1163617",
    "https://www.espncricinfo.com/cricketers/hasan-mahmud-1002361",
    "https://www.espncricinfo.com/cricketers/taijul-islam-401057",
    "https://www.espncricinfo.com/cricketers/mehidy-hasan-miraz-629063",
    "https://www.espncricinfo.com/cricketers/ebadot-hossain-933333",
    "https://www.espncricinfo.com/cricketers/mohammad-naim-1025555",
    "https://www.espncricinfo.com/cricketers/rony-talukdar-373678",
    "https://www.espncricinfo.com/cricketers/zakir-hasan-629059",
    "https://www.espncricinfo.com/cricketers/tanvir-islam-933331",
    "https://www.espncricinfo.com/cricketers/parvez-hossain-emon-1075043"
]

teams = {
    "Pakistan": pakistan_players,
    "Bangladesh": bangladesh_players
}

target_file = "india_t20_stats.csv"

# --- HELPER FUNCTIONS ---

def init_driver():
    """Starts a new Chrome instance."""
    try:
        options = uc.ChromeOptions()
        # options.add_argument('--headless') # Uncomment if you want it invisible
        driver = uc.Chrome(options=options, version_main=142)
        return driver
    except Exception as e:
        print(f"❌ Critical Error initializing Chrome: {e}")
        return None

def scrape_player_data(url, current_driver):
    """Visits a player URL and extracts stats."""
    current_driver.get(url)
    time.sleep(random.uniform(4, 7)) # Safe wait time
    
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

# --- MAIN EXECUTION ---

print("🚀 Starting Combined Pakistan & Bangladesh Scraper...")
driver = init_driver()

for team_name, players in teams.items():
    print(f"\n==========================================")
    print(f"   PROCESSING TEAM: {team_name} ({len(players)} players)")
    print(f"==========================================")
    
    # Optional: Pause between teams to let IP cool down
    if team_name == "Bangladesh":
        print("☕ Pausing for 60 seconds before starting Bangladesh to avoid bans...")
        time.sleep(60)

    for i, url in enumerate(players):
        max_retries = 3
        success = False
        
        for attempt in range(max_retries):
            try:
                print(f"   [{i+1}/{len(players)}] Visiting: {url}...")
                data = scrape_player_data(url, driver)
                
                if data:
                    print(f"   ✅ Collected: {data['Name']}")
                    
                    # Prepare DataFrame
                    df = pd.DataFrame([data])
                    df = df.replace('-', 0)
                    cols = [
                        "Name", "Matches Played", "Innings Played", "Total Runs", "Highest Score (HS)",
                        "Strike Rate", "Average", "Balls Faced", "Not-outs", "Ducks (0 runs)",
                        "Fours", "Sixes", "Centuries (100s)", "Half-centuries (50s)",
                        "Bowling Ability", "All-round Ability"
                    ]
                    df = df.reindex(columns=cols, fill_value=0)
                    
                    # Robust Save with File Lock Check
                    while True:
                        try:
                            df.to_csv(target_file, mode='a', header=not os.path.exists(target_file), index=False)
                            break
                        except PermissionError:
                            print(f"\n❌ ERROR: '{target_file}' is open in Excel!")
                            input("👉 Please CLOSE the file and press ENTER to save...")
                    
                    success = True
                    break # Success, move to next player

            except Exception as e:
                print(f"   ⚠️ Error (Attempt {attempt+1}): {e}")
                # If browser crashed, restart it
                if "invalid session id" in str(e) or "no such window" in str(e):
                    print("   🔄 Browser crashed. Restarting...")
                    try: driver.quit()
                    except: pass
                    driver = init_driver()
                    time.sleep(5)

        if not success:
            print(f"   ❌ Failed to scrape {url}")

driver.quit()
print(f"\n✅ All scraping complete! Data saved to {target_file}")
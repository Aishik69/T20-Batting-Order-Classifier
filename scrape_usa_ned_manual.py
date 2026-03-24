from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import time
import os

# --- DATASETS: T20 World Cup 2024 Squads (15 Players) ---

# USA Squad (Official 15 for T20 WC 2024)
usa_players = [
    "https://www.espncricinfo.com/cricketers/monank-patel-1159636",
    "https://www.espncricinfo.com/cricketers/aaron-jones-1159635",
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

# Netherlands Squad (Official 15 for T20 WC 2024)
netherlands_players = [
    "https://www.espncricinfo.com/cricketers/scott-edwards-1004553",
    "https://www.espncricinfo.com/cricketers/max-o-dowd-526279",
    "https://www.espncricinfo.com/cricketers/vikramjit-singh-1190772",
    "https://www.espncricinfo.com/cricketers/bas-de-leede-1089277",
    "https://www.espncricinfo.com/cricketers/logan-van-beek-435777",
    "https://www.espncricinfo.com/cricketers/teja-nidamanuru-1262973",
    "https://www.espncricinfo.com/cricketers/sybrand-engelbrecht-321772",
    "https://www.espncricinfo.com/cricketers/tim-pringle-1190776",
    "https://www.espncricinfo.com/cricketers/aryan-dutt-1185392",
    "https://www.espncricinfo.com/cricketers/paul-van-meekeren-564343",
    "https://www.espncricinfo.com/cricketers/vivian-kingma-605650",
    "https://www.espncricinfo.com/cricketers/saqib-zulfiqar-1058693",
    "https://www.espncricinfo.com/cricketers/michael-levitt-1317072",
    "https://www.espncricinfo.com/cricketers/wesley-barresi-35073",
    "https://www.espncricinfo.com/cricketers/kyle-klein-1332791" 
]

teams = {
    "USA": usa_players,
    "Netherlands": netherlands_players
}

target_file = "india_t20_stats.csv"

# --- CONNECT TO EXISTING CHROME ---
print("🚀 Connecting to your OPEN Chrome window on port 9222...")

try:
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    print("✅ Connected successfully!")
except Exception as e:
    print(f"❌ Failed to connect. Did you run the 'chrome.exe ...' command in Run box?\nError: {e}")
    exit()

def scrape_player(url):
    try:
        driver.get(url)
        # --- WAIT 10 SECONDS AS REQUESTED ---
        print("   ⏳ Waiting 10 seconds for page load...")
        time.sleep(10)
        
        # Check if Access Denied page loaded
        if "Access Denied" in driver.title or "403" in driver.title:
            print("\n⚠️ ACCESS DENIED DETECTED!")
            print("👉 Please manually refresh the page in Chrome or solve the CAPTCHA.")
            input("👉 Press ENTER here once the player profile is visible...")
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')

        # 1. NAME
        name_tag = soup.find('h1')
        if not name_tag: return None
        name = name_tag.text.strip()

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

        tables = pd.read_html(driver.page_source)
        for table in tables:
            if 'Runs' in table.columns and 'HS' in table.columns:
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
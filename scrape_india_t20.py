import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

# --- DATASET: Indian T20 Squad (Active 2020-2025) ---
india_players = [
    "https://www.espncricinfo.com/cricketers/rohit-sharma-34102",
    "https://www.espncricinfo.com/cricketers/virat-kohli-253802",
    "https://www.espncricinfo.com/cricketers/suryakumar-yadav-446507",
    "https://www.espncricinfo.com/cricketers/hardik-pandya-625371",
    "https://www.espncricinfo.com/cricketers/jasprit-bumrah-625383",
    "https://www.espncricinfo.com/cricketers/rishabh-pant-931581",
    "https://www.espncricinfo.com/cricketers/ravindra-jadeja-234675",
    "https://www.espncricinfo.com/cricketers/axar-patel-554691",
    "https://www.espncricinfo.com/cricketers/kuldeep-yadav-559235",
    "https://www.espncricinfo.com/cricketers/arshdeep-singh-1126724",
    "https://www.espncricinfo.com/cricketers/yashasvi-jaiswal-1151278",
    "https://www.espncricinfo.com/cricketers/shubman-gill-1070173",
    "https://www.espncricinfo.com/cricketers/rinku-singh-969241",
    "https://www.espncricinfo.com/cricketers/sanju-samson-425943",
    "https://www.espncricinfo.com/cricketers/ishan-kishan-720471",
    "https://www.espncricinfo.com/cricketers/shivam-dube-714451",
    "https://www.espncricinfo.com/cricketers/washington-sundar-719715",
    "https://www.espncricinfo.com/cricketers/ravi-bishnoi-1175441",
    "https://www.espncricinfo.com/cricketers/mohammed-siraj-940973",
    "https://www.espncricinfo.com/cricketers/avesh-khan-694211",
    "https://www.espncricinfo.com/cricketers/mukesh-kumar-911853",
    "https://www.espncricinfo.com/cricketers/tilak-varma-1170265",
    "https://www.espncricinfo.com/cricketers/ruturaj-gaikwad-1060380",
    "https://www.espncricinfo.com/cricketers/jitesh-sharma-536979",
    "https://www.espncricinfo.com/cricketers/varun-chakravarthy-1108375",
    "https://www.espncricinfo.com/cricketers/yuzvendra-chahal-430246",
    "https://www.espncricinfo.com/cricketers/shreyas-iyer-642519",
    "https://www.espncricinfo.com/cricketers/deepak-chahar-447261",
    "https://www.espncricinfo.com/cricketers/bhuvneshwar-kumar-326016",
    "https://www.espncricinfo.com/cricketers/harshal-patel-391485",
    "https://www.espncricinfo.com/cricketers/nitish-kumar-reddy-1175517"
]

teams = {
    "India": india_players
}

# --- SCRAPER LOGIC ---

print("🚀 Starting India T20 Scraper (Chrome 142)...")

# Initialize Chrome
try:
    options = uc.ChromeOptions()
    driver = uc.Chrome(options=options, version_main=142)
except Exception as e:
    print(f"❌ Error starting Chrome: {e}")
    exit()

def scrape_player(url):
    try:
        driver.get(url)
        time.sleep(random.uniform(3, 5)) # Polite wait
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')

        # 1. NAME
        try: name = soup.find('h1').text.strip()
        except: name = "Unknown"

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
            "Name": name,
            "Matches Played": 0, "Innings Played": 0, "Total Runs": 0,
            "Highest Score (HS)": 0, "Average": 0.0, "Balls Faced": 0,
            "Strike Rate": 0.0, "Not-outs": 0, "Fours": 0, "Sixes": 0,
            "Centuries (100s)": 0, "Half-centuries (50s)": 0, "Ducks (0 runs)": 0,
            "Bowling Ability": player_role,
            "All-round Ability": "Yes" if "allrounder" in str(player_role).lower() else "No"
        }

        tables = pd.read_html(driver.page_source)
        for table in tables:
            # Batting table check
            if 'Runs' in table.columns and 'HS' in table.columns:
                # --- CRITICAL CHANGE: Look for 'T20Is' instead of 'ODIs' ---
                t20_row = table[table.iloc[:, 0] == 'T20Is']
                
                if not t20_row.empty:
                    row = t20_row.iloc[0]
                    # Helper for safe extraction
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
        
        return stats # Return empty stats if no T20I table found

    except Exception as e:
        print(f"   ❌ Error on {url}: {e}")
        return None

# --- MAIN LOOP ---
for team_name, players in teams.items():
    print(f"\n--- Scraping Team: {team_name} ({len(players)} players) ---")
    team_data = []
    
    for url in players:
        print(f"   Visiting: {url}...")
        data = scrape_player(url)
        if data:
            team_data.append(data)
            print(f"   ✅ Collected: {data['Name']}")
    
    # Save Team CSV
    if team_data:
        df = pd.DataFrame(team_data)
        
        # Cleanup
        df = df.replace('-', 0)
        cols = [
            "Name", "Matches Played", "Innings Played", "Total Runs", "Highest Score (HS)",
            "Strike Rate", "Average", "Balls Faced", "Not-outs", "Ducks (0 runs)",
            "Fours", "Sixes", "Centuries (100s)", "Half-centuries (50s)",
            "Bowling Ability", "All-round Ability"
        ]
        df = df.reindex(columns=cols, fill_value=0)
        
        filename = f"{team_name.lower()}_t20_stats.csv"
        df.to_csv(filename, index=False)
        print(f"🎉 Saved {filename} with {len(df)} players.")

driver.quit()
print("\n✅ All scraping complete!")
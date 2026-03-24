import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os

# --- DATASET: Australia T20 Squad ---
australia_players = [
    "https://www.espncricinfo.com/cricketers/mitchell-marsh-272450",
    "https://www.espncricinfo.com/cricketers/david-warner-219889",
    "https://www.espncricinfo.com/cricketers/travis-head-530011",
    "https://www.espncricinfo.com/cricketers/glenn-maxwell-325026",
    "https://www.espncricinfo.com/cricketers/marcus-stoinis-325012",
    "https://www.espncricinfo.com/cricketers/tim-david-890561",
    "https://www.espncricinfo.com/cricketers/matthew-wade-230193",
    "https://www.espncricinfo.com/cricketers/josh-inglis-663649",
    "https://www.espncricinfo.com/cricketers/pat-cummins-489889",
    "https://www.espncricinfo.com/cricketers/mitchell-starc-311592",
    "https://www.espncricinfo.com/cricketers/adam-zampa-379504",
    "https://www.espncricinfo.com/cricketers/josh-hazlewood-288284",
    "https://www.espncricinfo.com/cricketers/nathan-ellis-1156641",
    "https://www.espncricinfo.com/cricketers/sean-abbott-398666",
    "https://www.espncricinfo.com/cricketers/ashton-agar-505119",
    "https://www.espncricinfo.com/cricketers/cameron-green-1076713",
    "https://www.espncricinfo.com/cricketers/matt-short-776779",
    "https://www.espncricinfo.com/cricketers/aaron-hardie-1157144",
    "https://www.espncricinfo.com/cricketers/spencer-johnson-1160882",
    "https://www.espncricinfo.com/cricketers/xavier-bartlett-1156263",
    "https://www.espncricinfo.com/cricketers/jake-fraser-mcgurk-1192732",
    "https://www.espncricinfo.com/cricketers/tanveer-sangha-1244509",
    "https://www.espncricinfo.com/cricketers/jason-behrendorff-272477",
    "https://www.espncricinfo.com/cricketers/steven-smith-267192",
    "https://www.espncricinfo.com/cricketers/kane-richardson-272262",
    "https://www.espncricinfo.com/cricketers/cooper-connolly-1305494"
]

target_file = "india_t20_stats.csv"
print("🚀 Starting Australia Scraper...")

# Initialize Driver
try:
    options = uc.ChromeOptions()
    driver = uc.Chrome(options=options, version_main=142)
except Exception as e:
    print(f"❌ Error starting Chrome: {e}")
    exit()

def scrape_player(url):
    try:
        driver.get(url)
        # Increased sleep to avoid "Access Denied"
        time.sleep(random.uniform(5, 8))
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # 1. NAME
        try: name = soup.find('h1').text.strip()
        except: return None # If name fails, page likely didn't load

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
        print(f"   ⚠️ Error scraping {url}: {e}")
        return None

# Loop
for i, url in enumerate(australia_players):
    print(f"[{i+1}/{len(australia_players)}] Visiting: {url}...")
    data = scrape_player(url)
    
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
        df.to_csv(target_file, mode='a', header=not os.path.exists(target_file), index=False)

driver.quit()
print("✅ Australia scraping complete!")
import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os

# --- DATASET: England T20 Squad ---
england_players = [
    "https://www.espncricinfo.com/cricketers/jos-buttler-308967",
    "https://www.espncricinfo.com/cricketers/phil-salt-1076729",
    "https://www.espncricinfo.com/cricketers/will-jacks-897549",
    "https://www.espncricinfo.com/cricketers/jonny-bairstow-297433",
    "https://www.espncricinfo.com/cricketers/harry-brook-911707",
    "https://www.espncricinfo.com/cricketers/liam-livingstone-403902",
    "https://www.espncricinfo.com/cricketers/moeen-ali-8917",
    "https://www.espncricinfo.com/cricketers/sam-curran-662973",
    "https://www.espncricinfo.com/cricketers/jofra-archer-669855",
    "https://www.espncricinfo.com/cricketers/adil-rashid-244497",
    "https://www.espncricinfo.com/cricketers/mark-wood-351588",
    "https://www.espncricinfo.com/cricketers/reece-topley-419831",
    "https://www.espncricinfo.com/cricketers/chris-jordan-298564",
    "https://www.espncricinfo.com/cricketers/ben-duckett-521637",
    "https://www.espncricinfo.com/cricketers/dawid-malan-236489",
    "https://www.espncricinfo.com/cricketers/chris-woakes-247235",
    "https://www.espncricinfo.com/cricketers/ben-stokes-311158",
    "https://www.espncricinfo.com/cricketers/rehan-ahmed-1262843",
    "https://www.espncricinfo.com/cricketers/gus-atkinson-906757",
    "https://www.espncricinfo.com/cricketers/brydon-carse-566774",
    "https://www.espncricinfo.com/cricketers/tymal-mills-364505",
    "https://www.espncricinfo.com/cricketers/richard-gleeson-472551",
    "https://www.espncricinfo.com/cricketers/jacob-bethell-1268612",
    "https://www.espncricinfo.com/cricketers/dan-mousley-1158055",
    "https://www.espncricinfo.com/cricketers/jamie-overton-510530",
    "https://www.espncricinfo.com/cricketers/saqib-mahmood-911717"
]

target_file = "india_t20_stats.csv"
print("🚀 Starting England Scraper...")

try:
    options = uc.ChromeOptions()
    driver = uc.Chrome(options=options, version_main=142)
except Exception as e:
    print(f"❌ Error: {e}")
    exit()

def scrape_player(url):
    try:
        driver.get(url)
        time.sleep(random.uniform(5, 8)) 
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        try: name = soup.find('h1').text.strip()
        except: return None

        player_role = "Unknown"
        role_div = soup.find('div', string="Playing Role")
        if role_div:
            player_role = role_div.find_next_sibling('div').text.strip()
        else:
            for p in soup.find_all('p'):
                if "batter" in p.text.lower() or "bowler" in p.text.lower():
                    player_role = p.text.strip()
                    break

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
                    stats["Matches Played"] = row.get("Mat", 0)
                    stats["Innings Played"] = row.get("Inns", 0)
                    stats["Total Runs"] = row.get("Runs", 0)
                    stats["Highest Score (HS)"] = str(row.get("HS", 0)).replace('*', '')
                    stats["Average"] = row.get("Ave", 0)
                    stats["Balls Faced"] = row.get("BF", 0)
                    stats["Strike Rate"] = row.get("SR", 0)
                    stats["Not-outs"] = row.get("NO", 0)
                    stats["Fours"] = row.get("4s", 0)
                    stats["Sixes"] = row.get("6s", 0)
                    stats["Centuries (100s)"] = row.get("100", 0)
                    stats["Half-centuries (50s)"] = row.get("50", 0)
                    stats["Ducks (0 runs)"] = row.get("0", 0)
                    return stats
        return stats
    except Exception as e:
        print(f"   ⚠️ Error: {e}")
        return None

for i, url in enumerate(england_players):
    print(f"[{i+1}/{len(england_players)}] Visiting: {url}...")
    data = scrape_player(url)
    if data:
        print(f"   ✅ Collected: {data['Name']}")
        df = pd.DataFrame([data])
        df = df.replace('-', 0)
        cols = ["Name", "Matches Played", "Innings Played", "Total Runs", "Highest Score (HS)", "Strike Rate", "Average", "Balls Faced", "Not-outs", "Ducks (0 runs)", "Fours", "Sixes", "Centuries (100s)", "Half-centuries (50s)", "Bowling Ability", "All-round Ability"]
        df = df.reindex(columns=cols, fill_value=0)
        df.to_csv(target_file, mode='a', header=not os.path.exists(target_file), index=False)

driver.quit()
print("✅ England scraping complete!")
import undetected_chromedriver as uc
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import os

# --- DATASET: South Africa T20 Squad ---
south_africa_players = [
    "https://www.espncricinfo.com/cricketers/aiden-markram-600498",
    "https://www.espncricinfo.com/cricketers/quinton-de-kock-379143",
    "https://www.espncricinfo.com/cricketers/reeza-hendricks-269280",
    "https://www.espncricinfo.com/cricketers/heinrich-klaasen-436757",
    "https://www.espncricinfo.com/cricketers/david-miller-321777",
    "https://www.espncricinfo.com/cricketers/tristan-stubbs-595978",
    "https://www.espncricinfo.com/cricketers/marco-jansen-696401",
    "https://www.espncricinfo.com/cricketers/keshav-maharaj-264076",
    "https://www.espncricinfo.com/cricketers/kagiso-rabada-550215",
    "https://www.espncricinfo.com/cricketers/anrich-nortje-481979",
    "https://www.espncricinfo.com/cricketers/tabraiz-shamsi-379873",
    "https://www.espncricinfo.com/cricketers/lungi-ngidi-542023",
    "https://www.espncricinfo.com/cricketers/gerald-coetzee-596010",
    "https://www.espncricinfo.com/cricketers/bjorn-fortuin-556391",
    "https://www.espncricinfo.com/cricketers/ottneil-baartman-933399",
    "https://www.espncricinfo.com/cricketers/nandre-burger-595982",
    "https://www.espncricinfo.com/cricketers/ryan-rickelton-534720",
    "https://www.espncricinfo.com/cricketers/matthew-breetzke-1025251",
    "https://www.espncricinfo.com/cricketers/lizaad-williams-379899",
    "https://www.espncricinfo.com/cricketers/andile-phehlukwayo-540316",
    "https://www.espncricinfo.com/cricketers/donovan-ferreira-1163615",
    "https://www.espncricinfo.com/cricketers/patrick-kruger-596136",
    "https://www.espncricinfo.com/cricketers/wiaan-mulder-698189",
    "https://www.espncricinfo.com/cricketers/kwena-maphaka-1393663",
    "https://www.espncricinfo.com/cricketers/temba-bavuma-372116",
    "https://www.espncricinfo.com/cricketers/rilee-rossouw-318845"
]

target_file = "india_t20_stats.csv"
print("🚀 Starting South Africa Scraper...")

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

for i, url in enumerate(south_africa_players):
    print(f"[{i+1}/{len(south_africa_players)}] Visiting: {url}...")
    data = scrape_player(url)
    if data:
        print(f"   ✅ Collected: {data['Name']}")
        df = pd.DataFrame([data])
        df = df.replace('-', 0)
        cols = ["Name", "Matches Played", "Innings Played", "Total Runs", "Highest Score (HS)", "Strike Rate", "Average", "Balls Faced", "Not-outs", "Ducks (0 runs)", "Fours", "Sixes", "Centuries (100s)", "Half-centuries (50s)", "Bowling Ability", "All-round Ability"]
        df = df.reindex(columns=cols, fill_value=0)
        df.to_csv(target_file, mode='a', header=not os.path.exists(target_file), index=False)

driver.quit()
print("✅ SA scraping complete!")
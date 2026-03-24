from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import time
import os
import sys

# --- DATASET: Sri Lanka T20 Players ---
sri_lanka_players = [
    "https://www.espncricinfo.com/cricketers/wanindu-hasaranga-784379",
    "https://www.espncricinfo.com/cricketers/charith-asalanka-784369",
    "https://www.espncricinfo.com/cricketers/kusal-mendis-629074",
    "https://www.espncricinfo.com/cricketers/pathum-nissanka-1022271",
    "https://www.espncricinfo.com/cricketers/kamindu-mendis-784375",
    "https://www.espncricinfo.com/cricketers/sadeera-samarawickrama-629076",
    "https://www.espncricinfo.com/cricketers/angelo-mathews-49764",
    "https://www.espncricinfo.com/cricketers/dasun-shanaka-437316",
    "https://www.espncricinfo.com/cricketers/dhananjaya-de-silva-465793",
    "https://www.espncricinfo.com/cricketers/maheesh-theekshana-1138316",
    "https://www.espncricinfo.com/cricketers/dunith-wellalage-1152427",
    "https://www.espncricinfo.com/cricketers/dushmantha-chameera-552152",
    "https://www.espncricinfo.com/cricketers/nuwan-thushara-1168113",
    "https://www.espncricinfo.com/cricketers/matheesha-pathirana-1194795",
    "https://www.espncricinfo.com/cricketers/dilshan-madushanka-793007",
    "https://www.espncricinfo.com/cricketers/asitha-fernando-786925",
    "https://www.espncricinfo.com/cricketers/vijayakanth-viyaskanth-1254668",
    "https://www.espncricinfo.com/cricketers/bhanuka-rajapaksa-342619",
    "https://www.espncricinfo.com/cricketers/janith-liyanage-745677",
    "https://www.espncricinfo.com/cricketers/avishka-fernando-784367",
    "https://www.espncricinfo.com/cricketers/kusal-perera-300631",
    "https://www.espncricinfo.com/cricketers/binura-fernando-629082",
    "https://www.espncricinfo.com/cricketers/chamika-karunaratne-623695",
    "https://www.espncricinfo.com/cricketers/jeffrey-vandersay-370220",
    "https://www.espncricinfo.com/cricketers/akila-dananjaya-574178",
    "https://www.espncricinfo.com/cricketers/dinesh-chandimal-300628",
    "https://www.espncricinfo.com/cricketers/chamindu-wickramasinghe-1175525",
    "https://www.espncricinfo.com/cricketers/nuwanidu-fernando-1022253",
    "https://www.espncricinfo.com/cricketers/pramod-madushan-1022295",
    "https://www.espncricinfo.com/cricketers/sahan-arachchige-629672",
    "https://www.espncricinfo.com/cricketers/dushan-hemantha-622341",
    "https://www.espncricinfo.com/cricketers/shevon-daniel-1152431",
    "https://www.espncricinfo.com/cricketers/lahiru-kumara-784375",
    "https://www.espncricinfo.com/cricketers/nuwan-pradeep-324358",
    "https://www.espncricinfo.com/cricketers/isuru-udana-328026",
    "https://www.espncricinfo.com/cricketers/danushka-gunathilaka-300629",
    "https://www.espncricinfo.com/cricketers/niroshan-dickwella-429754",
    "https://www.espncricinfo.com/cricketers/lakshan-sandakan-429758",
    "https://www.espncricinfo.com/cricketers/ramesh-mendis-629084"
]

teams = { "Sri_Lanka": sri_lanka_players }
target_file = "india_t20_stats.csv"

# --- CONNECT TO CHROME ---
print("🚀 Connecting to your OPEN Chrome window...")
try:
    chrome_options = Options()
    chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(options=chrome_options)
    print("✅ Connected!")
except Exception as e:
    print(f"❌ Connection Failed: {e}\nDid you run the 'chrome.exe ...' command?")
    sys.exit()

def scrape_player(url):
    try:
        driver.get(url)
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
        print(f"   🔹 Found Name: {name}")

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

        # --- 5. TABLE PARSING (CRITICAL PART) ---
        try:
            # Explicitly use lxml or html.parser to ensure stability
            tables = pd.read_html(driver.page_source)
            print(f"   🔹 Found {len(tables)} tables on page.")
        except Exception as table_err:
            print(f"   ❌ Table Read Error: {table_err}")
            print("   👉 TIP: Run 'pip install html5lib lxml' in terminal")
            return None

        found_stats = False
        for i, table in enumerate(tables):
            # Relaxed check: Look for 'Runs' OR 'Mat' to identify stats table
            if 'Mat' in table.columns and 'Runs' in table.columns:
                # Look for T20Is row
                t20_row = table[table.iloc[:, 0] == 'T20Is']
                
                if not t20_row.empty:
                    print(f"   ✅ Found T20Is stats in Table {i+1}")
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
                    found_stats = True
                    return stats
        
        if not found_stats:
            print("   ⚠️ T20Is row not found in any table.")
            return None

    except Exception as e:
        print(f"   ❌ Critical Error for {url}: {e}")
        return None

# --- MAIN LOOP ---
for team_name, players in teams.items():
    print(f"\n=== Scraping {team_name} ===")
    for i, url in enumerate(players):
        print(f"[{i+1}/{len(players)}] Visiting: {url}...")
        data = scrape_player(url)
        
        if data:
            print(f"   🎉 SUCCESS: Saved {data['Name']}")
            df = pd.DataFrame([data])
            df = df.replace('-', 0)
            cols = ["Name", "Matches Played", "Innings Played", "Total Runs", "Highest Score (HS)", "Strike Rate", "Average", "Balls Faced", "Not-outs", "Ducks (0 runs)", "Fours", "Sixes", "Centuries (100s)", "Half-centuries (50s)", "Bowling Ability", "All-round Ability"]
            df = df.reindex(columns=cols, fill_value=0)
            
            while True:
                try:
                    df.to_csv(target_file, mode='a', header=not os.path.exists(target_file), index=False)
                    break
                except PermissionError:
                    input("❌ CSV is open! Close it and Press Enter...")
        else:
            print("   ❌ SKIPPED (No data found)")

print("\n✅ Done!")
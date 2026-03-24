from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from bs4 import BeautifulSoup
import pandas as pd
import time
import os

# --- DATASETS (USA & CANADA) ---
usa_players = [
    "https://www.espncricinfo.com/cricketers/monank-patel-1159636",
    "https://www.espncricinfo.com/cricketers/aaron-jones-1159635",
    "https://www.espncricinfo.com/cricketers/steven-taylor-348128",
    "https://www.espncricinfo.com/cricketers/saurabh-netravalkar-536976",
    "https://www.espncricinfo.com/cricketers/ali-khan-926795",
    "https://www.espncricinfo.com/cricketers/corey-anderson-277662",
    "https://www.espncricinfo.com/cricketers/harmeet-singh-422617",
    "https://www.espncricinfo.com/cricketers/andries-gous-600371",
    "https://www.espncricinfo.com/cricketers/nitish-kumar-431816",
    "https://www.espncricinfo.com/cricketers/milind-kumar-447164",
    "https://www.espncricinfo.com/cricketers/shadley-van-schalkwyk-339234",
    "https://www.espncricinfo.com/cricketers/jasdeep-singh-926797",
    "https://www.espncricinfo.com/cricketers/nosthush-kenjige-1094770",
    "https://www.espncricinfo.com/cricketers/gajanand-singh-230553",
    "https://www.espncricinfo.com/cricketers/shayan-jahangir-636359",
    "https://www.espncricinfo.com/cricketers/usman-rafiq-1159642",
    "https://www.espncricinfo.com/cricketers/saiteja-mukkamalla-1269389",
    "https://www.espncricinfo.com/cricketers/vatsal-vaghela-1269388",
    "https://www.espncricinfo.com/cricketers/yasir-mohammad-1269387",
    "https://www.espncricinfo.com/cricketers/sushant-modani-1159640",
    "https://www.espncricinfo.com/cricketers/marty-kain-326619",
    "https://www.espncricinfo.com/cricketers/ian-holland-334337",
    "https://www.espncricinfo.com/cricketers/rusty-theron-47526",
    "https://www.espncricinfo.com/cricketers/xavier-marshall-52417",
    "https://www.espncricinfo.com/cricketers/cameron-stevenson-955767",
    "https://www.espncricinfo.com/cricketers/nisarg-patel-230557",
    "https://www.espncricinfo.com/cricketers/jaskaran-malhotra-1159639",
    "https://www.espncricinfo.com/cricketers/elmore-hutchinson-348123",
    "https://www.espncricinfo.com/cricketers/karima-gore-1159637",
    "https://www.espncricinfo.com/cricketers/timil-patel-33827"
]

canada_players = [
    "https://www.espncricinfo.com/cricketers/saad-bin-zafar-350710",
    "https://www.espncricinfo.com/cricketers/aaron-johnson-1198642",
    "https://www.espncricinfo.com/cricketers/navneet-dhaliwal-350709",
    "https://www.espncricinfo.com/cricketers/nicholas-kirton-1056588",
    "https://www.espncricinfo.com/cricketers/pargat-singh-444145",
    "https://www.espncricinfo.com/cricketers/harsh-thaker-1095034",
    "https://www.espncricinfo.com/cricketers/dillon-heyliger-466367",
    "https://www.espncricinfo.com/cricketers/kaleem-sana-427773",
    "https://www.espncricinfo.com/cricketers/jeremy-gordon-275997",
    "https://www.espncricinfo.com/cricketers/nikhil-dutta-427771",
    "https://www.espncricinfo.com/cricketers/shreyas-movva-1198647",
    "https://www.espncricinfo.com/cricketers/ravinderpal-singh-537367",
    "https://www.espncricinfo.com/cricketers/dilpreet-bajwa-1198644",
    "https://www.espncricinfo.com/cricketers/rishiv-joshi-1198645",
    "https://www.espncricinfo.com/cricketers/rayyan-pathan-1198646",
    "https://www.espncricinfo.com/cricketers/junaid-siddiqui-275999",
    "https://www.espncricinfo.com/cricketers/ammar-khalid-1327685",
    "https://www.espncricinfo.com/cricketers/matthew-spoors-826893",
    "https://www.espncricinfo.com/cricketers/srimantha-wijeratne-350711",
    "https://www.espncricinfo.com/cricketers/hamza-tariq-350708",
    "https://www.espncricinfo.com/cricketers/rizwan-cheema-307481",
    "https://www.espncricinfo.com/cricketers/hiral-patel-350707",
    "https://www.espncricinfo.com/cricketers/cecil-pervez-307482",
    "https://www.espncricinfo.com/cricketers/satsimranjit-dhindsa-1152683",
    "https://www.espncricinfo.com/cricketers/varun-sehdev-1152686",
    "https://www.espncricinfo.com/cricketers/shahid-ahamdzai-1152684",
    "https://www.espncricinfo.com/cricketers/kanwarpal-tathgur-1436402"
]

teams = {"USA": usa_players, "Canada": canada_players}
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
        time.sleep(3) # Wait for load
        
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
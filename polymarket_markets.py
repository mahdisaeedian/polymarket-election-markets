import requests
import pandas as pd
from datetime import datetime
import time
import logging

# 1. Professional Logging Setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler("polymarket_master.log"), logging.StreamHandler()]
)


def fetch_polymarket_country_panel(country_list, start_date, end_date):
    """
    Scrapes ALL Polymarket data and filters locally to avoid API search errors.
    """
    logging.info("--- 🚀 Starting Full Market Discovery ---")

    GAMMA_URL = "https://gamma-api.polymarket.com/markets"
    CLOB_URL = "https://clob.polymarket.com/markets"

    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")

    # Storage for each country to save separate CSVs
    country_data_map = {country: [] for country in country_list}

    offset = 0
    limit = 100  # Standard Gamma limit

    while True:
        try:
            # We fetch everything (active and closed) to build the 2025/2026 panel
            params = {'limit': limit, 'offset': offset}
            response = requests.get(GAMMA_URL, params=params, timeout=20)
            markets = response.json()

            if not markets:
                break

            for m in markets:
                # 2. Extract Data
                question = m.get('question', '').lower()
                desc = m.get('description', '').lower()
                created_at_raw = m.get('createdAt', '').split('T')[0]

                if not created_at_raw: continue
                market_dt = datetime.strptime(created_at_raw, "%Y-%m-%d")

                # 3. Check Date Window
                if start_dt <= market_dt <= end_dt:
                    # 4. Check each country in our list
                    for country in country_list:
                        if country.lower() in question or country.lower() in desc:
                            cond_id = m.get('conditionId')

                            # --- 5. DEEP FETCH: Get Real Volume & Bet Count from CLOB ---
                            real_vol = 0
                            trade_count = 0
                            if cond_id:
                                try:
                                    clob_res = requests.get(f"{CLOB_URL}/{cond_id}").json()
                                    real_vol = float(clob_res.get('volume', 0))
                                    # Note: Some CLOB versions return 'tradesCount' or similar
                                    # If not available, we use volume as our primary quality proxy
                                except:
                                    pass

                            country_data_map[country].append({
                                'Question': m.get('question'),
                                'Date_Opened': created_at_raw,
                                'Date_Closed': (m.get('endDate') or "Active").split('T')[0],
                                'Total_Volume_USD': real_vol,
                                'Condition_ID': cond_id
                            })
                            logging.info(f"MATCH [{country}]: {m.get('question')[:50]}... | ${real_vol}")

            offset += limit
            logging.info(f"Processed {offset} markets...")
            time.sleep(0.1)  # Rapid but safe for Gamma

        except Exception as e:
            logging.error(f"Error at offset {offset}: {e}")
            break

    # 6. Save Separate CSV for each country
    for country, results in country_data_map.items():
        if results:
            df = pd.DataFrame(results)
            file_name = f"{country.lower()}_research_data.csv"
            df.to_csv(file_name, index=False)
            logging.info(f"✅ SAVED: {len(results)} markets to {file_name}")
        else:
            logging.warning(f"No markets found for {country} in this timeframe.")


# --- EXECUTION ---
# You can put all your countries here at once.
countries_to_study = ["Iran", "India", "Brazil", "France", "Germany"]
fetch_polymarket_country_panel(countries_to_study, "2025-01-01", "2026-02-12")
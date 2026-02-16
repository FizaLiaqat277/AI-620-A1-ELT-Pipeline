from pytrends.request import TrendReq
import pandas as pd
import os
import time

def extract_trends():
    print("Fetching Google Trends data...")
    os.makedirs("data/raw", exist_ok=True)

    pytrends = TrendReq(hl="en-US", tz=0, timeout=(10, 25))

    keywords = [
        "AI jobs",
        "machine learning engineer",
        "data scientist salary",
        "prompt engineer",
        "AI automation jobs"
    ]

    print(f"  Keywords: {keywords}")

    try:
        pytrends.build_payload(keywords, timeframe="today 5-y", geo="")
        data = pytrends.interest_over_time()

        if data.empty:
            print("  No data returned.")
            return pd.DataFrame()

        if "isPartial" in data.columns:
            data = data.drop(columns=["isPartial"])

        data = data.reset_index()

        data.to_csv("data/raw/trends_raw.csv", index=False)
        data.to_json("data/raw/trends_raw.json", orient="records", date_format="iso")

        print(f"  Fetched {len(data)} weekly data points")
        print("  Saved to data/raw/trends_raw.csv and .json")
        return data

    except Exception as e:
        print(f"  Failed: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    df = extract_trends()
    print(df.head())
"""
load_data.py - Processes raw extracted data for all three sources and saves
to data/processed/. Each function transforms raw data into a clean,
analysis-ready format with proper types, derived columns, and documented
cleaning decisions.

Sources:
    1. Hacker News  (data/raw/hackernews_raw.json)
    2. Google Trends (data/raw/trends_raw.csv)
    3. Kaggle DS Salaries (data/raw/DataScience_salaries_2025.json)

Author: [Your Name] | Student ID: [Your ID]
"""

import pandas as pd
import os
import json

os.makedirs("data/processed", exist_ok=True)


def load_hackernews():
    """
    Process raw Hacker News data.

    Cleaning steps:
    - Parse created_at to datetime
    - Drop duplicate post IDs
    - Fill missing scores with 0
    - Strip whitespace from title
    - Drop posts with no title (unusable for analysis)
    - Add derived columns: year, month, title_word_count, engagement_score
    """
    print("\n--- Processing Hacker News data ---")

    with open("data/raw/hackernews_raw.json", "r", encoding="utf-8") as f:
        raw = json.load(f)
    records = raw["data"] if isinstance(raw, dict) and "data" in raw else raw
    df = pd.DataFrame(records)

    print(f"  Raw shape: {df.shape}")

    before = len(df)
    df = df.dropna(subset=["title"])
    print(f"  Dropped {before - len(df)} rows with missing title")

    before = len(df)
    df = df.drop_duplicates(subset=["id"])
    print(f"  Dropped {before - len(df)} duplicate posts")

    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")

    df["score"] = pd.to_numeric(df["score"], errors="coerce").fillna(0).astype(int)
    df["num_comments"] = pd.to_numeric(df["num_comments"], errors="coerce").fillna(0).astype(int)

    df["title"] = df["title"].str.strip()
    df["author"] = df["author"].fillna("unknown").str.strip()
    df["url"] = df["url"].fillna("no_url")

    df["year"]             = df["created_at"].dt.year
    df["month"]            = df["created_at"].dt.to_period("M").astype(str)
    df["title_word_count"] = df["title"].str.split().str.len()

    df["engagement_score"] = df["score"] + (df["num_comments"] * 2)

    df.to_csv("data/processed/hackernews_processed.csv", index=False)
    df.to_json("data/processed/hackernews_processed.json", orient="records",
               date_format="iso", indent=2)

    print(f"  Processed shape: {df.shape}")
    print(f"  Saved to data/processed/hackernews_processed.csv/.json")
    return df


def load_trends():
    """
    Process raw Google Trends time-series data.

    Cleaning steps:
    - Parse date column to datetime
    - Fill any NaN values with 0 (no search interest = 0, not missing)
    - Add derived columns: year, month, dominant_keyword
    - Add 4-week rolling average per keyword for smoother visualisation
    """
    print("\n--- Processing Google Trends data ---")

    df = pd.read_csv("data/raw/trends_raw.csv")
    print(f"  Raw shape: {df.shape}")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    keyword_cols = [c for c in df.columns if c != "date"]

    missing_before = df[keyword_cols].isna().sum().sum()
    df[keyword_cols] = df[keyword_cols].fillna(0)
    print(f"  Filled {missing_before} NaN values with 0")

    df["year"]  = df["date"].dt.year
    df["month"] = df["date"].dt.to_period("M").astype(str)

    df["dominant_keyword"] = df[keyword_cols].idxmax(axis=1)

    for col in keyword_cols:
        df[f"{col}_4wk_avg"] = (
            df[col].rolling(window=4, min_periods=1).mean().round(2)
        )

    df.to_csv("data/processed/trends_processed.csv", index=False)
    df.to_json("data/processed/trends_processed.json", orient="records",
               date_format="iso", indent=2)

    print(f"  Processed shape: {df.shape}")
    print(f"  Saved to data/processed/trends_processed.csv/.json")
    return df


def load_kaggle():
    """
    Process raw Kaggle Data Science Salaries dataset.

    Cleaning steps:
    - Cast all columns to correct types (everything came in as strings)
    - Decode abbreviated codes into readable labels
    - Drop duplicate records
    - Handle missing values
    - Add derived columns: is_remote, seniority_label, salary_band
    """
    print("\n--- Processing Kaggle DS Salaries data ---")

    df = pd.read_json("data/raw/DataScience_salaries_2025.json")
    print(f"  Raw shape: {df.shape}")
    df["work_year"]     = pd.to_numeric(df["work_year"], errors="coerce")
    df["salary"]        = pd.to_numeric(df["salary"], errors="coerce")
    df["salary_in_usd"] = pd.to_numeric(df["salary_in_usd"], errors="coerce")
    df["remote_ratio"]  = pd.to_numeric(df["remote_ratio"], errors="coerce")

    before = len(df)
    df = df.drop_duplicates()
    print(f"  Dropped {before - len(df)} duplicate records")

    before = len(df)
    df = df.dropna(subset=["salary_in_usd"])
    print(f"  Dropped {before - len(df)} rows with missing salary_in_usd")

    for col in ["experience_level", "employment_type", "company_size",
                "employee_residence", "company_location"]:
        df[col] = df[col].fillna("Unknown")

    experience_map = {
        "EN": "Entry-level",
        "MI": "Mid-level",
        "SE": "Senior",
        "EX": "Executive",
        "Unknown": "Unknown"
    }
    employment_map = {
        "FT": "Full-time",
        "PT": "Part-time",
        "CT": "Contract",
        "FL": "Freelance",
        "Unknown": "Unknown"
    }
    company_size_map = {
        "S": "Small",
        "M": "Medium",
        "L": "Large",
        "Unknown": "Unknown"
    }
    remote_map = {
        0:   "On-site",
        50:  "Hybrid",
        100: "Fully Remote"
    }

    df["experience_label"] = df["experience_level"].map(experience_map).fillna("Unknown")
    df["employment_label"] = df["employment_type"].map(employment_map).fillna("Unknown")
    df["company_size_label"] = df["company_size"].map(company_size_map).fillna("Unknown")
    df["remote_label"] = df["remote_ratio"].map(remote_map).fillna("Unknown")

    df["is_remote"] = df["remote_ratio"] == 100

    df["salary_band"] = pd.cut(
        df["salary_in_usd"],
        bins=[0, 50000, 100000, 150000, 200000, float("inf")],
        labels=["<50k", "50k-100k", "100k-150k", "150k-200k", "200k+"]
    )

    before = len(df)
    df = df[df["salary_in_usd"] >= 5000]
    print(f"  Dropped {before - len(df)} rows with implausible salary < $5,000")

    df["salary_band"] = df["salary_band"].astype(str)

    df.to_csv("data/processed/ai_jobs_processed.csv", index=False)
    df.to_json("data/processed/ai_jobs_processed.json", orient="records",
               indent=2)

    print(f"  Processed shape: {df.shape}")
    print(f"  Saved to data/processed/ai_jobs_processed.csv/.json")
    return df


if __name__ == "__main__":

    print("=" * 55)
    print("  LOAD PHASE - Processing all three sources")
    print("=" * 55)

    df_hn     = load_hackernews()
    df_trends = load_trends()
    df_kaggle = load_kaggle()

    print("\n" + "=" * 55)
    print("  LOAD COMPLETE - Summary")
    print("=" * 55)
    print(f"  Hacker News : {df_hn.shape[0]:,} posts   | {df_hn.shape[1]} columns")
    print(f"  Trends      : {df_trends.shape[0]:,} weeks   | {df_trends.shape[1]} columns")
    print(f"  Kaggle      : {df_kaggle.shape[0]:,} records | {df_kaggle.shape[1]} columns")
    print("\n  All files saved to data/processed/")
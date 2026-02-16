import requests
import pandas as pd
import time
import os
import json
from datetime import datetime

import sys
sys.stdout.reconfigure(encoding='utf-8')

SEARCH_QUERIES = [
    "AI jobs",
    "machine learning engineer hiring",
    "AI layoffs",
    "automation replace jobs",
    "AI skills demand",
    "software engineer AI",
    "data scientist jobs",
    "prompt engineer",
]

RESULTS_PER_QUERY = 100        
DATE_RANGE_START  = "2022-01-01"  

BASE_URL = "http://hn.algolia.com/api/v1/search"


def search_hn(query: str, num_results: int = RESULTS_PER_QUERY) -> list[dict]:
    """
    Search Hacker News posts for a specific keyword using Algolia API.
    Returns a list of post dicts.

    Parameters
    ----------
    query       : keyword/phrase to search
    num_results : how many results to fetch (max 1000)
    """
    start_ts = int(datetime.strptime(DATE_RANGE_START, "%Y-%m-%d").timestamp())

    params = {
        "query":          query,
        "tags":           "story",         
        "hitsPerPage":    num_results,
        "numericFilters": f"created_at_i>{start_ts}", 
    }

    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        hits = data.get("hits", [])
        print(f"  '{query}' → {len(hits)} results")
        return hits
    except requests.exceptions.RequestException as e:
        print(f"  ⚠ Failed to fetch '{query}': {e}")
        return []


def parse_hit(hit: dict, query: str) -> dict:
    """
    Extract and flatten relevant fields from a raw Algolia hit.
    Adds the search_query field so we know which keyword found this post.
    """
   
    created_ts = hit.get("created_at_i")
    created_dt = (
        datetime.utcfromtimestamp(created_ts).isoformat()
        if created_ts else None
    )

    return {
        "id":            hit.get("objectID"),
        "title":         hit.get("title"),
        "url":           hit.get("url"),
        "author":        hit.get("author"),
        "score":         hit.get("points"),         
        "num_comments":  hit.get("num_comments"),
        "created_at":    created_dt,
        "created_year":  datetime.utcfromtimestamp(created_ts).year if created_ts else None,
        "created_month": datetime.utcfromtimestamp(created_ts).strftime("%Y-%m") if created_ts else None,
        "search_query":  query,               
        "story_text":    hit.get("story_text", ""),  
    }


def extract_hackernews() -> pd.DataFrame:
    """
    Main extraction function.
    Searches HN for all configured AI labor market keywords,
    deduplicates results (same post can appear in multiple searches),
    and saves raw CSV + JSON.

    Data type: Semi-structured (structured metadata + unstructured title/text)
    """
    print("\n" + "-"*55)
    print("  EXTRACT - Hacker News (Algolia Search API)")
    print("-"*55)
    print(f"  Queries    : {len(SEARCH_QUERIES)} keywords")
    print(f"  Date range : {DATE_RANGE_START} → present")
    print(f"  Per query  : up to {RESULTS_PER_QUERY} results\n")

    all_posts = []

    for i, query in enumerate(SEARCH_QUERIES):
        hits = search_hn(query, RESULTS_PER_QUERY)

        for hit in hits:
            parsed = parse_hit(hit, query)
            all_posts.append(parsed)

        if i < len(SEARCH_QUERIES) - 1:
            time.sleep(1.5)

    df_raw = pd.DataFrame(all_posts)

    if df_raw.empty:
        print("  ✗ No data retrieved. Check your internet connection.")
        return df_raw

    query_map = (
        df_raw.groupby("id")["search_query"]
        .apply(lambda x: ", ".join(sorted(set(x))))
        .reset_index()
        .rename(columns={"search_query": "matched_queries"})
    )

    df_deduped = df_raw.drop_duplicates(subset=["id"]).copy()
    df_deduped = df_deduped.drop(columns=["search_query"])
    df_deduped = df_deduped.merge(query_map, on="id", how="left")

    print(f"\n  Total hits collected : {len(df_raw)}")
    print(f"  After deduplication  : {len(df_deduped)} unique posts")

    os.makedirs("data/raw", exist_ok=True)

    csv_path  = "data/raw/hackernews_raw.csv"
    json_path = "data/raw/hackernews_raw.json"

    df_deduped.to_csv(csv_path, index=False)

    payload = {
        "metadata": {
            "source":       "Hacker News via Algolia Search API",
            "queries":      SEARCH_QUERIES,
            "date_filter":  DATE_RANGE_START,
            "total_posts":  len(df_deduped),
            "extracted_at": datetime.utcnow().isoformat(),
        },
        "data": df_deduped.to_dict(orient="records"),
    }
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, default=str)

    print(f"\n✓ Hacker News extraction complete!")
    print(f"  Raw CSV  → {csv_path}")
    print(f"  Raw JSON → {json_path}")
    print(f"\n  Sample titles:")
    for title in df_deduped["title"].dropna().head(5):
        print(f"    • {title}")

    return df_deduped


if __name__ == "__main__":
    df = extract_hackernews()
    print(f"\nDataFrame shape: {df.shape}")
    print(df[["title", "score", "created_month", "matched_queries"]].head(10).to_string())
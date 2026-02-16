
import sys
import os
import argparse
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, os.path.join(BASE_DIR, "extraction"))
sys.path.insert(0, os.path.join(BASE_DIR, "loading"))

from extract_hn import extract_hackernews
from extract_trends      import extract_trends
from extract_kaggle      import load_kaggle_data
from load_data           import load_hackernews, load_trends, load_kaggle



def section(title):
    print("\n" + "=" * 55)
    print(f"  {title}")
    print("=" * 55)


def run_pipeline(skip_hn=False, skip_trends=False, skip_kaggle=False):

    start = datetime.now()
    section("AI LABOR MARKETS - ELT PIPELINE")
    print(f"  Started: {start.strftime('%Y-%m-%d %H:%M:%S')}")

    results = {}
    if not skip_hn:
        section("EXTRACT - Hacker News (Algolia API)")
        try:
            df_hn_raw = extract_hackernews()
            section("LOAD - Hacker News")
            df_hn = load_hackernews()
            results["Hacker News"] = {"status": "OK", "raw": len(df_hn_raw), "processed": len(df_hn)}
        except Exception as e:
            print(f"  FAILED: {e}")
            results["Hacker News"] = {"status": f"FAILED: {e}", "raw": 0, "processed": 0}
    else:
        results["Hacker News"] = {"status": "skipped", "raw": 0, "processed": 0}

    if not skip_trends:
        section("EXTRACT - Google Trends (pytrends)")
        try:
            df_trends_raw = extract_trends()
            section("LOAD - Google Trends")
            df_trends = load_trends()
            results["Google Trends"] = {"status": "OK", "raw": len(df_trends_raw), "processed": len(df_trends)}
        except Exception as e:
            print(f"  FAILED: {e}")
            results["Google Trends"] = {"status": f"FAILED: {e}", "raw": 0, "processed": 0}
    else:
        results["Google Trends"] = {"status": "skipped", "raw": 0, "processed": 0}

    if not skip_kaggle:
        section("EXTRACT - Kaggle DS Salaries Dataset")
        try:
            df_kag_raw = load_kaggle_data()  
            section("LOAD - Kaggle Dataset")
            df_kag = load_kaggle()
            results["Kaggle"] = {"status": "OK", "raw": len(df_kag_raw), "processed": len(df_kag)}
        except Exception as e:
            print(f"  FAILED: {e}")
            results["Kaggle"] = {"status": f"FAILED: {e}", "raw": 0, "processed": 0}
    else:
        results["Kaggle"] = {"status": "skipped", "raw": 0, "processed": 0}

    elapsed = (datetime.now() - start).seconds
    section(f"PIPELINE COMPLETE  ({elapsed}s)")

    print(f"\n  {'Source':<18} {'Status':<20} {'Raw':>8} {'Processed':>10}")
    print(f"  {'-'*16} {'-'*18} {'-'*8} {'-'*10}")
    for src, info in results.items():
        print(f"  {src:<18} {info['status']:<20} {info['raw']:>8,} {info['processed']:>10,}")

    print("\n  Output locations:")
    print("    data/raw/        <- original extracted files")
    print("    data/processed/  <- cleaned CSV + JSON files")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Labor Markets ELT Pipeline")
    parser.add_argument("--skip-hn",     action="store_true", help="Skip Hacker News")
    parser.add_argument("--skip-trends", action="store_true", help="Skip Google Trends")
    parser.add_argument("--skip-kaggle", action="store_true", help="Skip Kaggle dataset")
    args = parser.parse_args()

    run_pipeline(
        skip_hn=args.skip_hn,
        skip_trends=args.skip_trends,
        skip_kaggle=args.skip_kaggle,
    )
**Fiza Liaqat, 26100411**
# AI Labor Markets ELT Pipeline
**Part 1**


## Project Overview

This pipeline extracts data from three heterogeneous sources to analyze how
AI is reshaping the labor market; what roles are emerging, which skills are
in demand, how salaries are evolving, and what professionals are discussing.


## Project Structure

ai_labor_pipeline/
|
|-- run_pipeline.py              <- Run this to execute the full pipeline
|-- part2.ipynb                  <- Data Cleaning, transformation and analysis
|-- loading/
    |-- load_data.py             <- Processes raw data into cleaned formats
|-- README.md
|
|-- extraction/
|   |-- extract_hackernews.py    <- Source 1: Hacker News via Algolia API
|   |-- extract_trends.py        <- Source 2: Google Trends via pytrends
|   |-- extract_kaggle.py        <- Source 3: Kaggle DS Salaries dataset
|
|-- data/
    |-- raw/                     <- Original extracted files (never modified)
    |   |-- hackernews_raw.csv
    |   |-- hackernews_raw.json
    |   |-- trends_raw.csv
    |   |-- trends_raw.json
    |   |-- DataScience_salaries_2025.json
    |
    |-- processed/               <- Cleaned and transformed files
    |   |-- hackernews_processed.csv
    |   |-- hackernews_processed.json
    |   |-- trends_processed.csv
    |   |-- trends_processed.json
    |   |-- ai_jobs_processed.csv
    |   |-- ai_jobs_processed.json
    |
    |-- cleaned/                 <- Final cleaned data (output of Part 2)
    |   |-- hackernews_cleaned.csv
    |   |-- hackernews_cleaned.json
    |   |-- trends_cleaned.csv
    |   |-- trends_cleaned.json
    |   |-- ai_jobs_cleaned.csv
    |   |-- ai_jobs_cleaned.json
```


## Setup

### 1. Install dependencies
```bash
pip install requests pandas pytrends
```

### 2. Download the Kaggle dataset manually
1. Go to: https://www.kaggle.com/datasets/iamsouravbanerjee/data-science-salaries-2023
2. Click Download
3. Place `DataScience_salaries_2025.json` in `data/raw/`

No API keys or authentication required for any source.

---

## Running the Pipeline

```bash
# Run all three sources
python run_pipeline.py

# Skip individual sources if needed
python run_pipeline.py --skip-hn
python run_pipeline.py --skip-trends
python run_pipeline.py --skip-kaggle

# Run individual extraction scripts
python extraction/extract_hackernews.py
python extraction/extract_trends.py
python load_data.py
```

---

## Data Sources and Parameters

### Source 1: Hacker News (Algolia Search API)
- **URL:** http://hn.algolia.com/api/v1/search
- **Authentication:** None required
- **Method:** Keyword search (not random front page scraping)
- **Search queries:**
  - "AI jobs", "machine learning engineer hiring"
  - "AI layoffs", "automation replace jobs"
  - "AI skills demand", "data scientist jobs"
  - "prompt engineer", "software engineer AI"
- **Date filter:** Posts after 2022-01-01 (post-ChatGPT era)
- **Results per query:** 100
- **Rate limit handling:** 1.5s pause between queries

### Source 2: Google Trends (pytrends)
- **Authentication:** None required
- **Keywords tracked:**
  - "AI jobs"
  - "machine learning engineer"
  - "data scientist salary"
  - "prompt engineer"
  - "AI automation jobs"
- **Timeframe:** Last 5 years (weekly data points)
- **Geography:** Worldwide
- **Note:** Interest scores are relative (0-100), not absolute search volumes

### Source 3: Kaggle - Data Science Salaries 2025
- **Source:** https://www.kaggle.com/datasets/iamsouravbanerjee/data-science-salaries-2023
- **Records:** 93,597 job records
- **Coverage:** 2020-2025, global
- **Key columns:** work_year, job_title, experience_level, salary_in_usd,
  remote_ratio, company_location, company_size
- **Download:** Manual (place JSON in data/raw/)

---

## Assumptions

1. Hacker News post scores and comment counts are treated as proxies for
   community interest in AI labor market topics
2. Google Trends scores are relative within each query window; they show
   directional trends, not absolute search volumes
3. Salaries below $5,000 USD annually in the Kaggle dataset are assumed to
   be data entry errors and are removed
4. Missing Hacker News scores are filled with 0 (no votes = zero engagement,
   not truly missing data)
5. The Kaggle dataset covers global job postings but USD salary conversion
   may introduce minor inaccuracies for non-US roles
6. Reddit API was evaluated but excluded due to access policy restrictions
   introduced in 2023; Hacker News provides equivalent unstructured text data
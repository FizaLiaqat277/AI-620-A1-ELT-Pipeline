import pandas as pd

def load_kaggle_data():

    df = pd.read_json("data/raw/DataScience_salaries_2025.json")

    df.to_csv("data/processed/ai_jobs_processed.csv", index=False)
    df.to_json("data/processed/ai_jobs_processed.json", orient="records")

    return df

df = load_kaggle_data()

print(df.head())




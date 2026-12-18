
from pathlib import Path

import pandas as pd
import requests


class DataFetcher:

    def __init__(self):
        self.url = "https://disease.sh/v3/covid-19/countries"
        self.params = {}
        self.records_key = None
        self.rename = {}
        self.keep = ["country", "continent", "cases",
                     "deaths", "population"]
        self.must_have = ["cases", "continent"]
        self.raw_file = Path(__file__).resolve().parents[2] / "DATA" / "raw.csv"

    def get_data(self):
        try:
            response = requests.get(
                self.url, params=self.params, timeout=15
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as error:
            print("Could not get the data:", error)
            return None

    def make_table(self, data):
        records = data[self.records_key] if self.records_key else data
        return pd.json_normalize(records, sep="_")

    def tidy_data(self, df):
        df = df.rename(columns=self.rename)
        df = df[self.keep]
        df = df.dropna(subset=self.must_have)
        return df

    def save_data(self, df):
        self.raw_file.parent.mkdir(exist_ok=True, parents=True)
        df.to_csv(self.raw_file, index=False)
        print(f"Saved {len(df)} rows to {self.raw_file}")


if __name__ == "__main__":
    fetcher = DataFetcher()
    data = fetcher.get_data()

    if data is not None:
        table = fetcher.make_table(data)
        table = fetcher.tidy_data(table)
        print(table.head())
        fetcher.save_data(table)

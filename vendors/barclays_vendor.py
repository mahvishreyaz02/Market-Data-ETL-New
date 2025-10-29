import os
import pandas as pd
from datetime import datetime
from interfaces.base_vendor import BaseVendor
from helpers.data_fetcher import DataFetcher

"""
This module defines the BarclaysVendor class, which handles
fetching and transforming stock data from Barclays CSV files
"""


class BarclaysVendor(BaseVendor):
    """
    Implements the data processing pipeline for Barclays

    Fetches data from CSVs using DataFetcher and performs
    Barclays-specific transformations
    """

    def fetch_data(self, symbols: list[str] | None = None) -> None:
        """
        Fetches Barclays data based on provided symbols and date range

        Uses DataFetcher to load and filter CSVs, storing the
        result in self.raw_data

        Args:
            symbols: An optional list of stock symbols to fetch.
                If None, all symbols are fetched.
        """
        print("Fetching data from Barclays...")

        self.raw_data = DataFetcher.load_and_filter_csvs(
            data_path=os.path.join("data", "stocks"),
            start_date=self.start_date,
            end_date=self.end_date,
            symbols=symbols,
        )

        if not self.raw_data.empty:
            print(f"Barclays: Fetched {len(self.raw_data)} rows")
        else:
            print("Barclays: No data fetched")

    def transform_data(self) -> pd.DataFrame:
        """
        Transforms the raw Barclays data into the target format

        Calculates 'AvgPrice', renames columns, and adds
        'Source' and 'LoadTime'.

        Returns:
            A pandas DataFrame with the transformed data
        """
        if self.raw_data.empty:
            return pd.DataFrame()

        print("Transforming Barclays data...")
        df = self.raw_data.copy()
        df["AvgPrice"] = ((df["Open"] + df["Close"]) / 2).round(2)
        df.rename(
            columns={"Date": "TradeDate", "Volume": "TradedVolume"},
            inplace=True
        )
        df["Source"] = "Barclays"
        df["LoadTime"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self.transformed_data = df
        return self.transformed_data
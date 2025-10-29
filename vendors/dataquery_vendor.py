import os
import pandas as pd
from datetime import datetime
from interfaces.base_vendor import BaseVendor
from helpers.data_fetcher import DataFetcher
import numpy as np

"""
This module defines the DataQueryVendor class, which handles
fetching and transforming stock data.
"""


class DataQueryVendor(BaseVendor):
    """
    Implements the data processing pipeline for DataQuery

    Fetches data from CSVs using DataFetcher and performs
    DataQuery-specific transformations.
    """

    def fetch_data(self, symbols: list[str] | None = None) -> None:
        """
        Fetches DataQuery data based on provided symbols and date range.

        Uses DataFetcher to load and filter CSVs, storing the
        result in self.raw_data.

        Args:
            symbols: An optional list of stock symbols to fetch.
                If None, all symbols are fetched.
        """
        print("Fetching data from DataQuery...")

        self.raw_data = DataFetcher.load_and_filter_csvs(
            data_path=os.path.join("data", "stocks"),
            start_date=self.start_date,
            end_date=self.end_date,
            symbols=symbols,
        )

        if not self.raw_data.empty:
            print(f"DataQuery: Fetched {len(self.raw_data)} rows")
        else:
            print("DataQuery: No data fetched.")

    def transform_data(self) -> pd.DataFrame:
        """
        Transforms the raw DataQuery data into the target format.

        Calculates a 'HighVolumeFlag' based on the median volume
        and adds 'Source' and 'LoadTime'

        Returns:
            A pandas DataFrame with the transformed data.
        """
        if self.raw_data.empty:
            return pd.DataFrame()

        print("Transforming DataQuery data...")

        df = self.raw_data.copy()
        
        median_vol = df["Volume"].median()
        df["HighVolumeFlag"] = np.where(df["Volume"] > median_vol, "Yes", "No")
        
        df["Source"] = "DataQuery"
        df["LoadTime"] = datetime.now().strftime("%Y-m-d %H:M:S")

        self.transformed_data = df
        return self.transformed_data
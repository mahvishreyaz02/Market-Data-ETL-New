from abc import ABC, abstractmethod
import pandas as pd


class BaseVendor(ABC):
    """
    An abstract base class for data vendors

    Defines a standard interface (fetch, transform, load) for
    handling data from different vendors
    """

    def __init__(
        self,
        vendor_name: str,
        interface_name: str,
        start_date: str,
        end_date: str
    ):
        """
        Initializes the BaseVendor

        Args:
            vendor_name: The name of the data vendor (e.g., "Barclays")
            interface_name: The name of the data interface type
            start_date: The start date for data fetching
            end_date: The end date for data fetching
        """
        self.vendor_name = vendor_name
        self.interface_name = interface_name
        self.start_date = start_date
        self.end_date = end_date
        self.raw_data = pd.DataFrame()
        self.transformed_data = pd.DataFrame()

    @abstractmethod
    def fetch_data(self, symbols: list[str] | None = None) -> None:
        """
        Abstract method to fetch raw data from the source

        This method populates the self.raw_data DataFrame

        Args:
            symbols: Optional list of symbols to fetch. If None,
                fetch all files.
        """
        pass

    @abstractmethod
    def transform_data(self) -> pd.DataFrame:
        """
        Abstract method to transform raw data

        This method uses self.raw_data, perform transformations,
        and store the result in self.transformed_data

        Returns:
            A pandas DataFrame containing the transformed data.
        """
        pass

    def load_data(self, output_path: str):
        """
        Saves the transformed data to a CSV file 

        Args:
            output_path: The file path to save the CSV
        """
        if not self.transformed_data.empty:
            self.transformed_data.to_csv(output_path, index=False)
            print(f"Data successfully saved to {output_path}")
        else:
            print("No transformed data to save")
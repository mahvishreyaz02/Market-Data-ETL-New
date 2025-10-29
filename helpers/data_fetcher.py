import os
import pandas as pd
from utils.logger import get_logger

logger = get_logger()


class DataFetcher:
    """A helper class for fetching and filtering data from CSV files."""

    @staticmethod
    def load_and_filter_csvs(
        data_path: str,
        start_date: str,
        end_date: str,
        symbols: list[str] | None = None,
    ) -> pd.DataFrame:
        """
        Loads CSV files from a directory, filters by symbol and date.

        If no symbols are provided, it loads all files. It filters
        the combined data by the specified date range.

        Args:
            data_path: The directory path containing stock CSV files.
            start_date: The start date for filtering (YYYY-MM-DD).
            end_date: The end date for filtering (YYYY-MM-DD).
            symbols: A list of stock symbols to load. If None,
                all files are loaded.
        
        *This method uses batch-concatenation for speed*
        """
        if not os.path.isdir(data_path):
            logger.error(f"Data directory not found at: {data_path}")
            return pd.DataFrame()

        all_files = [
            f for f in os.listdir(data_path) if f.upper().endswith(".CSV")
        ]
        all_symbols_map = {
            f.upper().replace(".CSV", ""): f for f in all_files
        }
        
        files_to_load = []
        
        # Case 1: Specific symbols are requested
        if symbols:
            missing_symbols = []
            for sym in symbols:
                upper_sym = sym.upper()
                if upper_sym in all_symbols_map:
                    files_to_load.append(all_symbols_map[upper_sym])
                else:
                    missing_symbols.append(sym)
            
            if missing_symbols:
                logger.warning(
                    "Symbols not found and will be skipped: %s",
                    missing_symbols
                )

        # Case 2: No symbols requested, get all files
        else:
            if len(all_files) > 0:
                files_to_load = all_files

        if not files_to_load:
            logger.warning(
                "No files to load. Dir empty"
            )
            return pd.DataFrame()


        
        # This list will hold the BATCHES (which are DataFrames)
        master_dfs_list = []
        
        # This list will hold the DFs for the CURRENT batch
        current_batch_dfs = []
        
        # Process 500 files at a time
        BATCH_SIZE = 500
        
        logger.info(f"Starting reading of {len(files_to_load)} files in batches of {BATCH_SIZE}...")

        for i, file in enumerate(files_to_load):
            symbol = file.upper().replace(".CSV", "")
            try:
                file_path = os.path.join(data_path, file)
                
                #Using a faster CSV engine
                df = pd.read_csv(file_path, engine="pyarrow") 
                
                df["Symbol"] = symbol
                current_batch_dfs.append(df)
                
                #Process a batch when it's full (500 files in DF)
                if (i + 1) % BATCH_SIZE == 0:
                    logger.info(f"Concatenating batch {len(master_dfs_list) + 1}...")
                    master_dfs_list.append(pd.concat(current_batch_dfs, ignore_index=True))

                    current_batch_dfs = [] # Reseting the batch

            except Exception as e:
                logger.error(
                    "Could not process file: %s. Error: %s", file, e
                )
        
        # Adding any remaining files
        if current_batch_dfs:
            logger.info("Concatenating final batch...")
            master_dfs_list.append(pd.concat(current_batch_dfs, ignore_index=True))

        if not master_dfs_list:
            logger.warning("No data was loaded")
            return pd.DataFrame()

        # Concatenating 12 DFs instead of 6,000
        logger.info("Concatenating all batches...")
        combined_df = pd.concat(master_dfs_list, ignore_index=True)


        try:
            combined_df['Date'] = pd.to_datetime(combined_df['Date'])
            start_date_dt = pd.to_datetime(start_date)
            end_date_dt = pd.to_datetime(end_date)
            
            mask = (combined_df['Date'] >= start_date_dt) & (combined_df['Date'] <= end_date_dt)
                   
            return combined_df.loc[mask].copy()
        except Exception as e:
            logger.error(
                "Error filtering dates. Check format. Error: %s", e
            )
            return pd.DataFrame()
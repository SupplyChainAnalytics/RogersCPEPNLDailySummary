import time
import os
import pandas as pd
import openpyxl
from io import BytesIO

# Get just the file name without the path
CURRENT_FILE_NAME = os.path.basename(__file__)

def get_latest_file(download_dir, expected_file_name):
    files = [
        os.path.join(download_dir, f) 
        for f in os.listdir(download_dir) 
        if os.path.isfile(os.path.join(download_dir, f)) and expected_file_name in f
    ]
    files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
    return files[0] if files else None

def get_downloaded_file_path(download_dir, expected_file_name, logger):
    while True:
        latest_file_full_path = get_latest_file(download_dir, expected_file_name)
        if latest_file_full_path:
            logger.log_info("get downloaded file path: {latest_file_full_path}", CURRENT_FILE_NAME)
            return latest_file_full_path
        time.sleep(1)

def read_excel(file_path, logger, sheet_name=None):
    try:
        # Open the Excel file to ensure it's properly closed after reading
        with pd.ExcelFile(file_path, engine='openpyxl') as xls:
            # Read with dtype=str to ensure all fields are strings
            df = pd.read_excel(xls, sheet_name=sheet_name, dtype=str, skiprows=1)

        # Clean column names (replace non-alphanumeric characters with "_")
        df.columns = df.columns.str.replace(r'\W+', '_', regex=True)

        logger.log_info("read excel completed", file_path)

        return df
    
    except Exception as e:
        logger.log_error(f"Error reading Excel file: {e}", file_path)
        return None

#***************************************************************************************************************************************************

def get_earliest_file(directory, prefix):
    """
    Returns the full path of the earliest (oldest) file in the specified directory,
    filtering only files that start with the given prefix.
    
    Parameters:
        directory (str): The directory to scan for files.
        prefix (str): The filename prefix to filter
    
    Returns:
        str: Full path of the earliest file, or None if no matching files are found.
    """
    try:
        # Get all matching files in the directory
        files = [
            os.path.join(directory, f) for f in os.listdir(directory) 
            if os.path.isfile(os.path.join(directory, f)) and f.startswith(prefix)
        ]
        
        if not files:
            return None  # No matching files found
        
        # Get the earliest file based on creation time
        earliest_file = min(files, key=os.path.getctime)
        return earliest_file
    
    except Exception as e:
        print(f"Error: {e}")
        return None

def unmatched_tabs(excel_path, sql_table_list, logger):
    try:
        logger.log_info(f"Opening Excel file: {excel_path}", excel_path)

        # Use 'with' to ensure the file is closed after reading
        with pd.ExcelFile(excel_path) as xls:
            excel_sheets = xls.sheet_names  # Retrieve sheet names

        # Find missing tables
        unmatched_tabs = [sheet for sheet in excel_sheets if sheet not in sql_table_list]

        if unmatched_tabs:
            logger.log_warning(f"Missing tables in Excel: {unmatched_tabs}", excel_path)
        else:
            logger.log_info("All tables are present in the Excel file", excel_path)

        return unmatched_tabs

    except Exception as e:
        logger.log_error(f"Error reading Excel file: {str(e)}", excel_path)
        return None

def missing_tabs(excel_path, sql_table_list, logger):
    try:
        logger.log_info(f"Opening Excel file: {excel_path}", excel_path)

        # Use 'with' to ensure the file is closed after reading
        with pd.ExcelFile(excel_path) as xls:
            excel_sheets = xls.sheet_names  # Retrieve sheet names

        # Find missing tables
        missing_tables = [table for table in sql_table_list if table not in excel_sheets]

        if missing_tables:
            logger.log_warning(f"Missing tabs in Excel: {missing_tables}", excel_path)
        else:
            logger.log_info("All tables are present in the Excel file", excel_path)

        return missing_tables

    except Exception as e:
        logger.log_error(f"Error reading Excel file: {str(e)}", excel_path)
        return None    

def get_list_of_excel_sheets(excel_path, logger):
    try:
        # Use 'with' to ensure the file is closed after reading
        with pd.ExcelFile(excel_path) as xls:
            excel_sheets = xls.sheet_names

        return excel_sheets

    except Exception as e:
        logger.log_error(f"Error reading Excel file: {str(e)}", excel_path)
        return None
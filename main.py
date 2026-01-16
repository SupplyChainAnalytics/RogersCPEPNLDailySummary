from selenium import webdriver
from utils.sharepoint import login_to_sharepoint, sort_by_modified_date, find_and_download_file
from config.config_loader import load_config
from credentials.credentials_loader import load_credentials
import os
from utils.file.file import missing_tabs, unmatched_tabs,read_excel, get_list_of_excel_sheets
import shutil 
from utils.logger.log import Logger
import traceback
from utils.file.kill_excel_process import close_excel
from utils.database.db_operations import get_staging_tables,insert_dataframe_to_sql,Transfer_Data_From_staging_to_dbo
from datetime import datetime
import glob

# Get just the file name without the path
CURRENT_FILE_NAME = os.path.basename(__file__)

def main():
    config = load_config()
    credentials = load_credentials()

    logger = Logger(config['ProcessName'])
    logger.log_info("Application started", CURRENT_FILE_NAME)

    try:
        
        #Source data folder path
        source_data_folder_path = config['SourceDataFolderPath']

        #File name prefix
        prefix = config['FileNamePrefix']

        # Get list of files that match the prefix
        files = glob.glob(os.path.join(source_data_folder_path, f"{prefix}*"))

        if files:
            # Sort files by creation/modification time (oldest to newest)
            files.sort(key=os.path.getctime)    

            # Process files in order (Oldest to newest)
            for file in files:
                #************************************************************
                print(f"Processing: {file}")
                #************************************************************

                MissingTabs = missing_tabs(file, get_staging_tables(logger), logger)
                if MissingTabs:
                    #*******************************************************************************************
                    print(f"Missing tabs: {MissingTabs}")
                    logger.log_warning(f"Missing tabs: {file} - {MissingTabs}", CURRENT_FILE_NAME)
                    #*******************************************************************************************    

                #This ensure that there is a table for each tab in the source file, so the data can be fully processed
                MissingTables = unmatched_tabs(file, get_staging_tables(logger), logger)

                if not MissingTables:  # If the list is empty
                    #**********************************************************************
                    print("No differences found. Proceeding with the next steps...")
                    #**********************************************************************
                    
                    # Extract file name without path and extension
                    file_name = os.path.splitext(os.path.basename(file))[0]
                    
                    #Get lis of Excel file tabs name
                    file_sheets = get_list_of_excel_sheets(file,logger)

                    for sheet in file_sheets:                        
                        # Insert data into staging table
                        insert_dataframe_to_sql(read_excel(file, logger, sheet),f'[{config['StagingSchema']}].[{sheet}]', logger,file_name)

                    #Upload dbo table with the data in staging table 
                    Transfer_Data_From_staging_to_dbo(file_name,config['ProcessName'],config['USP_DataTransferFromStagingToDBO'],logger)
                
                    #Move the file to the archive folder
                    #define archive folder
                    archive_folder_path = config['ArchiveFolderPath']
                    filename = os.path.basename(file)
                    archive = os.path.join(archive_folder_path, filename)
                    # move file from source folder to archive folder             
                    shutil.move(file, archive)

                else:
                    #***************************************************************************************************************************************
                    print(f"Differences between source file tabs and DB staging tables: {MissingTables}")
                    logger.log_error(f"Differences between source file tabs and DB staging tables: {file} {MissingTables}", CURRENT_FILE_NAME, stack_trace)
                    #***************************************************************************************************************************************

        else:
            #****************************************************************************************
            print(f'No {config['FileNamePrefix']} files available')
            logger.log_warning(f'No {config['FileNamePrefix']} files available', CURRENT_FILE_NAME)
            #****************************************************************************************

    except Exception as e:
         # Capture the stack trace and add it to stack_trace
        print(e)
        stack_trace = traceback.format_exc()
        logger.log_error(str(e), CURRENT_FILE_NAME, stack_trace)
    
    finally:
        print('Completed')
        logger.log_info("Application ended", CURRENT_FILE_NAME)

if __name__ == "__main__":
    main()

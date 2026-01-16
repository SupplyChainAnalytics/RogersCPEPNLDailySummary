import pyodbc
from utils.database.connection_string import generate_connection_string
from utils.logger.log import Logger
import os
import pandas as pd
import math
from config.config_loader import load_config

# Get just the file name without the path
CURRENT_FILE_NAME = os.path.basename(__file__)

CONNECTION_STRING = generate_connection_string()

def truncate_staging_table(table_name, logger):
    conn = None
    cursor = None
    
    try:
        conn = pyodbc.connect(CONNECTION_STRING)
        cursor = conn.cursor()
        
        # Truncate the table before inserting new data
        truncate_query = f"TRUNCATE TABLE {table_name}"
        cursor.execute(truncate_query)
        conn.commit()
        logger.log_info(f"Table, {table_name} is truncated", CURRENT_FILE_NAME)

    except Exception as e:
        if conn is not None:
            conn.rollback()  # Rollback in case of error
        logger.log_error(f"Error truncate {table_name}: {str(e)}", CURRENT_FILE_NAME)
        raise
    
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


def insert_data_to_staging_table(rows, columns, table_name, file_name, logger):
    conn = None
    cursor = None
    
    try:
        conn = pyodbc.connect(CONNECTION_STRING)
        cursor = conn.cursor()

        # Ensure all column names are strings and remove spaces
        columns = [str(col).replace(" ", "") for col in columns]

        # Add 'JobExecutionId' to columns list
        columns.append('JobExecutionId')

        # Prepare the insert statement
        insert_query = f"INSERT INTO {table_name} ({','.join([f'[{col}]' for col in columns])}) VALUES ({','.join(['?' for _ in columns])})"
               
        # Convert all row values to strings
        rows_to_insert = [tuple(map(str, row)) + (str(logger.job_execution_id),) for row in rows]

        # Insert rows using executemany
        cursor.executemany(insert_query, rows_to_insert)
        logger.log_info(f"Inserting into {table_name} is completed", file_name)

        conn.commit()
        logger.log_info(f"Commit for table, {table_name} is completed", file_name)

    except Exception as e:
        if conn is not None:
            conn.rollback()  # Rollback in case of error
        logger.log_error(f"Error inserting data into {table_name}: {str(e)}", file_name)
        raise

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()


def execute_stored_procedure(procedure_name, logger, *params):
    conn = None
    cursor = None
    
    try:
        conn = pyodbc.connect(CONNECTION_STRING)
        cursor = conn.cursor()

        # Prepare the EXEC statement with parameter placeholders
        placeholders = ', '.join('?' * len(params)) if params else ''
        stored_procedure = f"EXEC {procedure_name} {placeholders}"

        # Execute the stored procedure with parameters
        logger.log_info(f"Param: {params}", CURRENT_FILE_NAME)
        cursor.execute(stored_procedure, params)
        logger.log_info(f"Executing stored procedure: {procedure_name}", CURRENT_FILE_NAME)
        
        conn.commit()
        logger.log_info(f"Commit for SP, {procedure_name} is completed", CURRENT_FILE_NAME)

    except Exception as e:
        if conn is not None:
            conn.rollback()  # Rollback in case of error
        logger.log_error(f"Error executing stored procedure {procedure_name}: {str(e)}", CURRENT_FILE_NAME)
        raise

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

#*************************************************************************************************************************

def get_staging_tables(logger):
    config = load_config()
    conn = None
    cursor = None
    
    try:
        conn = pyodbc.connect(CONNECTION_STRING)
        cursor = conn.cursor()
        
        query = f"""
            SELECT TABLE_NAME 
            FROM INFORMATION_SCHEMA.TABLES 
            WHERE TABLE_SCHEMA = '{config['StagingSchema']}'
        """
        
        cursor.execute(query)
        tables = [row.TABLE_NAME for row in cursor.fetchall()]
        
        logger.log_info(f"Retrieved {len(tables)} tables from [{config['StagingSchema']}] schema", CURRENT_FILE_NAME)
        return tables
    
    except Exception as e:
        logger.log_error(f"Error retrieving tables from Staging schema: {str(e)}", CURRENT_FILE_NAME)
        raise
    
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None:
            conn.close()

def ProcessValuesForSQL_Original(value):
    if isinstance(value, (int, float, complex)):
        if math.isnan(value): 
            return "NULL"
        else: 
            return "'"+str(value)+"'"
    elif isinstance(value, str):
        if value == None: 
            return "NULL"
        else: 
            return "'"+ value.replace("'","''") +"'"
    else:
        return "'Code Error - ProcessValuesForSQL function'"




def insert_dataframe_to_sql(df, table_name, logger,file_name):
    #******************************************************************************
    print(f'inserting to staging: {table_name}')
    #******************************************************************************

    #Prepare file_name value to be inserted in sql server db 
    file_name = f"'{file_name}'"

    def process_value_old(value):
        if value is None or (isinstance(value, float) and math.isnan(value)):
            return "NULL"
        elif isinstance(value, (int, float, complex)):
            return f"'{value}'"
        elif isinstance(value, str):
            return f"'{value.replace("'", "''")}'"
        else:
            return "'Code Error - process_value function'"
    
    def process_value(val):
        """Prepare a value for database insert (None becomes NULL)."""
        if val is None or (isinstance(val, float) and math.isnan(val)):
            return None
        return val

    try:

        logger.log_info("Uploading Data to CTDI DB", CURRENT_FILE_NAME)
        
        # Open connection
        cnxn = pyodbc.connect(CONNECTION_STRING)
        cursor = cnxn.cursor()
        cursor.fast_executemany = True

        # Truncate the table before inserting new data
        truncate_query = f"TRUNCATE TABLE {table_name}"
        cursor.execute(truncate_query)
        cnxn.commit()

        # Prepare insert query and values
        columns = df.columns.tolist()
    
        if columns == ['Report_Status']:
            print(f'Error: in source data {table_name} ')
        else:        
            placeholders = ', '.join(['?'] * len(columns))
            insert_query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"

            # Process data for executemany
            data = [tuple(process_value(val) for val in row) for row in df.itertuples(index=False, name=None)]

            if data != []:
                # Bulk insert
                cursor.executemany(insert_query, data)
                cnxn.commit()
                print(f"Inserted {len(data)} rows into {table_name}.")
            else:
                print(f'No data in [{table_name}]')

    except Exception as e:
        logger.log_error(f"Error uploading data to CTDI DB: {str(e)}", CURRENT_FILE_NAME)
        raise
    
    finally:
        if cursor is not None:
            cursor.close()
        if cnxn is not None:
            cnxn.close()

def Transfer_Data_From_staging_to_dbo(file_name,process_name,usp,logger):
    config = load_config()

    try:
        cnxn = pyodbc.connect(CONNECTION_STRING)
        cursor = cnxn.cursor()

         # Upload data from staging to dbo 
        Insert_query = f"""EXEC {usp}
                            @ProcessName = '{process_name}',
                            @FileName = '{file_name}'; """
        cursor.execute(Insert_query)
        cnxn.commit()

    except Exception as e:
        logger.log_error(f"Error transfering data from staging to dbo: {str(e)}", CURRENT_FILE_NAME)
        print(f'{file_name}: {Insert_query}')
        raise
import pyodbc
from datetime import datetime
from utils.database.connection_string import generate_connection_string

"""
- DEBUG: Detailed information, typically used for diagnosing problems. It’s the lowest level of severity.
- INFO: General information about the program's operation, such as progress updates and informational messages.
- WARNING: Indicates a potential problem or a situation that could lead to an issue but isn’t necessarily an error.
- ERROR: Represents a more serious problem that has caused part of the program to fail.
- CRITICAL: A very serious error that has caused the program to stop functioning entirely.

Log Levels in the Logging Module:
    DEBUG: logging.debug('Detailed debug information')
    INFO: logging.info('General information')
    WARNING: logging.warning('Warning message')
    ERROR: logging.error('Error message')
    CRITICAL: logging.critical('Critical error message')
"""

class Logger:
    def __init__(self, application_name):
        self.connection_string = generate_connection_string()
        self.connection = pyodbc.connect(self.connection_string)
        self.cursor = self.connection.cursor()
        self.job_execution_id = self._generate_job_execution_id()  # Call once and store
        self.application_name = application_name

    def _generate_job_execution_id(self):
        try:
            query = "SELECT MAX(JobExecutionId) FROM dbo.Logs"
            self.cursor.execute(query)
            max_job_execution_id = self.cursor.fetchone()[0]

            if max_job_execution_id:
                return max_job_execution_id + 1
            else:
                return 1
        except Exception as e:
            self.log_error(f"Error retrieving next JobExecutionId: {str(e)}", "Logger")
            raise

    def _log(self, log_level, message, source, stack_trace=None):
        timestamp = datetime.now()
        query = """
        INSERT INTO dbo.logs (JobExecutionId, Application, Timestamp, LogLevel, Message, Source, StackTrace)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        self.cursor.execute(query, (self.job_execution_id, self.application_name, timestamp, log_level, message, source, stack_trace))
        self.connection.commit()

    def log_debug(self, message, source, stack_trace=None):
        self._log('DEBUG', message, source, stack_trace)

    def log_info(self, message, source, stack_trace=None):
        self._log('INFO', message, source, stack_trace)

    def log_warning(self, message, source, stack_trace=None):
        self._log('WARNING', message, source, stack_trace)

    def log_error(self, message, source, stack_trace=None):
        self._log('ERROR', message, source, stack_trace)

    def log_critical(self, message, source, stack_trace=None):
        self._log('CRITICAL', message, source, stack_trace)

    def close(self):
        self.cursor.close()
        self.connection.close()

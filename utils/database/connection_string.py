from config.config_loader import load_config
from credentials.credentials_loader import load_credentials

def generate_connection_string():
    config = load_config()
    credentials = load_credentials()

    connection_string = (
        f"DRIVER={config['database']['driver']};"
        f"SERVER={config['database']['server']};"
        f"DATABASE={config['database']['database']};"
        f"UID={credentials['database']['username']};"
        f"PWD={credentials['database']['password']};"
        f"Trusted_Connection=no;"
    )
    return connection_string

import json
import os

def load_config():
    config_path = os.path.join(os.path.dirname(__file__), 'config.json') # prod
    with open(config_path) as config_file:
        return json.load(config_file)


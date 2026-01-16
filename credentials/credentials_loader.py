import sys

def load_credentials():
     # Add the directory to the system path so Python can find the credential modules
    credentials_dir = r'C:/00_AutomationHub/00_Credentials/'
    sys.path.append(credentials_dir)

    # Import the required credentials modules dynamically
    import SCP_DB_ServiceAccount
    import ServiceAccount_LAN_Credential
    
    # Create a combined credentials structure
    combined_credentials = {
        "email": ServiceAccount_LAN_Credential.login["email"],
        "password": ServiceAccount_LAN_Credential.login["password"],
        "database": {
            "username": SCP_DB_ServiceAccount.login["username"],
            "password": SCP_DB_ServiceAccount.login["password"]
        }
        }

    

    return combined_credentials
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import os

# Get just the file name without the path
CURRENT_FILE_NAME = os.path.basename(__file__)

def login_to_sharepoint(driver, credentials, logger, url):
    logger.log_info("login to sharepoint start", CURRENT_FILE_NAME)

    driver.get(url)
    
    time.sleep(1)
    # Enter email
    email_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "loginfmt"))
    )
    email_input.send_keys(credentials['email'])
    email_input.send_keys(Keys.RETURN)  
    
    email_password = credentials['password']
    time.sleep(1)
    # Enter password
    password_input = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "passwd"))
    )
    password_input.send_keys(email_password)
    password_input.send_keys(Keys.RETURN)
    
    time.sleep(2)
    # Click login button
    login_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.ID, "idSIButton9"))
    )
    login_button = driver.find_element(By.ID, "idSIButton9")
    driver.execute_script("arguments[0].scrollIntoView();", login_button)
    login_button.click()

    # Wait for the page to load completely
    WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.CLASS_NAME, "ms-List-cell"))
    )
    logger.log_info("login to sharepoint completed", CURRENT_FILE_NAME)


def sort_by_modified_date(driver, config, logger):
    logger.log_info("sort by modified date start", CURRENT_FILE_NAME)

    modified_header = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.XPATH, config['sharepoint']['modified_header_xpath']))
    )
    modified_header = driver.find_element(By.XPATH, config['sharepoint']['modified_header_xpath'])
    modified_header.click()

    time.sleep(1)
    newer_to_older_option = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.XPATH, config['sharepoint']['newer_to_older_xpath']))
    )
    newer_to_older_option = driver.find_element(By.XPATH, config['sharepoint']['newer_to_older_xpath'])
    newer_to_older_option.click()

    logger.log_info("sort by modified date completed", CURRENT_FILE_NAME)


def find_and_download_file(driver, config, logger, file_name):
    logger.log_info("download file from sharepoint start", CURRENT_FILE_NAME)

    dynamic_xpath = f"//button[text()='{file_name}']"

    time.sleep(1)
    # Find the file button
    file_button = WebDriverWait(driver, 30).until(
        EC.presence_of_element_located((By.XPATH, dynamic_xpath))
    )

    # Right-click on the button
    actions = ActionChains(driver)
    actions.context_click(file_button).perform()

    time.sleep(1)
    # Find and click the "Download" button
    download_button = WebDriverWait(driver, 20).until(
        EC.element_to_be_clickable((By.XPATH, config['sharepoint']['download_button_xpath']))
    )
    download_button.click()

    # Wait for the file to be prepared for download
    time.sleep(5)
    
    logger.log_info("download file from sharepoint completed", CURRENT_FILE_NAME)

    return os.path.splitext(file_name)[0]

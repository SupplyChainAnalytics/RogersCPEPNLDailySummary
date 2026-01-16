1. Create package requirements file in local 
	```
    py -m pip freeze > requirements.txt
    ```
2. Move python files from local to the server
3. Create an environment in server
    ```
	py -m venv venv
    ```
4. Activate environment in server
    ```
    venv\Scripts\activate
    ```
5. Install packages in server
    ```
    py -m pip install -r requirements.txt
    ```
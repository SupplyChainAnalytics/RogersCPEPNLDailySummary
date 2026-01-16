@echo off

REM Set the root folder and log file path
set ROOTFOLDER=C:\00_AutomationHub\02_ProductionCodeHub\CTDI_PNL_Daily\RogersCPEPNLDailySummary\

REM Set the log directory and log file name
set LOGDIR=%ROOTFOLDER%\Logs
set hour=%time:~0,2%
if "%hour:~0,1%" == " " set hour=0%hour:~1,1%
set LOGFILE=%LOGDIR%\log_%date:~-4%%date:~4,2%%date:~7,2%_%hour%%time:~3,2%%time:~6,2%.txt

REM Ensure the log directory exists
if not exist "%LOGDIR%" mkdir "%LOGDIR%"

REM Set the path to your virtual environment
set VENV_DIR=%ROOTFOLDER%\Code\venv

echo Starting... >> %LOGFILE%

REM Activate the virtual environment
call "%VENV_DIR%\Scripts\activate.bat"  >> %LOGFILE% 2>&1

if errorlevel 1 (
    echo Error: Failed to activate virtual environment. >> %LOGFILE%
    echo Check the path to your virtual environment and try again. >> %LOGFILE%
    exit /b 1
)

echo Run Python Code... >> %LOGFILE%

REM Run the Python script and redirect output to the log file
python "%ROOTFOLDER%\Code\main.py" >> %LOGFILE% 2>&1
if errorlevel 1 (
    echo Error: Python script execution failed. >> %LOGFILE%
    exit /b 1
)

REM Deactivate the virtual environment (optional)
deactivate

REM Display the log file path
echo Log saved to %LOGFILE%

REM Pause to keep the command window open
REM pause

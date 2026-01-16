import psutil

def close_excel():
    for proc in psutil.process_iter(['pid', 'name']):
        if proc.info['name'] == 'EXCEL.EXE':
            try:
                proc.kill()
                print(f"Terminated process ID: {proc.info['pid']}")
            except psutil.NoSuchProcess:
                print(f"Process ID: {proc.info['pid']} no longer exists")


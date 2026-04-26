import os
import datetime
import subprocess

BACKUP_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "backup")
LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")

def create_registry_backup():
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR)
        
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filepath = os.path.join(BACKUP_DIR, f"registry_{timestamp}.reg")
    
    # Przykładowy backup HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection
    # To jest demonstracyjny backup dla telemetrii, w pełnej wersji byłoby więcej kluczy
    cmd = ["reg", "export", r"HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection", filepath, "/y"]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="ignore")
    
    if result.returncode == 0:
        return True, filepath
    return False, result.stderr

def log_action(msg):
    if not os.path.exists(LOGS_DIR):
        os.makedirs(LOGS_DIR)
    log_path = os.path.join(LOGS_DIR, "windows_debloat.log")
    with open(log_path, "a", encoding="utf-8") as f:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {msg}\n")

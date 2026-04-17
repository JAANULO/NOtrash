import subprocess
import os
import datetime
import sys

def create_backup(device_id, backup_dir="backup"):
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
        
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filepath = os.path.join(backup_dir, f"packages_{timestamp}.txt")
    
    cmd = ["adb", "-s", device_id, "shell", "pm", "list", "packages", "-f"]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    if result.returncode == 0:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(result.stdout)
        return True, filepath
    return False, result.stderr

def restore_backup(filepath):
    print("Przywracanie całych backupów z automatu poprzez adb bywa skomplikowane bez roota (install-existing).")
    print(f"Dane odczytywane z: {filepath}")
    # Wczytuje przykładowo pakiety - wymaga implementacji zależnej od logiki
    return True

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--restore", help="Zainstaluj ponownie pakiety bazując na backupie.", type=str)
    args = parser.parse_args()
    
    if args.restore:
        restore_backup(args.restore)

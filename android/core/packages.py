import subprocess

def uninstall_package(device_id, package_id):
    try:
        # pm uninstall --user 0
        cmd = ["adb", "-s", device_id, "shell", "pm", "uninstall", "--user", "0", package_id]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if "Success" in result.stdout:
            return True, "Usunięto pomyślnie"
        else:
            return False, result.stderr or result.stdout
    except Exception as e:
        return False, str(e)

def disable_package(device_id, package_id):
    try:
        # pm disable-user --user 0
        cmd = ["adb", "-s", device_id, "shell", "pm", "disable-user", "--user", "0", package_id]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if "disabled-user" in result.stdout or "disabled" in result.stdout:
            return True, "Wyłączono pomyślnie"
        else:
            return False, result.stderr or result.stdout
    except Exception as e:
        return False, str(e)

def remove_bloatware(device_id, package_id):
    # Domyślnie próbuje uninstall, jak nie to disable
    success, msg = uninstall_package(device_id, package_id)
    if success:
        return True, f"Odinstalowano: {package_id}"
    
    # Próba wyłączenia
    disable_success, disable_msg = disable_package(device_id, package_id)
    if disable_success:
        return True, f"Wyłączono (zamiast usunięcia): {package_id}"
    
    return False, f"Błąd: {msg} | {disable_msg}"

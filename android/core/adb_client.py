import subprocess

def is_adb_available():
    try:
        subprocess.run(["adb", "--version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def get_connected_devices():
    if not is_adb_available():
        return []
    result = subprocess.run(["adb", "devices"], stdout=subprocess.PIPE, text=True)
    lines_raw = result.stdout.strip().split("\n")
    if len(lines_raw) < 2:
        return []
    lines = lines_raw[1:]
    devices = []
    for line in lines:
        if "device" in line and "unauthorized" not in line and "offline" not in line:
            parts = line.split("\t")
            if len(parts) >= 1:
                devices.append(parts[0])
    return devices

def get_oem_packages(device_id):
    """Pobiera i filtruje listę pakietów wykluczając bezpieczne/OS systemowe paczki"""
    if not device_id:
        return []
        
    cmd = ["adb", "-s", device_id, "shell", "pm", "list", "packages"]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    if result.returncode != 0:
        return []
        
    all_packages = result.stdout.strip().replace("package:", "").split("\n")
    
    # Przykładowy filtr bezpiecznych systemowych
    safe_prefixes = (
        "com.android.",
        "android",
        "com.google.",
        "com.qualcomm.",
        "com.sec.android."  # częściowo można to usunąć przez OEM, ale dla bezp. wykluczamy
    )
    
    filtered = []
    for pkg in all_packages:
        pkg = pkg.strip()
        if not pkg: continue
        
        # Filtrowanie bezpiecznych pakietów systemowych
        is_safe = False
        for prefix in safe_prefixes:
            if pkg.startswith(prefix):
                is_safe = True
                break
                
        if not is_safe:
            filtered.append({"id": pkg, "name": pkg})
            
    return filtered

import subprocess

def stop_service(service_name, dry_run=False):
    if dry_run:
        return True, f"[DRY-RUN] Zatrzymano i wyłączono usługę: {service_name}"
        
    cmd = ["powershell", "-NoProfile", "-Command", f"Stop-Service -Name {service_name} -Force; Set-Service -Name {service_name} -StartupType Disabled"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
        if result.returncode == 0:
            return True, f"Wyłączono usługę: {service_name}"
        return False, f"Błąd wyłączania usługi {service_name}: {result.stderr}"
    except Exception as e:
        return False, f"Wyjątek: {str(e)}"

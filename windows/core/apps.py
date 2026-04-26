import subprocess

def remove_app(app_id, dry_run=False, hard_remove=False):
    """Zdejmuje paczkę przy użyciu natywnych rozwiązań platformy UWP"""
    if dry_run:
        msg = f"[DRY-RUN] Usunięto aplikację (UWP): {app_id}"
        if hard_remove: msg += " z flagą obrazu (Provisioned)."
        return True, msg
        
    cmd_core = f"Get-AppxPackage -AllUsers -Name '{app_id}' | Remove-AppxPackage -AllUsers;"
    if hard_remove:
        # Dodaje rurociag Provisioned do niszcznia pliku na obrazie ISO zamontowanym w WIM (dla nowych kont uzytkownikow)
        cmd_core += f" Get-AppxProvisionedPackage -Online | Where-Object DisplayName -eq '{app_id}' | Remove-AppxProvisionedPackage -Online"
        
    cmd = ["powershell", "-NoProfile", "-Command", cmd_core]
    
    try:
        # Zwiększamy timeout ze względu na podwójne obciążenie dla flagi hard_remove
        timeout_val = 120 if hard_remove else 60
        result = subprocess.run(cmd, capture_output=True, text=True, errors="ignore", timeout=timeout_val)
        if result.returncode == 0:
            return True, f"Usunięto pomyślnie z zasobów appx: {app_id}"
        else:
            return False, f"Błąd usuwania aplikacji {app_id}: {result.stderr or result.stdout}"
    except subprocess.TimeoutExpired:
        return False, f"Przekroczono limit czasu usunięcia aplikacji: {app_id}"
    except Exception as e:
        return False, f"Wyjątek dla pliku: {str(e)}"

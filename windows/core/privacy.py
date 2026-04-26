import subprocess

def modify_registry(reg_path, key_name, value, reg_type="DWord", dry_run=False):
    if dry_run:
        return True, f"[DRY-RUN] Zmodyfikowano rejestr: {key_name} = {value}"
        
    cmd = ["powershell", "-NoProfile", "-Command", f"If (!(Test-Path '{reg_path}')) {{ New-Item -Path '{reg_path}' -Force | Out-Null }}; Set-ItemProperty -Path '{reg_path}' -Name '{key_name}' -Value {value} -Type {reg_type}"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
        if result.returncode == 0:
            return True, f"Blokada systemowa: {key_name} ustawiono pomyślnie."
        return False, f"Błąd wyłączenia opcji: {result.stderr}"
    except Exception as e:
        return False, f"Wyjątek: {str(e)}"

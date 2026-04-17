import subprocess

def disable_telemetry(target, dry_run=False):
    if dry_run:
        return True, f"[DRY-RUN] Wyłączono funkcję prywatności: {target}"
        
    if target == "AllowTelemetry":
        cmd = ["powershell", "-NoProfile", "-Command", "Set-ItemProperty -Path 'HKLM:\\SOFTWARE\\Policies\\Microsoft\\Windows\\DataCollection' -Name 'AllowTelemetry' -Value 0"]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return True, f"Prywatność {target} zablokowana."
            return False, f"Błąd: {result.stderr}"
        except Exception as e:
            return False, f"Wyjątek: {str(e)}"
            
    return False, f"Nieznany cel prywatności: {target}"

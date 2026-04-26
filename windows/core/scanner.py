import subprocess

def get_installed_uwp_apps(log_callback=None):
    """Zwraca odfiltrowaną listę paczek UWP omijając core-owe procesy Microsoftu."""
    if log_callback: log_callback("Rozpoczęto wczytywanie modułów UWP powershell...\n(Zajmie to od 10 do 30 sekund)\n")
    
    cmd = ["powershell", "-NoProfile", "-Command", "Get-AppxPackage | Select-Object -ExpandProperty Name"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, errors="ignore", timeout=60)
        if result.returncode != 0:
            if log_callback: log_callback(f"[ERROR] Kod błędu: {result.returncode}\n")
            return []
            
        packages = result.stdout.strip().split('\n')
        
        safe_prefixes = (
            "Microsoft.Windows.",
            "Microsoft.UI.",
            "Microsoft.VCLibs",
            "Microsoft.NET",
            "Microsoft.DesktopAppInstaller",
            "Microsoft.Services.Store",
            "1527c705-839a-4832-9118-54d4Bce2a" # Wbudowane bloki platformy
        )
        
        filtered = []
        for pkg in packages:
            pkg = pkg.strip()
            if not pkg: continue
            
            is_safe = False
            for prefix in safe_prefixes:
                if pkg.startswith(prefix):
                    is_safe = True
                    break
                    
            if not is_safe:
                filtered.append(pkg)
                
        final_list = sorted(list(set(filtered)))
        if log_callback: log_callback(f"Wczytano {len(final_list)} niestandardowych paczek OEM do usunięcia.\nZakończono skan.\n")
        return final_list
    except Exception as e:
        if log_callback: log_callback(f"[ERROR] Krytyczny błąd skanera: {str(e)}\n")
        return []

import subprocess

def get_installed_uwp_apps():
    """Zwraca odfiltrowaną listę paczek UWP omijając core-owe procesy Microsoftu."""
    cmd = ["powershell", "-NoProfile", "-Command", "Get-AppxPackage | Select-Object -ExpandProperty Name"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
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
                
        return sorted(list(set(filtered)))
    except Exception:
        return []

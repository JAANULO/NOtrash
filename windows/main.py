import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import ctypes
import sys
import threading
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.engine import create_registry_backup, log_action
from core.apps import remove_app
from core.privacy import disable_telemetry
from core.services import stop_service
from core.scanner import get_installed_uwp_apps

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config", "tasks.json")

def is_admin():
    try: return ctypes.windll.shell32.IsUserAnAdmin()
    except: return False

class WindowsDebloaterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NOtrash - Windows Debloater (Tryb API UWP)")
        self.root.geometry("650x650")
        
        # Opcjonalne narzucenie stylu dla nowszych win
        style = ttk.Style(self.root)
        if "vista" in style.theme_names():
            style.theme_use("vista")

        if not is_admin():
            messagebox.showwarning("Brak uprawnień", "Uruchom aplikację powłoką Administrator, błędy rejestru grożą naruszeniem.")

        self.tasks = self.load_tasks()
        self.checkboxes = {}
        self.checkboxes_uwp = {}
        
        self.dry_run = tk.BooleanVar(value=False)
        self.hard_remove = tk.BooleanVar(value=False)
        
        self.uwp_apps = get_installed_uwp_apps()
        self.setup_ui()

    def load_tasks(self):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f).get("tasks", [])
        except (FileNotFoundError, json.JSONDecodeError): return []

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="Ustawienia OS (z pliku konfiguracyjnego):", font=("Arial", 10, "bold")).pack(pady=5, anchor="w")
        
        frame_config = ttk.Frame(main_frame)
        frame_config.pack(fill=tk.BOTH, padx=10)
        
        for task in self.tasks:
            var = tk.BooleanVar(value=False)
            ttk.Checkbutton(frame_config, text=f"⚙ {task['name']}", variable=var).pack(anchor="w", pady=2)
            self.checkboxes[task['id']] = var
            
        ttk.Label(main_frame, text="Dynamiczne Bloatware/Aplikacje zainstalowane (UWP):", font=("Arial", 10, "bold")).pack(pady=(15, 5), anchor="w")
        
        frame_uwp_container = ttk.Frame(main_frame)
        frame_uwp_container.pack(fill=tk.BOTH, expand=True, padx=10)
        
        canvas = tk.Canvas(frame_uwp_container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame_uwp_container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Ramka na aplikacje z ikonkami (tekstowymi emoji)
        for app in self.uwp_apps:
            var = tk.BooleanVar(value=False)
            ttk.Checkbutton(scrollable_frame, text=f"📦 {app}", variable=var).pack(anchor="w", pady=1)
            self.checkboxes_uwp[app] = var
            
        options_frame = ttk.LabelFrame(main_frame, text="Opcje wykonawcze", padding=10)
        options_frame.pack(fill=tk.X, pady=(15, 10))
            
        ttk.Checkbutton(options_frame, text="Tryb Dry Run (tylko test, bez opcji usunięcia fizycznego)", variable=self.dry_run).pack(anchor="w")
        ttk.Checkbutton(options_frame, text="TRWAŁE usunięcie pakietu UWP z poziomu obrazu całego Systemu (Provisioned Package)", variable=self.hard_remove).pack(anchor="w", pady=2)
            
        btn_run = tk.Button(main_frame, text="Uruchom skan i zdejmij komponenty", command=lambda: threading.Thread(target=self.run_tasks, daemon=True).start(), bg="#b32400", fg="white", font=("Arial", 10, "bold"), relief="flat", padx=10, pady=5)
        btn_run.pack(pady=10)

    def run_tasks(self):
        to_execute_config = [t for t in self.tasks if self.checkboxes[t['id']].get()]
        to_execute_uwp = [app for app, var in self.checkboxes_uwp.items() if var.get()]
        
        if not to_execute_config and not to_execute_uwp:
            messagebox.showinfo("Ostrzeżenie powłoki", "Brak odznaczonych poleceń.")
            return
            
        is_dry = self.dry_run.get()
        is_hard = self.hard_remove.get()
        
        if not is_dry:
            success, bkp_path = create_registry_backup()
            if success: log_action(f"Stworzono backup reg: {bkp_path}")
            else:
                if not messagebox.askyesno("Backup nieudany", "Bypass blokady - plik reg naruszony?"): return
        
        results = []
        for task in to_execute_config:
            mod, action, tgt = task.get("module"), task.get("action"), task.get("target")
            res_msg = ""
            if mod == "privacy" and action == "disable": _, res_msg = disable_telemetry(tgt, is_dry)
            elif mod == "services" and action == "stop": _, res_msg = stop_service(tgt, is_dry)
            else: res_msg = f"Nie wspierany mod/action: {mod}/{action}"
            results.append(res_msg); log_action(res_msg)
            
        for app in to_execute_uwp:
            _, res_msg = remove_app(app, dry_run=is_dry, hard_remove=is_hard)
            results.append(res_msg); log_action(res_msg)
            
        messagebox.showinfo("Raport operacyjny", "Wysłano pakiety usuwania. Operacja wykonana w systemie.")

if __name__ == "__main__":
    root = tk.Tk()
    app = WindowsDebloaterApp(root)
    root.mainloop()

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
from core.privacy import modify_registry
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
        self.root.geometry("750x850")
        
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
        self.uwp_apps = []
        
        self.setup_ui()

    def load_tasks(self):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f).get("tasks", [])
        except (FileNotFoundError, json.JSONDecodeError): return []

    def log_to_console(self, msg):
        self.console_text.config(state=tk.NORMAL)
        self.console_text.insert(tk.END, msg)
        self.console_text.see(tk.END)
        self.console_text.config(state=tk.DISABLED)

    def scan_uwp(self):
        self.btn_scan.config(state=tk.DISABLED)
        self.log_to_console("[*] Skaner uruchomiony...\n")
        
        def run_scan():
            self.uwp_apps = get_installed_uwp_apps(log_callback=self.log_to_console)
            self.root.after(0, self.render_uwp_apps)
            
        threading.Thread(target=run_scan, daemon=True).start()

    def render_uwp_apps(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.checkboxes_uwp.clear()
        
        for app in self.uwp_apps:
            var = tk.BooleanVar(value=False)
            ttk.Checkbutton(self.scrollable_frame, text=f"📦 {app}", variable=var).pack(anchor="w", pady=1)
            self.checkboxes_uwp[app] = var
            
        self.btn_scan.config(state=tk.NORMAL)

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Sekcja Ustawien z pliku
        ttk.Label(main_frame, text="Ustawienia OS (z pliku konfiguracyjnego):", font=("Arial", 10, "bold")).pack(pady=5, anchor="w")
        frame_config = ttk.Frame(main_frame)
        frame_config.pack(fill=tk.BOTH, padx=10)
        for task in self.tasks:
            var = tk.BooleanVar(value=False)
            ttk.Checkbutton(frame_config, text=f"⚙ {task['name']}", variable=var).pack(anchor="w", pady=2)
            self.checkboxes[task['id']] = var
            
        # Top panel skanowania
        scan_panel = ttk.Frame(main_frame)
        scan_panel.pack(fill=tk.X, pady=(15, 5))
        ttk.Label(scan_panel, text="Dynamiczne Bloatware/Aplikacje zainstalowane (UWP):", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
        self.btn_scan = tk.Button(scan_panel, text="🔍 Skanuj Komputer", command=self.scan_uwp, bg="#0066cc", fg="white", relief="flat", padx=10)
        self.btn_scan.pack(side=tk.RIGHT)
        
        # Suwak pomiędzy UWP i konsolą (PanedWindow)
        paned_window = ttk.PanedWindow(main_frame, orient=tk.VERTICAL)
        paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))
        
        # Obszar UWP (Górny element PanedWindow)
        frame_uwp_container = ttk.Frame(paned_window)
        paned_window.add(frame_uwp_container, weight=2)
        
        canvas = tk.Canvas(frame_uwp_container, highlightthickness=0, height=200)
        scrollbar = ttk.Scrollbar(frame_uwp_container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)
        
        self.scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Konsola Logów Wbudowana (Dolny element PanedWindow)
        console_frame = ttk.LabelFrame(paned_window, text="Podgląd Procesów / Konsola CMD", padding=5)
        paned_window.add(console_frame, weight=1)
        
        self.console_text = tk.Text(console_frame, height=12, bg="black", fg="#00ff00", font=("Courier", 9))
        self.console_text.pack(fill=tk.BOTH, expand=True)
        self.console_text.insert(tk.END, "Gotowy.\nKliknij [Skanuj Komputer], aby wykryć preinstalowany system OEM.\n")
        self.console_text.config(state=tk.DISABLED)
        
        # Opcje
        options_frame = ttk.LabelFrame(main_frame, text="Opcje wykonawcze", padding=10)
        options_frame.pack(fill=tk.X, pady=(10, 10))
            
        ttk.Checkbutton(options_frame, text="Tryb Dry Run (tylko test, bez opcji usunięcia fizycznego)", variable=self.dry_run).pack(anchor="w")
        ttk.Checkbutton(options_frame, text="TRWAŁE usunięcie pakietu UWP z poziomu obrazu całego Systemu (Provisioned Package)", variable=self.hard_remove).pack(anchor="w", pady=2)
            
        btn_run = tk.Button(main_frame, text="Uruchom oczyszczanie wybranych", command=lambda: threading.Thread(target=self.run_tasks, daemon=True).start(), bg="#b32400", fg="white", font=("Arial", 10, "bold"), relief="flat", padx=10, pady=5)
        btn_run.pack(pady=5)

    def run_tasks(self):
        to_execute_config = [t for t in self.tasks if self.checkboxes[t['id']].get()]
        to_execute_uwp = [app for app, var in self.checkboxes_uwp.items() if var.get()]
        
        if not to_execute_config and not to_execute_uwp:
            messagebox.showinfo("Ostrzeżenie", "Brak odznaczonych poleceń.")
            return
            
        is_dry = self.dry_run.get()
        is_hard = self.hard_remove.get()
        
        self.log_to_console("[*] Uruchomiono proces oczyszczania...\n")
        
        if not is_dry:
            success, bkp_path = create_registry_backup()
            if success: 
                log_action(f"Stworzono backup reg: {bkp_path}")
                self.log_to_console(f"[BACKUP] Zapisanio {bkp_path}\n")
            else:
                if not messagebox.askyesno("Backup nieudany", "Bypass blokady - plik reg naruszony?"): return
        
        results = []
        for task in to_execute_config:
            mod, action, tgt = task.get("module"), task.get("action"), task.get("target")
            res_msg = ""
            if mod == "privacy" and action == "disable":
                _, res_msg = modify_registry(tgt.get("path"), tgt.get("key"), tgt.get("value"), tgt.get("type", "DWord"), is_dry)
            elif mod == "services" and action == "stop": _, res_msg = stop_service(tgt, is_dry)
            else: res_msg = f"Nie wspierany mod/action: {mod}/{action}"
            results.append(res_msg); log_action(res_msg)
            self.log_to_console(f"-> {res_msg}\n")
            
        for app in to_execute_uwp:
            _, res_msg = remove_app(app, dry_run=is_dry, hard_remove=is_hard)
            results.append(res_msg); log_action(res_msg)
            self.log_to_console(f"-> {res_msg}\n")
            
        self.log_to_console("[*] Oczyszczanie zakończone.\n")
        messagebox.showinfo("Raport operacyjny", "Zakończono proces. Zobacz konsolę po więcej detali.")

if __name__ == "__main__":
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)
        sys.exit()
    root = tk.Tk()
    app = WindowsDebloaterApp(root)
    root.mainloop()

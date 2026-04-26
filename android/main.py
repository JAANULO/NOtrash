import tkinter as tk
from tkinter import messagebox
import os
import sys
import threading
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["PATH"] += os.pathsep + os.path.dirname(os.path.abspath(__file__))

from core.adb_client import get_connected_devices, get_oem_packages
from core.packages import remove_bloatware
from core.backup import create_backup

BACKUP_DIR = os.path.join(os.path.dirname(__file__), "backup")
LOGS_DIR = os.path.join(os.path.dirname(__file__), "logs")

class AndroidDebloaterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NOtrash - Android Lista OEM (Dynamiczna)")
        self.root.geometry("600x500")

        self.devices = get_connected_devices()
        self.selected_device = tk.StringVar()
        self.checkboxes = {}
        
        self.setup_ui()

    def setup_ui(self):
        # Sekcja urządzeń
        frame_top = tk.Frame(self.root)
        frame_top.pack(pady=10, fill=tk.X)
        
        tk.Label(frame_top, text="Dostępne urządzenia:").pack(side=tk.LEFT, padx=5)
        
        if self.devices:
            self.selected_device.set(self.devices[0])
            tk.OptionMenu(frame_top, self.selected_device, *self.devices, command=self.refresh_packages).pack(side=tk.LEFT)
        else:
            tk.Label(frame_top, text="Brak urządzeń ADB!").pack(side=tk.LEFT)

        # Powiadomienie
        tk.Label(self.root, text="Zewnętrzne aplikacje OEM telefonu (wykluczono bezpieczne):").pack(pady=5)
        
        # Lista pakietów - odświeżana dynamicznie
        self.frame_list = tk.Frame(self.root)
        self.frame_list.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # Akcja
        btn_run = tk.Button(self.root, text="Uruchom oczyszczanie", command=lambda: threading.Thread(target=self.run_debloat, daemon=True).start(), bg="red", fg="white")
        btn_run.pack(pady=10)
        
        if self.devices:
            self.refresh_packages(self.devices[0])

    def refresh_packages(self, device_id):
        # Czyszczenie widgetow z ramki
        for widget in self.frame_list.winfo_children():
            widget.destroy()
            
        self.checkboxes.clear()
        
        canvas = tk.Canvas(self.frame_list)
        scrollbar = tk.Scrollbar(self.frame_list, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        packages = get_oem_packages(device_id)
        if not packages:
            tk.Label(scrollable_frame, text="Brak paczek lub brak dostępu ADB.").pack()
            return
            
        for pkg in packages:
            var = tk.BooleanVar(value=False)
            cb = tk.Checkbutton(scrollable_frame, text=f"{pkg['id']}", variable=var)
            cb.pack(anchor="w")
            self.checkboxes[pkg['id']] = var

    def run_debloat(self):
        device_id = self.selected_device.get()
        if not device_id:
            messagebox.showerror("Błąd", "Nie wybrano urządzenia.")
            return

        to_remove = [pkg_id for pkg_id, var in self.checkboxes.items() if var.get()]
        if not to_remove:
            return

        success, backup_path = create_backup(device_id, BACKUP_DIR)
        if success:
            print(f"Stworzono backup pakietów: {backup_path}")
            
        results = []
        for pkg in to_remove:
            success, msg = remove_bloatware(device_id, pkg)
            results.append(msg)
            
        if not os.path.exists(LOGS_DIR):
            os.makedirs(LOGS_DIR)
        log_path = os.path.join(LOGS_DIR, "android_debloat.log")
        with open(log_path, "a", encoding="utf-8") as f:
            for r in results: f.write(r + "\n")
                
        messagebox.showinfo("Zakończono", f"Proces ukończony. Przetworzono: {len(to_remove)}")
        # Odświeżenie po modyfikacjach
        self.refresh_packages(device_id)
        
if __name__ == "__main__":
    root = tk.Tk()
    app = AndroidDebloaterApp(root)
    root.mainloop()

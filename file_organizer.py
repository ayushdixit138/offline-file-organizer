import os
import shutil
import threading
import time
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

# Define folder categories and their corresponding file extensions
CATEGORIES = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".xlsx", ".xls", ".csv", ".ppt", ".pptx", ".odt", ".rtf", ".md"},
    "Audio": {".mp3", ".wav", ".aac", ".flac", ".ogg", ".wma", ".m4a"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".iso"},
    "Installers & Executables": {".exe", ".msi", ".bat", ".sh", ".apk", ".dmg", ".deb"},
    "Code & Data": {".py", ".js", ".html", ".css", ".json", ".xml", ".sql", ".yaml", ".yml", ".cpp", ".java"},
}

# Extensions to ignore (active browser downloads)
IGNORE_EXTENSIONS = {".crdownload", ".part", ".tmp", ".download"}


class FileOrganizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Offline Auto File Organizer")
        self.root.geometry("560x440")
        self.root.resizable(False, False)

        # Default to the user's Downloads folder
        self.target_dir = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.is_watching = False
        self.watch_thread = None

        self.setup_ui()

    def setup_ui(self):
        # Top Frame: Folder Selection
        top_frame = tk.Frame(self.root, padx=15, pady=15)
        top_frame.pack(fill=tk.X)

        tk.Label(top_frame, text="Target Folder:", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)

        path_frame = tk.Frame(top_frame)
        path_frame.pack(fill=tk.X, pady=(5, 0))

        self.path_entry = tk.Entry(path_frame, textvariable=self.target_dir, font=("Segoe UI", 9), width=55)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4)

        browse_btn = tk.Button(path_frame, text="Browse...", command=self.browse_folder, font=("Segoe UI", 9))
        browse_btn.pack(side=tk.RIGHT, padx=(8, 0), ipady=2, ipadx=8)

        # Middle Frame: Action Buttons
        btn_frame = tk.Frame(self.root, padx=15, pady=5)
        btn_frame.pack(fill=tk.X)

        self.organize_btn = tk.Button(
            btn_frame,
            text="Organize Now",
            command=self.organize_once,
            bg="#0078D7",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            cursor="hand2"
        )
        self.organize_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6, padx=(0, 5))

        self.watch_btn = tk.Button(
            btn_frame,
            text="Start Auto-Watch: OFF",
            command=self.toggle_watch,
            bg="#E1E1E1",
            fg="black",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            cursor="hand2"
        )
        self.watch_btn.pack(side=tk.RIGHT, fill=tk.X, expand=True, ipady=6, padx=(5, 0))

        # Bottom Frame: Activity Log
        log_frame = tk.Frame(self.root, padx=15, pady=10)
        log_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(log_frame, text="Activity Log:", font=("Segoe UI", 9, "bold")).pack(anchor=tk.W)

        self.log_area = scrolledtext.ScrolledText(log_frame, height=14, font=("Consolas", 9), state=tk.DISABLED, bg="#F8F9FA")
        self.log_area.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        self.log("Ready. Select a folder and click 'Organize Now' or enable 'Auto-Watch'.")

    def log(self, message):
        self.log_area.config(state=tk.NORMAL)
        timestamp = time.strftime("%H:%M:%S")
        self.log_area.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_area.see(tk.END)
        self.log_area.config(state=tk.DISABLED)

    def browse_folder(self):
        folder = filedialog.askdirectory(initialdir=self.target_dir.get())
        if folder:
            self.target_dir.set(folder)
            self.log(f"Target folder changed to: {folder}")

    def get_category(self, extension):
        ext = extension.lower()
        for category, extensions in CATEGORIES.items():
            if ext in extensions:
                return category
        return "Others"

    def get_unique_destination(self, dest_folder, filename):
        dest_path = dest_folder / filename
        if not dest_path.exists():
            return dest_path

        stem = dest_path.stem
        suffix = dest_path.suffix
        counter = 1
        while True:
            new_name = f"{stem} ({counter}){suffix}"
            new_path = dest_folder / new_name
            if not new_path.exists():
                return new_path
            counter += 1

    def organize_files(self, silent=False):
        folder_path = Path(self.target_dir.get())
        if not folder_path.exists() or not folder_path.is_dir():
            if not silent:
                messagebox.showerror("Error", "The selected folder does not exist.")
            return

        moved_count = 0

        for item in folder_path.iterdir():
            # Skip directories and hidden files
            if item.is_dir() or item.name.startswith("."):
                continue

            # Skip active browser downloads
            if item.suffix.lower() in IGNORE_EXTENSIONS:
                continue

            category = self.get_category(item.suffix)
            dest_folder = folder_path / category
            dest_folder.mkdir(exist_ok=True)

            dest_path = self.get_unique_destination(dest_folder, item.name)

            try:
                shutil.move(str(item), str(dest_path))
                self.log(f"Moved: {item.name}  ->  {category}/")
                moved_count += 1
            except PermissionError:
                # File is currently open or still being written to by the browser
                if not silent:
                    self.log(f"Skipped (in use): {item.name}")
            except Exception as e:
                self.log(f"Error moving {item.name}: {e}")

        if not silent:
            if moved_count == 0:
                self.log("Everything is already organized!")
            else:
                self.log(f"Done! Organized {moved_count} file(s).")

    def organize_once(self):
        self.organize_files(silent=False)

    def watch_loop(self):
        while self.is_watching:
            self.organize_files(silent=True)
            time.sleep(3)  # Check every 3 seconds

    def toggle_watch(self):
        if not self.is_watching:
            folder_path = Path(self.target_dir.get())
            if not folder_path.exists():
                messagebox.showerror("Error", "Please select a valid folder first.")
                return

            self.is_watching = True
            self.watch_btn.config(text="Auto-Watch: ON (Running)", bg="#28A745", fg="white")
            self.organize_btn.config(state=tk.DISABLED)
            self.path_entry.config(state=tk.DISABLED)
            self.log("Auto-Watch started. Monitoring folder in background...")

            self.watch_thread = threading.Thread(target=self.watch_loop, daemon=True)
            self.watch_thread.start()
        else:
            self.is_watching = False
            self.watch_btn.config(text="Start Auto-Watch: OFF", bg="#E1E1E1", fg="black")
            self.organize_btn.config(state=tk.NORMAL)
            self.path_entry.config(state=tk.NORMAL)
            self.log("Auto-Watch stopped.")


if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerApp(root)
    root.mainloop()
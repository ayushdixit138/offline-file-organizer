# Offline File Organizer

A lightweight, 100% offline desktop app built with Python (`tkinter`) that automatically sorts files in your Downloads folder (or any selected directory) into categorized subfolders.

## Features
- **100% Offline:** Works completely locally with zero internet connection or external dependencies.
- **Smart Categorization:** Sorts files into *Images, Videos, Documents, Audio, Archives, Installers & Executables, Code & Data,* and *Others*.
- **Manual & Auto-Watch Modes:** Organize everything in one click, or enable Auto-Watch to monitor and sort new downloads automatically in the background.
- **Safe Moving:** Ignores active browser downloads (`.crdownload`, `.part`, `.tmp`) and renames duplicates (`file (1).pdf`) instead of overwriting them.

## How to Run
1. Make sure **Python 3** is installed on your PC.
2. Download `file_organizer.py` from this repository.
3. Double-click `file_organizer.py` or run it from your terminal:
   ```bash
   python file_organizer.py

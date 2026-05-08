import tkinter as tk
from src.ui.main_window import DiskAnalyzerApp

if __name__ == "__main__":
    root = tk.Tk()
    app = DiskAnalyzerApp(root)
    root.mainloop()
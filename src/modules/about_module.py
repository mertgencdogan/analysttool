from tkinter import messagebox

class AboutDialog:
    @staticmethod
    def show():
        messagebox.showinfo(
            "Disk Tool/About",
            "Disk Tool\n\n"
            "\n"
            "2026 Yılında yapılmıştır\n"
        )
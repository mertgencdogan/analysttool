import os
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from src.services.disk_service import LocalDiskScanner
from src.utils.format_helper import FormatHelper
from src.modules.about_module import AboutDialog


class DiskAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Disk Tool")
        self.root.geometry("800x550")

        style = ttk.Style()
        style.theme_use('classic')

        self.current_path = ""
        self.history_back = []
        self.history_forward = []
        self.scanner_thread = None
        self.active_scanner = None
        self.current_data = []

        self.setup_menu()
        self.setup_ui()

    def setup_menu(self):
        menubar = tk.Menu(self.root)
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Hakkında", command=AboutDialog.show)
        menubar.add_cascade(label="Seçenekler", menu=help_menu)
        self.root.config(menu=menubar)

    def get_drives(self):
        if os.name == 'nt':
            import string
            return [d + ":\\" for d in string.ascii_uppercase if os.path.exists(d + ":\\")]
        return ['/']

    def setup_ui(self):
        top_frame = tk.Frame(self.root, pady=10, padx=10)
        top_frame.pack(fill=tk.X)

        self.btn_back = tk.Button(top_frame, text="◄", command=self.go_back, state=tk.DISABLED)
        self.btn_back.pack(side=tk.LEFT, padx=2)

        self.btn_forward = tk.Button(top_frame, text="►", command=self.go_forward, state=tk.DISABLED)
        self.btn_forward.pack(side=tk.LEFT, padx=2)

        tk.Label(top_frame, text=" Konum:").pack(side=tk.LEFT, padx=(10, 2))

        self.path_var = tk.StringVar()
        self.path_entry = tk.Entry(top_frame, textvariable=self.path_var, width=30)
        self.path_entry.pack(side=tk.LEFT, padx=5)

        self.drive_combo = ttk.Combobox(top_frame, state="readonly", width=8)
        self.drive_combo['values'] = self.get_drives()
        if self.get_drives():
            self.drive_combo.current(0)
            self.path_var.set(self.drive_combo.get())
        self.drive_combo.pack(side=tk.LEFT, padx=5)
        self.drive_combo.bind("<<ComboboxSelected>>", self.on_drive_select)

        self.analyze_btn = tk.Button(top_frame, text="Tara", command=lambda: self.navigate_to(self.path_var.get()),
                                     width=10, bg="#e0e0e0")
        self.analyze_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = tk.Button(top_frame, text="Durdur", command=self.stop_analysis, width=10, state=tk.DISABLED,
                                  fg="red")
        self.stop_btn.pack(side=tk.LEFT, padx=5)


        self.status_var = tk.StringVar()
        self.status_var.set("Tarama işlemi başlatılabilir")
        tk.Label(top_frame, textvariable=self.status_var, fg="darkblue").pack(side=tk.LEFT, padx=10)


        columns = ("Klasör", "Boyut", "Yüzde", "Grafik")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", selectmode="browse")


        self.tree.heading("Klasör", text="İsim", command=lambda: self.sort_by_column("name", False))
        self.tree.heading("Boyut", text="Boyut", command=lambda: self.sort_by_column("size", False))
        self.tree.heading("Yüzde", text="Kullanım (%)", command=lambda: self.sort_by_column("percentage", False))
        self.tree.heading("Grafik", text="Durum")

        self.tree.column("Klasör", width=250)
        self.tree.column("Boyut", width=100, anchor=tk.E)
        self.tree.column("Yüzde", width=80, anchor=tk.E)
        self.tree.column("Grafik", width=150)
        self.tree.tag_configure('green', foreground='#006400')
        self.tree.tag_configure('yellow', foreground='#b58900')
        self.tree.tag_configure('red', foreground='#8b0000')

        self.tree.bind("<Double-1>", self.on_double_click)

        scrollbar = ttk.Scrollbar(self.root, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=(0, 10))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=(0, 10))

    def on_drive_select(self, event):
        drive = self.drive_combo.get()
        self.path_var.set(drive)
        self.navigate_to(drive)

    def navigate_to(self, path, is_history=False):
        if not os.path.exists(path):
            messagebox.showerror("Hata", "Belirtilen yol hatalı veya eksik")
            return

        if not is_history and self.current_path:
            self.history_back.append(self.current_path)
            self.history_forward.clear()

        self.current_path = path
        self.path_var.set(path)
        self.update_nav_buttons()
        self.start_analysis()

    def go_back(self):
        if self.history_back:
            self.history_forward.append(self.current_path)
            prev_path = self.history_back.pop()
            self.navigate_to(prev_path, is_history=True)

    def go_forward(self):
        if self.history_forward:
            self.history_back.append(self.current_path)
            next_path = self.history_forward.pop()
            self.navigate_to(next_path, is_history=True)

    def update_nav_buttons(self):
        self.btn_back.config(state=tk.NORMAL if self.history_back else tk.DISABLED)
        self.btn_forward.config(state=tk.NORMAL if self.history_forward else tk.DISABLED)

    def on_double_click(self, event):
        selected = self.tree.selection()
        if not selected: return

        item_text = self.tree.item(selected[0], "values")[0]
        folder_name = item_text.replace("[K] ", "").replace("[D] ", "")

        new_path = os.path.join(self.current_path, folder_name)
        if os.path.isdir(new_path):
            self.navigate_to(new_path)

    def stop_analysis(self):
        if self.active_scanner:
            self.active_scanner.stop()
            self.status_var.set("Tarama işlemi durduruluyor")

    def start_analysis(self):
        self.analyze_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_var.set("Tarama işlemi başladı ")

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.active_scanner = LocalDiskScanner(self.current_path)
        threading.Thread(target=self.run_scanner, daemon=True).start()

    def run_scanner(self):
        results = self.active_scanner.scan()
        if isinstance(results, str):
            self.root.after(0, self.status_var.set, results)
        else:
            self.current_data = results
            self.current_data.sort(key=lambda x: x["size"], reverse=True)
            self.root.after(0, self.render_tree)

    def sort_by_column(self, key, reverse):
        self.current_data.sort(key=lambda x: x[key], reverse=reverse)
        col_map = {"name": "Klasör", "size": "Boyut", "percentage": "Yüzde"}
        self.tree.heading(col_map[key], command=lambda: self.sort_by_column(key, not reverse))
        self.render_tree()

    def render_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        for data in self.current_data:
            percentage = data["percentage"]

            bar_length = 20
            filled = int(bar_length * percentage // 100)
            bar = '█' * filled + '-' * (bar_length - filled)

            if percentage < 50:
                color_tag = 'green'
            elif percentage < 80:
                color_tag = 'yellow'
            else:
                color_tag = 'red'

            prefix = "[K] " if data["is_dir"] else "[D] "

            self.tree.insert("", tk.END, values=(
                f"{prefix}{data['name']}",
                FormatHelper.format_size(data["size"]),
                f"% {percentage:.2f}",
                f"[{bar}]"
            ), tags=(color_tag,))

        if self.active_scanner and self.active_scanner.is_stopped():
            self.status_var.set("Kullanıcı taramayı durdurdu")
        else:
            self.status_var.set("Tarama Tamamlandı")

        self.analyze_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
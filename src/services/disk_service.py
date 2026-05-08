import os
import shutil
from src.core.base_scanner import BaseScanner


class LocalDiskScanner(BaseScanner):
    def __init__(self, target_path):
        super().__init__(target_path)

    def get_folder_size(self, path):
        total_size = 0
        try:
            for entry in os.scandir(path):
                if self.is_stopped(): break
                try:
                    if entry.is_file(follow_symlinks=False):
                        total_size += entry.stat(follow_symlinks=False).st_size
                    elif entry.is_dir(follow_symlinks=False):
                        total_size += self.get_folder_size(entry.path)
                except (PermissionError, FileNotFoundError):
                    continue
        except (PermissionError, FileNotFoundError):
            pass
        return total_size

    def scan(self):
        try:


            drive = os.path.splitdrive(self.get_target_path())[0] + "\\"
            if not os.path.exists(drive): drive = "/"

            _, used, _ = shutil.disk_usage(drive)
            items = []

            for entry in os.scandir(self.get_target_path()):
                if self.is_stopped(): break

                is_dir = entry.is_dir(follow_symlinks=False)
                if is_dir:
                    size = self.get_folder_size(entry.path)
                else:
                    try:
                        size = entry.stat(follow_symlinks=False).st_size
                    except:
                        size = 0

                percentage = (size / used) * 100 if used > 0 else 0
                items.append({
                    "name": entry.name,
                    "size": size,
                    "percentage": percentage,
                    "is_dir": is_dir
                })

            return items
        except Exception as e:
            return f"Hata: {str(e)}"
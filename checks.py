"""Health checks. Every check is a class with a run() method."""
import os

# Reuse the Week 1 functions instead of writing them again
from monitor import disk_usage, folder_size, human_size, largest_files

MB = 1024 * 1024


class Check:
    """Base class: the parts that all checks share."""

    def __init__(self, name, path):
        self.name = name
        self.path = path

    def run(self):
        raise NotImplementedError("Each subclass must write its own run()")

    def result(self, status, detail):
        """Build the dictionary. Every check uses this, so the shape never differs."""
        return {"name": self.name, "status": status, "detail": detail}


class DiskSpaceCheck(Check):
    def __init__(self, name, path, warn_free_percent, min_free_percent):
        super().__init__(name, path)
        self.warn_free_percent = warn_free_percent
        self.min_free_percent = min_free_percent

    def run(self):
        if not os.path.exists(self.path):
            return self.result("FAIL", f"Path not found: {self.path}")
        total_gb, _, free_gb = disk_usage(self.path)
        free_percent = free_gb / total_gb * 100 if total_gb else 0

        if free_percent < self.min_free_percent:
            status = "FAIL"
        elif free_percent < self.warn_free_percent:
            status = "WARN"
        else:
            status = "OK"
        return self.result(status, f"{free_percent:.1f}% free ({free_gb:.1f} GB)")


class FolderSizeCheck(Check):
    def __init__(self, name, path, warn_folder_mb, max_folder_mb):
        super().__init__(name, path)
        self.warn_folder_mb = warn_folder_mb
        self.max_folder_mb = max_folder_mb

    def run(self):
        if not os.path.isdir(self.path):
            return self.result("FAIL", f"Folder not found: {self.path}")
        size_mb = folder_size(self.path) / MB

        if size_mb > self.max_folder_mb:
            status = "FAIL"
        elif size_mb > self.warn_folder_mb:
            status = "WARN"
        else:
            status = "OK"
        return self.result(status, f"{size_mb:.2f} MB (limit {self.max_folder_mb} MB)")


class LargeFileCheck(Check):
    def __init__(self, name, path, warn_file_mb, max_file_mb, top=5):
        super().__init__(name, path)
        self.warn_file_mb = warn_file_mb
        self.max_file_mb = max_file_mb
        self.top = top

    def run(self):
        if not os.path.isdir(self.path):
            return self.result("FAIL", f"Folder not found: {self.path}")
        files = largest_files(self.path, self.top)
        if not files:
            return self.result("OK", "No files found")
        biggest_mb = files[0][0] / MB

        if biggest_mb > self.max_file_mb:
            status = "FAIL"
        elif biggest_mb > self.warn_file_mb:
            status = "WARN"
        else:
            status = "OK"
        listing = ", ".join(
            f"{os.path.basename(path)} ({human_size(size)})" for size, path in files
        )
        return self.result(status, f"Largest: {listing}")


# Maps the "type" written in config.json to a class.
CHECK_TYPES = {
    "disk_space": DiskSpaceCheck,
    "folder_size": FolderSizeCheck,
    "large_file": LargeFileCheck,
}

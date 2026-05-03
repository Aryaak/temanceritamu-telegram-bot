import logging
import os
from datetime import datetime

class LevelFilter(logging.Filter):
    """Memfilter agar hanya level tertentu (dan di bawahnya) yang masuk ke log."""
    def __init__(self, max_level):
        self.max_level = max_level
    def filter(self, record):
        return record.levelno <= self.max_level

class DailyFileHandler(logging.FileHandler):
    """Handler yang otomatis berganti file setiap hari secara lazy (hanya saat ada log)."""
    def __init__(self, directory, prefix, encoding='utf-8'):
        self.directory = directory
        self.prefix = prefix
        self.encoding = encoding
        self.current_date = datetime.now().strftime("%Y%m%d")
        filename = os.path.join(self.directory, f"{self.prefix}_{self.current_date}.log")
        # delay=True agar file tidak dibuat sebelum ada log pertama
        super().__init__(filename, encoding=self.encoding, delay=True)

    def emit(self, record):
        # Pastikan direktori ada
        os.makedirs(self.directory, exist_ok=True)
        
        # Cek pergantian tanggal
        new_date = datetime.now().strftime("%Y%m%d")
        if new_date != self.current_date:
            self.current_date = new_date
            if self.stream:
                self.stream.close()
                self.stream = None # Akan dibuka kembali secara otomatis saat emit berikutnya
            self.baseFilename = os.path.abspath(os.path.join(self.directory, f"{self.prefix}_{self.current_date}.log"))
        
        super().emit(record)

def setup_logging():
    log_dir = "logs"
    info_dir = os.path.join(log_dir, "info")
    error_dir = os.path.join(log_dir, "error")
    event_dir = os.path.join(log_dir, "event")
    
    os.makedirs(info_dir, exist_ok=True)
    os.makedirs(error_dir, exist_ok=True)
    os.makedirs(event_dir, exist_ok=True)

    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    # Root Logger (Untuk Info dan Error umum)
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # Info Handler (Hanya level INFO)
    info_handler = DailyFileHandler(info_dir, "temanceritamu_info")
    info_handler.setLevel(logging.INFO)
    info_handler.addFilter(LevelFilter(logging.INFO)) 
    info_handler.setFormatter(formatter)
    root_logger.addHandler(info_handler)

    # Error Handler (Level ERROR ke atas)
    error_handler = DailyFileHandler(error_dir, "temanceritamu_error")
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    root_logger.addHandler(error_handler)

    # Event Logger (Terpisah, tidak masuk ke root/info)
    event_logger = logging.getLogger("event")
    event_logger.setLevel(logging.INFO)
    event_logger.propagate = False 
    
    event_handler = DailyFileHandler(event_dir, "temanceritamu_event")
    event_handler.setLevel(logging.INFO)
    event_handler.setFormatter(formatter)
    event_logger.addHandler(event_handler)

    logging.info("Logging system initialized. Categories: info, error, event")

# Inisialisasi logger untuk diimpor di tempat lain
info_logger = logging.getLogger() # Menggunakan root logger
error_logger = logging.getLogger() # Root logger juga menangkap error
event_logger = logging.getLogger("event")

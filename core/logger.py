"""
Logging system for Tamaas GUI
"""

import logging
import os
from datetime import datetime
from typing import Optional
from PyQt5.QtCore import QObject, pyqtSignal


class GuiLogger(QObject):
    """GUI-aware logging system"""

    log_message = pyqtSignal(str, str)  # message, level

    def __init__(self):
        super().__init__()
        self.log_file: Optional[str] = None
        self.setup_file_logging()

    def setup_file_logging(self):
        """Setup file logging"""
        # Create logs directory if it doesn't exist
        logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
        os.makedirs(logs_dir, exist_ok=True)

        # Create log file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = os.path.join(logs_dir, f"tamaas_gui_{timestamp}.log")

        # Setup file handler
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)

        # Get root logger and add handler
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.INFO)
        root_logger.addHandler(file_handler)

    def info(self, message: str):
        """Log info message"""
        logging.info(message)
        self.log_message.emit(message, "INFO")

    def warning(self, message: str):
        """Log warning message"""
        logging.warning(message)
        self.log_message.emit(message, "WARNING")

    def error(self, message: str):
        """Log error message"""
        logging.error(message)
        self.log_message.emit(message, "ERROR")

    def debug(self, message: str):
        """Log debug message"""
        logging.debug(message)
        self.log_message.emit(message, "DEBUG")

    def get_log_file_path(self) -> Optional[str]:
        """Get current log file path"""
        return self.log_file
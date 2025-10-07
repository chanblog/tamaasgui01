"""
Application Model for Tamaas GUI
Manages application state and settings
"""

import os
import json
from typing import Dict, Any, Optional
from PyQt5.QtCore import QObject, pyqtSignal, QSettings


class ApplicationModel(QObject):
    """Manages application-wide state and settings"""

    # Application state signals
    theme_changed = pyqtSignal(str)  # theme name
    language_changed = pyqtSignal(str)  # language code
    settings_changed = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.settings = QSettings("Tamaas Project", "Tamaas GUI")

        # Application state
        self.current_theme = "light"
        self.current_language = "zh_CN"
        self.window_geometry = None
        self.recent_projects = []

        # Load settings
        self._load_settings()

    def _load_settings(self):
        """Load application settings from QSettings"""
        self.current_theme = self.settings.value("theme", "light", type=str)
        self.current_language = self.settings.value("language", "zh_CN", type=str)
        self.window_geometry = self.settings.value("window_geometry")

        recent_projects_data = self.settings.value("recent_projects", "[]")
        try:
            self.recent_projects = json.loads(recent_projects_data)
        except:
            self.recent_projects = []

    def save_settings(self):
        """Save application settings to QSettings"""
        self.settings.setValue("theme", self.current_theme)
        self.settings.setValue("language", self.current_language)
        if self.window_geometry:
            self.settings.setValue("window_geometry", self.window_geometry)

        self.settings.setValue("recent_projects", json.dumps(self.recent_projects))
        self.settings.sync()

    def set_theme(self, theme: str):
        """Set application theme"""
        if theme in ["light", "dark"]:
            self.current_theme = theme
            self.settings.setValue("theme", theme)
            self.theme_changed.emit(theme)

    def set_language(self, language: str):
        """Set application language"""
        if language in ["zh_CN", "en_US"]:
            self.current_language = language
            self.settings.setValue("language", language)
            self.language_changed.emit(language)

    def add_recent_project(self, filepath: str):
        """Add project to recent projects list"""
        if filepath in self.recent_projects:
            self.recent_projects.remove(filepath)

        self.recent_projects.insert(0, filepath)

        # Keep only last 10 projects
        self.recent_projects = self.recent_projects[:10]

        self.settings.setValue("recent_projects", json.dumps(self.recent_projects))

    def get_recent_projects(self) -> list:
        """Get list of recent projects"""
        return self.recent_projects

    def clear_recent_projects(self):
        """Clear recent projects list"""
        self.recent_projects = []
        self.settings.setValue("recent_projects", "[]")

    def get_application_info(self) -> Dict[str, Any]:
        """Get application information"""
        return {
            "name": "Tamaas GUI",
            "version": "1.0.0",
            "theme": self.current_theme,
            "language": self.current_language,
            "recent_projects_count": len(self.recent_projects)
        }
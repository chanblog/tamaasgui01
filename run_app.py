#!/usr/bin/env python3
"""
Simple script to run Tamaas GUI with proper output
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    print("Starting Tamaas GUI...")

    try:
        from PyQt5.QtWidgets import QApplication
        from ui.main_window import TamaasMainWindow

        app = QApplication(sys.argv)

        print("Creating main window...")
        window = TamaasMainWindow()

        print("Showing window...")
        window.show()

        print("Tamaas GUI is now running!")
        print("You can access all features through the menus and tabs.")
        print("Close the window to exit the application.")

        return app.exec_()

    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())
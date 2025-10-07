#!/usr/bin/env python3
"""
Tamaas GUI - Main Application Entry Point
Contact Mechanics GUI Application
"""

import sys
import os
import traceback

# Add the project root to Python path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

from PyQt5.QtWidgets import QApplication, QMessageBox
from ui.main_window import TamaasMainWindow
from core.logger import GuiLogger


def handle_exception(exc_type, exc_value, exc_traceback):
    """Global exception handler"""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return

    error_msg = """
    发生未处理的异常:

    类型: {}
    消息: {}

    追踪信息:
    {}
    """.format(
        exc_type.__name__,
        str(exc_value),
        ''.join(traceback.format_tb(exc_traceback))
    )

    print(error_msg, file=sys.stderr)

    # Show error dialog if GUI is running
    app = QApplication.instance()
    if app:
        QMessageBox.critical(
            None,
            "未处理的异常",
            f"发生未处理的异常:\n\n{exc_type.__name__}: {exc_value}\n\n"
            "详细信息请查看日志文件。"
        )


def main():
    """Main application entry point"""
    # Set up global exception handler
    sys.excepthook = handle_exception

    app = QApplication(sys.argv)
    app.setApplicationName("Tamaas GUI")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Tamaas Project")

    # Setup logging
    logger = GuiLogger()
    logger.info("Tamaas GUI 启动")

    try:
        # Create and show main window
        main_window = TamaasMainWindow()
        main_window.show()

        logger.info("主窗口创建成功")

        # Start event loop
        return_code = app.exec_()

        logger.info("Tamaas GUI 正常退出")
        return return_code

    except Exception as e:
        logger.error(f"应用程序启动失败: {e}")
        QMessageBox.critical(
            None,
            "启动错误",
            f"应用程序启动失败:\n\n{str(e)}\n\n"
            "详细信息请查看日志文件。"
        )
        return 1


if __name__ == "__main__":
    main()
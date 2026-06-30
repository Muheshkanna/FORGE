import sys
import logging
from PySide6.QtWidgets import QApplication
from core.context import AppContext
from ui.main_window import MainWindow

class ForgeApp:
    def __init__(self, context: AppContext):
        self.context = context
        self.qt_app = None

    def run(self):
        logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
        logging.info("Starting Forge IDE...")
        
        # Initialize Qt Application
        self.qt_app = QApplication(sys.argv)
        self.qt_app.setStyleSheet("""
            QComboBox QAbstractItemView {
                background-color: #2D2D2D;
                color: #D4D4D4;
                selection-background-color: #094771;
                border: 1px solid #3C3C3C;
            }
            QMenu {
                background-color: #2D2D2D;
                color: #D4D4D4;
                border: 1px solid #3C3C3C;
            }
            QMenu::item:selected {
                background-color: #094771;
            }
            QMainWindow, QDockWidget {
                background-color: #1E1E1E;
                color: #D4D4D4;
            }
            QDockWidget::title {
                background-color: #252526;
                padding-left: 5px;
            }
        """)
        
        # Initialize UI main window
        self.context.window = MainWindow(self.context)
        self.context.window.show()
        
        # Start Qt main event loop
        sys.exit(self.qt_app.exec())

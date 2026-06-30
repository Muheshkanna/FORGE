from PySide6.QtWidgets import QMainWindow
from core.context import AppContext
from ui.layout.main_layout import MainLayout

class MainWindow(QMainWindow):
    def __init__(self, context: AppContext):
        super().__init__()
        self.context = context
        
        self.setWindowTitle("Forge IDE")
        self.resize(1024, 768)
        
        # Setup modern dark styling colors
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1E1E1E;
            }
            QDockWidget {
                color: #858585;
                font-weight: bold;
            }
            QDockWidget::title {
                background-color: #2D2D2D;
                padding-left: 5px;
                text-align: left;
            }
        """)

        # Initialize the layout orchestrator
        self.layout_manager = MainLayout(self)
        self.layout_manager.setup_ui()

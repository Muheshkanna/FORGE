from PySide6.QtWidgets import QDockWidget, QMainWindow, QMenu
from PySide6.QtCore import Qt
from ui.panels.sidebar_panel import SidebarPanel
from ui.panels.editor_panel import EditorPanel
from ui.panels.console_panel import ConsolePanel
from ui.panels.ai_panel import AIPanel
from ui.panels.learning_dashboard import LearningDashboard
from execution.engine import PythonExecutionEngine
from learning.learn_mode_controller import LearnModeController
from learning.tracker import LearningTracker
from learning.error_parser import parse_traceback
from ml.ml_engine import MLEngine
from ai.context_manager import AIContext

class MainLayout:
    def __init__(self, main_window: QMainWindow):
        self.main_window = main_window
        self.editor_panel = None
        self.console_panel = None
        self.dashboard_panel = None
        self.sidebar_dock = None
        self.console_dock = None
        self.ai_dock = None
        self.dashboard_dock = None
        self.execution_engine = PythonExecutionEngine()
        self.learn_controller = LearnModeController()
        self.tracker = LearningTracker()
        self.ai_context = AIContext()
        self.ml_engine = MLEngine()
        self._last_run_had_error = False
        self._current_dashboard_time_range = "All Time"

    def setup_ui(self):
        # 1. Central Widget (Editor)
        self.editor_panel = EditorPanel(self.main_window)
        self.main_window.setCentralWidget(self.editor_panel)

        # Allow nested docking layouts
        self.main_window.setDockOptions(
            QMainWindow.DockOption.AllowNestedDocks | QMainWindow.DockOption.AnimatedDocks
        )

        # 2. Left Sidebar Dock
        self.sidebar_dock = QDockWidget("Project Explorer", self.main_window)
        self.sidebar_dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self.sidebar_dock.setWidget(SidebarPanel(self.sidebar_dock))
        self.main_window.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.sidebar_dock)

        # 3. Bottom Console Dock
        self.console_dock = QDockWidget("Console / Execution Output", self.main_window)
        self.console_dock.setAllowedAreas(Qt.DockWidgetArea.BottomDockWidgetArea | Qt.DockWidgetArea.TopDockWidgetArea)
        self.console_panel = ConsolePanel(self.console_dock)
        self.console_dock.setWidget(self.console_panel)
        self.main_window.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, self.console_dock)

        # 4. Right AI Assistant Dock
        self.ai_dock = QDockWidget("Forge AI Assistant", self.main_window)
        self.ai_dock.setAllowedAreas(Qt.DockWidgetArea.RightDockWidgetArea | Qt.DockWidgetArea.LeftDockWidgetArea)
        self.ai_panel = AIPanel(self.ai_context, self.ai_dock)
        self.ai_dock.setWidget(self.ai_panel)
        self.main_window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.ai_dock)

        # 5. Learning Dashboard Dock (tabbed with sidebar on left)
        self.dashboard_dock = QDockWidget("Learning Dashboard", self.main_window)
        self.dashboard_dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self.dashboard_panel = LearningDashboard(self.dashboard_dock)
        self.dashboard_dock.setWidget(self.dashboard_panel)
        self.main_window.tabifyDockWidget(self.sidebar_dock, self.dashboard_dock)

        # Ensure closing a dock only hides it (so View menu can restore it)
        for dock in (self.sidebar_dock, self.console_dock, self.ai_dock, self.dashboard_dock):
            dock.setFeatures(
                QDockWidget.DockWidgetFeature.DockWidgetMovable |
                QDockWidget.DockWidgetFeature.DockWidgetFloatable |
                QDockWidget.DockWidgetFeature.DockWidgetClosable
            )

        # 6. Connect Signals
        self._connect_signals()

        # 7. Build View menu
        self._build_view_menu()

        # 8. Initial dashboard refresh
        stats     = self.tracker.get_stats(self._current_dashboard_time_range)
        ml_result = self.ml_engine.analyse(stats)
        self.dashboard_panel.refresh(stats, ml_result)

    def _build_view_menu(self):
        menu_bar = self.main_window.menuBar()
        menu_bar.setStyleSheet("""
            QMenuBar { background-color: #2D2D2D; color: #D4D4D4; }
            QMenuBar::item:selected { background-color: #094771; }
            QMenu { background-color: #2D2D2D; color: #D4D4D4; border: 1px solid #3C3C3C; }
            QMenu::item:selected { background-color: #094771; }
        """)
        view_menu = menu_bar.addMenu("View")
        view_menu.addAction(self.sidebar_dock.toggleViewAction())
        view_menu.addAction(self.dashboard_dock.toggleViewAction())
        view_menu.addSeparator()
        view_menu.addAction(self.console_dock.toggleViewAction())
        view_menu.addAction(self.ai_dock.toggleViewAction())

    def _connect_signals(self):
        # Editor run button -> tracker + execution engine
        self.editor_panel.run_requested.connect(self._on_run_requested)
        # Update context when user selects code
        self.editor_panel.selected_code_changed.connect(
            lambda txt: self.ai_context.update(selected_code=txt)
        )
        
        # Connect Sidebar File Explorer to Editor Panel
        sidebar_panel = self.sidebar_dock.widget()
        sidebar_panel.file_double_clicked.connect(self.editor_panel.load_file)

        # Execution Engine output -> Console Panel
        self.execution_engine.execution_started.connect(self.console_panel.clear_output)
        self.execution_engine.stdout_emitted.connect(self.console_panel.append_stdout)
        
        # Console Panel input -> Execution Engine
        self.console_panel.input_submitted.connect(self.execution_engine.send_input)

        # Learning System Integration
        self.console_panel.learn_mode_toggled.connect(self.learn_controller.set_mode)
        self.execution_engine.stderr_emitted.connect(self._on_stderr)
        self.learn_controller.explanation_ready.connect(self.console_panel.append_stderr)

        self.execution_engine.execution_finished.connect(self._on_execution_finished)
        self.dashboard_panel.time_range_changed.connect(self._on_dashboard_time_range_changed)

    def _on_dashboard_time_range_changed(self, time_range: str):
        self._current_dashboard_time_range = time_range
        stats     = self.tracker.get_stats(time_range)
        ml_result = self.ml_engine.analyse(stats)
        self.dashboard_panel.refresh(stats, ml_result)

    def _on_run_requested(self, code: str):
        self.tracker.record_run()
        self._last_run_had_error = False
        self.execution_engine.run_code(code)

    def _on_stderr(self, raw_stderr: str):
        # Parse and record the error type in the tracker
        error_type, _ = parse_traceback(raw_stderr)
        if error_type and error_type != "UnknownError":
            self.tracker.record_error(error_type)
            self._last_run_had_error = True
        # Update AI context with the last error text
        self.ai_context.update(last_error=raw_stderr)
        # Forward to the learning controller for explanation
        self.learn_controller.process_stderr(raw_stderr)

    def _on_execution_finished(self):
        # If the last run was clean, record a fix (if there was a prior error)
        if not self._last_run_had_error:
            self.tracker.record_fix()
        self.console_panel.append_stdout("\n--- Execution Finished ---\n")
        # Run ML analysis and refresh dashboard
        stats     = self.tracker.get_stats(self._current_dashboard_time_range)
        ml_result = self.ml_engine.analyse(stats)
        self.dashboard_panel.refresh(stats, ml_result)
        # Update AI context with any weak topics from ML analysis (if provided)
        if isinstance(ml_result, dict) and "weak_topics" in ml_result:
            self.ai_context.update(weak_topics=ml_result["weak_topics"])

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QScrollArea, QPushButton, QComboBox
)
from PySide6.QtCore import Qt, Signal


class _StatCard(QWidget):
    """A single stat card displaying a label and a value."""
    def __init__(self, label: str, value: str, accent: str = "#0E639C", parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QWidget {{
                background-color: #252526;
                border: 1px solid #3C3C3C;
                border-left: 3px solid {accent};
                border-radius: 4px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)

        self.value_label = QLabel(value, self)
        self.value_label.setStyleSheet(f"color: {accent}; font-size: 22pt; font-weight: bold; border: none;")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        self.title_label = QLabel(label, self)
        self.title_label.setStyleSheet("color: #858585; font-size: 8pt; border: none;")

        layout.addWidget(self.value_label)
        layout.addWidget(self.title_label)

    def set_value(self, value: str):
        self.value_label.setText(value)


class _ErrorRow(QWidget):
    """A single row in the error breakdown table."""
    def __init__(self, error_type: str, count: int, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)

        name = QLabel(error_type, self)
        name.setStyleSheet("color: #F44747; font-family: Consolas, monospace;")

        count_label = QLabel(str(count), self)
        count_label.setStyleSheet("color: #D4D4D4; font-weight: bold;")
        count_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        layout.addWidget(name)
        layout.addStretch()
        layout.addWidget(count_label)


class _RecommendationCard(QWidget):
    """A card showing one ML-identified weak topic."""
    def __init__(self, rank: int, topic: str, confidence: float,
                 suggestion: str, error_count: int, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QWidget {
                background-color: #252526;
                border: 1px solid #3C3C3C;
                border-radius: 4px;
            }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(3)

        # Top row: rank badge + topic + confidence bar
        top_row = QHBoxLayout()
        rank_badge = QLabel(f"#{rank}", self)
        rank_badge.setStyleSheet(
            "color: #1E1E1E; background-color: #569CD6; font-weight: bold;"
            " font-size: 9pt; padding: 1px 5px; border-radius: 3px; border: none;"
        )
        rank_badge.setFixedWidth(28)

        topic_label = QLabel(topic, self)
        topic_label.setStyleSheet("color: #D4D4D4; font-weight: bold; font-size: 10pt; border: none;")

        conf_label = QLabel(f"{confidence}%", self)
        bar_color = "#F44747" if confidence >= 70 else "#DCDCAA" if confidence >= 40 else "#4EC9B0"
        conf_label.setStyleSheet(f"color: {bar_color}; font-weight: bold; font-size: 10pt; border: none;")

        top_row.addWidget(rank_badge)
        top_row.addWidget(topic_label)
        top_row.addStretch()
        top_row.addWidget(conf_label)
        layout.addLayout(top_row)

        # Suggestion text
        suggestion_label = QLabel(suggestion, self)
        suggestion_label.setStyleSheet("color: #858585; font-size: 8pt; border: none;")
        suggestion_label.setWordWrap(True)
        layout.addWidget(suggestion_label)

        # Error count footer
        count_label = QLabel(f"{error_count} occurrence(s) logged", self)
        count_label.setStyleSheet("color: #555; font-size: 7pt; border: none;")
        layout.addWidget(count_label)


class LearningDashboard(QWidget):
    time_range_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: #1E1E1E;")

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(10)

        # ── Header ──────────────────────────────────────────────────────────
        header_layout = QHBoxLayout()
        header = QLabel("Learning Progress", self)
        header.setStyleSheet("color: #D4D4D4; font-size: 13pt; font-weight: bold;")
        
        self.time_combo = QComboBox(self)
        self.time_combo.addItems(["Today", "This Week", "This Month", "All Time"])
        self.time_combo.setCurrentText("All Time")
        self.time_combo.setStyleSheet("""
            QComboBox {
                background-color: #3C3C3C;
                color: #D4D4D4;
                border: 1px solid #555;
                padding: 2px 8px;
                border-radius: 3px;
                font-size: 9pt;
            }
        """)
        self.time_combo.currentTextChanged.connect(self.time_range_changed.emit)
        
        header_layout.addWidget(header)
        header_layout.addStretch()
        header_layout.addWidget(self.time_combo)
        
        root_layout.addLayout(header_layout)

        # ── Stat cards ──────────────────────────────────────────────────────
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(8)
        self.card_sessions = _StatCard("Total Sessions", "0", "#569CD6")
        self.card_runs     = _StatCard("Total Runs",     "0", "#4EC9B0")
        self.card_errors   = _StatCard("Total Errors",   "0", "#F44747")
        self.card_common   = _StatCard("Top Error Type", "—", "#DCDCAA")
        for card in (self.card_sessions, self.card_runs, self.card_errors, self.card_common):
            cards_layout.addWidget(card)
        root_layout.addLayout(cards_layout)

        # Avg fix time
        self.fix_time_label = QLabel("Avg. time to fix errors: —", self)
        self.fix_time_label.setStyleSheet("color: #858585; font-size: 9pt;")
        root_layout.addWidget(self.fix_time_label)

        self._divider(root_layout)

        # ── ML: Next Learning Area ───────────────────────────────────────────
        next_title = QLabel("📌  Study Next", self)
        next_title.setStyleSheet("color: #858585; font-size: 9pt; font-weight: bold;")
        root_layout.addWidget(next_title)

        self.next_area_label = QLabel("Run some code to generate recommendations.", self)
        self.next_area_label.setStyleSheet(
            "color: #569CD6; font-size: 10pt; font-weight: bold;"
            " background-color: #252526; padding: 6px 10px; border-radius: 4px;"
        )
        self.next_area_label.setWordWrap(True)
        root_layout.addWidget(self.next_area_label)

        self._divider(root_layout)

        # ── ML: Weak Topics ─────────────────────────────────────────────────
        weak_title = QLabel("🧠  Weak Topics (ML Analysis)", self)
        weak_title.setStyleSheet("color: #858585; font-size: 9pt; font-weight: bold;")
        root_layout.addWidget(weak_title)

        scroll_ml = QScrollArea(self)
        scroll_ml.setWidgetResizable(True)
        scroll_ml.setStyleSheet("QScrollArea { border: none; }")

        self.ml_container = QWidget()
        self.ml_container.setStyleSheet("background-color: #1E1E1E;")
        self.ml_layout = QVBoxLayout(self.ml_container)
        self.ml_layout.setContentsMargins(0, 0, 0, 0)
        self.ml_layout.setSpacing(6)
        self.ml_layout.addStretch()

        scroll_ml.setWidget(self.ml_container)
        root_layout.addWidget(scroll_ml, 1)

        self._divider(root_layout)

        # ── Error Breakdown ─────────────────────────────────────────────────
        breakdown_title = QLabel("Error Breakdown", self)
        breakdown_title.setStyleSheet("color: #858585; font-size: 9pt; font-weight: bold;")
        root_layout.addWidget(breakdown_title)

        scroll_err = QScrollArea(self)
        scroll_err.setWidgetResizable(True)
        scroll_err.setStyleSheet("QScrollArea { border: none; }")
        scroll_err.setMaximumHeight(120)

        self.breakdown_container = QWidget()
        self.breakdown_container.setStyleSheet("background-color: #1E1E1E;")
        self.breakdown_layout = QVBoxLayout(self.breakdown_container)
        self.breakdown_layout.setContentsMargins(0, 0, 0, 0)
        self.breakdown_layout.setSpacing(2)
        self.breakdown_layout.addStretch()

        scroll_err.setWidget(self.breakdown_container)
        root_layout.addWidget(scroll_err)

    # ── Public interface ─────────────────────────────────────────────────────

    def refresh(self, stats: dict, ml_result: dict | None = None):
        """Update all stat cards, ML recommendations, and error breakdown."""
        self.card_sessions.set_value(str(stats.get("total_sessions", 0)))
        self.card_runs.set_value(str(stats.get("total_runs", 0)))
        self.card_errors.set_value(str(stats.get("total_errors", 0)))
        self.card_common.set_value(stats.get("most_common_error", "—"))

        avg = stats.get("avg_fix_time_sec")
        self.fix_time_label.setText(
            f"Avg. time to fix errors: {avg}s" if avg else "Avg. time to fix errors: —"
        )

        if ml_result:
            self._refresh_ml(ml_result)

        self._refresh_errors(stats.get("error_types", {}))

    # ── Private helpers ───────────────────────────────────────────────────────

    def _refresh_ml(self, ml_result: dict):
        self.next_area_label.setText(ml_result.get("next_area", "—"))

        # Clear old recommendation cards
        while self.ml_layout.count() > 1:
            item = self.ml_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        weak_topics = ml_result.get("weak_topics", [])
        if not weak_topics:
            placeholder = QLabel("No weak topics detected yet. Keep coding!", self.ml_container)
            placeholder.setStyleSheet("color: #555; font-style: italic;")
            self.ml_layout.insertWidget(0, placeholder)
        else:
            for i, rec in enumerate(weak_topics[:5]):   # show top 5
                card = _RecommendationCard(
                    rank=i + 1,
                    topic=rec["topic"],
                    confidence=rec["confidence"],
                    suggestion=rec["suggestion"],
                    error_count=rec["error_count"],
                    parent=self.ml_container,
                )
                self.ml_layout.insertWidget(i, card)

    def _refresh_errors(self, error_types: dict):
        while self.breakdown_layout.count() > 1:
            item = self.breakdown_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not error_types:
            placeholder = QLabel("No errors recorded yet.", self.breakdown_container)
            placeholder.setStyleSheet("color: #555; font-style: italic;")
            self.breakdown_layout.insertWidget(0, placeholder)
        else:
            sorted_errors = sorted(error_types.items(), key=lambda x: x[1], reverse=True)
            for i, (etype, count) in enumerate(sorted_errors):
                row = _ErrorRow(etype, count, self.breakdown_container)
                if i % 2 == 0:
                    row.setStyleSheet("background-color: #252526;")
                self.breakdown_layout.insertWidget(i, row)

    def _divider(self, layout: QVBoxLayout):
        line = QFrame(self)
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #3C3C3C;")
        layout.addWidget(line)

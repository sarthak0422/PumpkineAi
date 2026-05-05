from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTextEdit, QPushButton,
    QLabel, QHBoxLayout, QLineEdit, QFrame
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QMovie
from main import listen, process_command, say_intro, stop_speaking
from threading import Thread
import sys
import re


# ── Voice listener thread ─────────────────────────────────────────
class VoiceThread(QThread):
    heard = pyqtSignal(str)
    failed = pyqtSignal()

    def run(self):
        text = listen()
        if text and text.strip():
            self.heard.emit(text.strip())
        else:
            self.failed.emit()


# ── Command processor thread ──────────────────────────────────────
class CommandThread(QThread):
    response_ready = pyqtSignal(str)
    start_thinking = pyqtSignal()
    end_thinking = pyqtSignal()

    def __init__(self, prompt):
        super().__init__()
        self.prompt = prompt
        self._response_emitted = False

    def _on_response(self, text):
        # Called by process_command as soon as text is ready
        if not self._response_emitted:
            self._response_emitted = True
            self.response_ready.emit(text)

    def run(self):
        self.start_thinking.emit()
        process_command(self.prompt, on_response=self._on_response)
        # Safety net: if nothing was emitted (shouldn't happen), emit empty
        if not self._response_emitted:
            self.response_ready.emit("")
        self.end_thinking.emit()


# ── Main Window ───────────────────────────────────────────────────
class PumpkinAIChat(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PumpkinAI")
        self.setMinimumSize(500, 600)
        self.resize(650, 750)
        self._apply_theme()
        self._build_ui()
        Thread(target=say_intro, daemon=True).start()

    def _apply_theme(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #0D0D0D;
                color: #F0EDE6;
                font-family: 'Consolas', 'Courier New', monospace;
            }
            QScrollBar:vertical {
                background: #1A1A1A;
                width: 6px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: #FF5E3A;
                border-radius: 3px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

    def _build_ui(self):
        root = QVBoxLayout()
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header ────────────────────────────────────────────────
        header = QFrame()
        header.setFixedHeight(130)
        header.setStyleSheet("background-color: #111111; border-bottom: 1px solid #1E1E1E;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(24, 16, 24, 16)

        self.pumpkin_label = QLabel()
        self.pumpkin_label.setFixedSize(90, 90)
        self.pumpkin_movie = QMovie("pumpkin_animation.gif")
        self.pumpkin_movie.setScaledSize(QSize(90, 90))
        self.pumpkin_label.setMovie(self.pumpkin_movie)
        self.pumpkin_movie.start()

        title_block = QVBoxLayout()
        title_block.setSpacing(2)

        title = QLabel("PUMPKIN AI")
        title.setStyleSheet("font-size:26px; font-weight:bold; color:#FF5E3A; letter-spacing:4px;")

        subtitle = QLabel("voice · intelligence · action")
        subtitle.setStyleSheet("font-size:11px; color:#444; letter-spacing:2px;")

        self.status_dot = QLabel("● ONLINE")
        self.status_dot.setStyleSheet("font-size:10px; color:#3DFF8F; letter-spacing:1px;")

        title_block.addWidget(title)
        title_block.addWidget(subtitle)
        title_block.addWidget(self.status_dot)

       # 👉 Create a container widget
        container_widget = QWidget()
        container_layout = QHBoxLayout(container_widget)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(16)

        container_layout.addWidget(self.pumpkin_label)
        container_layout.addLayout(title_block)

        # 👉 Center the container
        header_layout.addStretch()
        header_layout.addWidget(container_widget)
        header_layout.addStretch()
        root.addWidget(header)

        # ── Chat Area ─────────────────────────────────────────────
        self.chat_area = QTextEdit()
        self.chat_area.setReadOnly(True)
        self.chat_area.setStyleSheet("""
            QTextEdit {
                background-color: #0D0D0D;
                color: #E0DDD6;
                border: none;
                font-size: 14px;
                font-family: 'Consolas', monospace;
                padding: 20px 28px;
            }
        """)
        self.chat_area.append(
            "<span style='color:#2A2A2A; font-size:12px;'>── session started ──</span>"
        )
        root.addWidget(self.chat_area, stretch=1)

        # ── Divider ───────────────────────────────────────────────
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet("background-color: #1A1A1A;")
        root.addWidget(divider)

        # ── Input Bar ─────────────────────────────────────────────
        input_bar = QFrame()
        input_bar.setFixedHeight(80)
        input_bar.setStyleSheet("background-color: #111111;")
        input_layout = QHBoxLayout(input_bar)
        input_layout.setContentsMargins(20, 14, 20, 14)
        input_layout.setSpacing(10)

        self.input_line = QLineEdit()
        self.input_line.setPlaceholderText("type a command or click 🎤 to speak...")
        self.input_line.setStyleSheet("""
            QLineEdit {
                background-color: #1A1A1A;
                color: #F0EDE6;
                border: 1px solid #2A2A2A;
                border-radius: 8px;
                font-size: 14px;
                padding: 10px 16px;
                font-family: 'Consolas', monospace;
            }
            QLineEdit:focus { border: 1px solid #FF5E3A; }
            QLineEdit:disabled { color: #444; border-color: #1A1A1A; }
        """)
        self.input_line.returnPressed.connect(self.handle_text_input)

        self.talk_btn = QPushButton("🎤")
        self.talk_btn.setFixedSize(46, 46)
        self.talk_btn.setToolTip("Click to speak")
        self.talk_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF5E3A; color: white;
                font-size: 18px; border-radius: 8px; border: none;
            }
            QPushButton:hover { background-color: #FF7A5C; }
            QPushButton:pressed { background-color: #E04020; }
            QPushButton:disabled { background-color: #2A2A2A; color: #444; }
        """)
        self.talk_btn.clicked.connect(self.handle_voice)

        self.send_btn = QPushButton("↵")
        self.send_btn.setFixedSize(46, 46)
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: #1A1A1A; color: #FF5E3A;
                font-size: 20px; font-weight: bold;
                border-radius: 8px; border: 1px solid #2A2A2A;
            }
            QPushButton:hover { background-color: #222; }
            QPushButton:disabled { color: #333; border-color: #1A1A1A; }
        """)
        self.send_btn.clicked.connect(self.handle_text_input)

        self.stop_btn = QPushButton("■")
        self.stop_btn.setFixedSize(46, 46)
        self.stop_btn.setToolTip("Stop")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #1A1A1A; color: #444;
                font-size: 16px; border-radius: 8px; border: 1px solid #2A2A2A;
            }
            QPushButton:enabled { color: #FF5E3A; }
            QPushButton:hover:enabled { background-color: #222; }
        """)
        self.stop_btn.clicked.connect(self.stop_response)
        self.stop_btn.setEnabled(False)

        input_layout.addWidget(self.input_line)
        input_layout.addWidget(self.talk_btn)
        input_layout.addWidget(self.send_btn)
        input_layout.addWidget(self.stop_btn)
        root.addWidget(input_bar)

        self.setLayout(root)

    # ── UI Helpers ────────────────────────────────────────────────

    def set_status(self, text, color="#3DFF8F"):
        self.status_dot.setText(text)
        self.status_dot.setStyleSheet(f"font-size:10px; color:{color}; letter-spacing:1px;")

    def _set_input_enabled(self, enabled: bool):
        self.talk_btn.setEnabled(enabled)
        self.send_btn.setEnabled(enabled)
        self.input_line.setEnabled(enabled)
        if enabled:
            self.input_line.setFocus()

    def _append_you(self, text):
        self.chat_area.append(
            f"<br><span style='color:#555; font-size:11px; letter-spacing:2px;'>YOU</span>"
            f"<br><span style='color:#BBBBBB; font-size:14px;'>{text}</span>"
        )
        self._scroll_bottom()

    def _append_pumpkin(self, text):
        if not text or not text.strip():
            return
        clean = re.sub(r'[*_`#~]+', '', text).strip()
        self.chat_area.append(
            f"<br><span style='color:#FF5E3A; font-size:11px; letter-spacing:2px;'>PUMPKIN</span>"
            f"<br><span style='color:#E0DDD6; font-size:14px;'>{clean}</span><br>"
        )
        self._scroll_bottom()

    def _scroll_bottom(self):
        self.chat_area.verticalScrollBar().setValue(
            self.chat_area.verticalScrollBar().maximum()
        )

    # ── Voice Flow ────────────────────────────────────────────────

    def handle_voice(self):
        self._set_input_enabled(False)
        self.stop_btn.setEnabled(False)
        self.set_status("● LISTENING", "#5EA4FF")
        self.chat_area.append(
            "<span style='color:#2A2A2A; font-size:12px;'>── listening ──</span>"
        )
        self.repaint()

        self.voice_thread = VoiceThread()
        self.voice_thread.heard.connect(self._on_voice_heard)
        self.voice_thread.failed.connect(self._on_voice_failed)
        self.voice_thread.start()

    def _on_voice_heard(self, text):
        self._append_you(text)
        self._dispatch(text)

    def _on_voice_failed(self):
        self.chat_area.append(
            "<span style='color:#444; font-size:12px;'>── could not understand, try again ──</span>"
        )
        self._set_input_enabled(True)
        self.set_status("● ONLINE", "#3DFF8F")

    # ── Text Input Flow ───────────────────────────────────────────

    def handle_text_input(self):
        text = self.input_line.text().strip()
        if not text:
            return
        self.input_line.clear()
        self._append_you(text)
        self._dispatch(text)

    # ── Shared Dispatch ───────────────────────────────────────────

    def _dispatch(self, text):
        self._set_input_enabled(False)
        self.stop_btn.setEnabled(True)
        self.set_status("● THINKING", "#FFB830")

        self.cmd_thread = CommandThread(text)
        self.cmd_thread.response_ready.connect(self._on_response_ready)
        self.cmd_thread.start_thinking.connect(self._on_start_thinking)
        self.cmd_thread.end_thinking.connect(self._on_end_thinking)
        self.cmd_thread.start()

    def _on_start_thinking(self):
        self.pumpkin_movie.start()

    def _on_response_ready(self, response):
        self._append_pumpkin(response)
        self.set_status("● SPEAKING", "#FF5E3A")

    def _on_end_thinking(self):
        self.pumpkin_movie.jumpToFrame(0)
        self._set_input_enabled(True)
        self.stop_btn.setEnabled(False)
        self.set_status("● ONLINE", "#3DFF8F")

    def stop_response(self):
    # Stop AI generation thread
        if hasattr(self, "cmd_thread") and self.cmd_thread.isRunning():
            self.cmd_thread.terminate()

    # 🔥 Stop TTS immediately
        stop_speaking()

        self.chat_area.append(
        "<span style='color:#444; font-size:12px;'>── stopped ──</span>"
    )

        self._set_input_enabled(True)
        self.stop_btn.setEnabled(False)
        self.set_status("● ONLINE", "#3DFF8F")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = PumpkinAIChat()
    window.show()
    sys.exit(app.exec())
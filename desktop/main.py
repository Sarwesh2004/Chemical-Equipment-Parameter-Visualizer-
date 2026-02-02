"""
Chemical Equipment Parameter Visualizer - Desktop Application
PyQt5 + Matplotlib frontend connected to Django backend
"""
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPalette, QColor
from app.main_window import MainWindow


def setup_dark_theme(app):
    """Apply dark theme to the application"""
    app.setStyle('Fusion')
    
    palette = QPalette()
    
    # Dark colors
    palette.setColor(QPalette.Window, QColor(26, 34, 53))
    palette.setColor(QPalette.WindowText, QColor(240, 244, 255))
    palette.setColor(QPalette.Base, QColor(18, 24, 41))
    palette.setColor(QPalette.AlternateBase, QColor(26, 34, 53))
    palette.setColor(QPalette.ToolTipBase, QColor(240, 244, 255))
    palette.setColor(QPalette.ToolTipText, QColor(240, 244, 255))
    palette.setColor(QPalette.Text, QColor(240, 244, 255))
    palette.setColor(QPalette.Button, QColor(35, 45, 69))
    palette.setColor(QPalette.ButtonText, QColor(240, 244, 255))
    palette.setColor(QPalette.BrightText, QColor(255, 255, 255))
    palette.setColor(QPalette.Link, QColor(99, 102, 241))
    palette.setColor(QPalette.Highlight, QColor(99, 102, 241))
    palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    
    # Disabled colors
    palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor(128, 128, 128))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(128, 128, 128))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(128, 128, 128))
    
    app.setPalette(palette)
    
    # Set stylesheet for additional styling
    app.setStyleSheet("""
        QMainWindow, QDialog {
            background-color: #0a0f1c;
        }
        QLabel {
            color: #f0f4ff;
        }
        QPushButton {
            background-color: #232d45;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 10px 20px;
            color: #f0f4ff;
            font-weight: 500;
        }
        QPushButton:hover {
            background-color: #2d3a56;
            border-color: #6366f1;
        }
        QPushButton:pressed {
            background-color: #1a2235;
        }
        QPushButton#primary {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6366f1, stop:1 #8b5cf6);
            border: none;
        }
        QPushButton#primary:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #818cf8, stop:1 #a78bfa);
        }
        QLineEdit {
            background-color: #121829;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            padding: 10px;
            color: #f0f4ff;
        }
        QLineEdit:focus {
            border-color: #6366f1;
        }
        QTableWidget {
            background-color: #1a2235;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
            gridline-color: rgba(255, 255, 255, 0.1);
        }
        QTableWidget::item {
            padding: 8px;
            color: #8892a8;
        }
        QTableWidget::item:selected {
            background-color: rgba(99, 102, 241, 0.3);
        }
        QHeaderView::section {
            background-color: #121829;
            color: #f0f4ff;
            font-weight: 600;
            padding: 10px;
            border: none;
            border-bottom: 1px solid rgba(255, 255, 255, 0.1);
        }
        QScrollBar:vertical {
            background-color: #1a2235;
            width: 10px;
            border-radius: 5px;
        }
        QScrollBar::handle:vertical {
            background-color: #3d4a66;
            border-radius: 5px;
            min-height: 20px;
        }
        QScrollBar::handle:vertical:hover {
            background-color: #6366f1;
        }
        QListWidget {
            background-color: #1a2235;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 8px;
        }
        QListWidget::item {
            padding: 12px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }
        QListWidget::item:selected {
            background-color: rgba(99, 102, 241, 0.2);
            border-left: 3px solid #6366f1;
        }
        QListWidget::item:hover {
            background-color: #232d45;
        }
        QGroupBox {
            background-color: rgba(26, 34, 53, 0.7);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            margin-top: 12px;
            padding-top: 16px;
            font-weight: 600;
        }
        QGroupBox::title {
            color: #f0f4ff;
            subcontrol-origin: margin;
            left: 16px;
            padding: 0 8px;
        }
    """)


def main():
    # Enable High DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    app.setApplicationName("Chemical Equipment Visualizer")
    
    # Set font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Apply dark theme
    setup_dark_theme(app)
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()

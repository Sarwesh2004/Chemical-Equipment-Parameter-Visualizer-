"""
Main Window for the Chemical Equipment Visualizer Desktop App
"""
import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QFileDialog, QLabel, QTableWidget, QTableWidgetItem,
    QListWidget, QListWidgetItem, QGroupBox, QMessageBox, QSplitter,
    QStackedWidget, QLineEdit, QDialog, QFormLayout, QDialogButtonBox,
    QFrame
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont

from .api_client import api_client
from .chart_widget import ChartWidget


class UploadThread(QThread):
    """Background thread for file upload"""
    success = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
    
    def run(self):
        try:
            result = api_client.upload_csv(self.file_path)
            self.success.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class LoginDialog(QDialog):
    """Login/Register dialog"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Login")
        self.setFixedSize(350, 280)
        self.user_data = None
        
        layout = QVBoxLayout(self)
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        
        # Title
        title = QLabel("🔐 Welcome Back")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Form
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        form_layout.addRow("Username:", self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Password:", self.password_input)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_box = QDialogButtonBox()
        
        self.login_btn = QPushButton("Login")
        self.login_btn.setObjectName("primary")
        self.login_btn.clicked.connect(self.handle_login)
        button_box.addButton(self.login_btn, QDialogButtonBox.AcceptRole)
        
        self.register_btn = QPushButton("Register")
        self.register_btn.clicked.connect(self.handle_register)
        button_box.addButton(self.register_btn, QDialogButtonBox.ActionRole)
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        button_box.addButton(self.cancel_btn, QDialogButtonBox.RejectRole)
        
        layout.addWidget(button_box)
    
    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter username and password")
            return
        
        try:
            result = api_client.login(username, password)
            self.user_data = result.get("user")
            self.accept()
        except Exception as e:
            QMessageBox.warning(self, "Login Failed", str(e))
    
    def handle_register(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter username and password")
            return
        
        try:
            result = api_client.register(username, password)
            self.user_data = result.get("user")
            self.accept()
        except Exception as e:
            QMessageBox.warning(self, "Registration Failed", str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚗️ Chemical Equipment Visualizer")
        self.setMinimumSize(1280, 800)
        
        self.equipment_data = []
        self.summary_data = {}
        self.history_data = []
        self.active_upload_id = None
        self.user = None
        
        self.setup_ui()
        self.load_history()
    
    def setup_ui(self):
        """Initialize the user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(16)
        main_layout.setContentsMargins(16, 16, 16, 16)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Content splitter
        splitter = QSplitter(Qt.Horizontal)
        
        # Left panel (main content)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(16)
        
        # Upload section
        upload_group = self.create_upload_section()
        left_layout.addWidget(upload_group)
        
        # Summary cards
        self.summary_widget = self.create_summary_section()
        left_layout.addWidget(self.summary_widget)
        
        # Charts
        self.chart_widget = ChartWidget()
        left_layout.addWidget(self.chart_widget, 1)
        
        # Table
        self.table_group = self.create_table_section()
        left_layout.addWidget(self.table_group)
        
        splitter.addWidget(left_panel)
        
        # Right panel (history)
        right_panel = self.create_history_section()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([900, 300])
        main_layout.addWidget(splitter, 1)
    
    def create_header(self):
        """Create header with logo and actions"""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: rgba(26, 34, 53, 0.7);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px;
                padding: 12px;
            }
        """)
        
        layout = QHBoxLayout(header)
        
        # Logo
        logo = QLabel("⚗️ Chemical Equipment Visualizer")
        logo.setFont(QFont("Segoe UI", 16, QFont.Bold))
        logo.setStyleSheet("color: #818cf8;")
        layout.addWidget(logo)
        
        layout.addStretch()
        
        # PDF Button
        self.pdf_btn = QPushButton("📄 Download PDF")
        self.pdf_btn.clicked.connect(self.download_pdf)
        self.pdf_btn.setEnabled(False)
        layout.addWidget(self.pdf_btn)
        
        # User section
        self.user_label = QLabel("")
        layout.addWidget(self.user_label)
        
        self.login_btn = QPushButton("🔐 Login")
        self.login_btn.clicked.connect(self.show_login)
        layout.addWidget(self.login_btn)
        
        return header
    
    def create_upload_section(self):
        """Create file upload section"""
        group = QGroupBox("📁 Upload CSV File")
        layout = QHBoxLayout(group)
        
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("color: #8892a8;")
        layout.addWidget(self.file_label, 1)
        
        browse_btn = QPushButton("📂 Browse")
        browse_btn.setObjectName("primary")
        browse_btn.clicked.connect(self.browse_file)
        layout.addWidget(browse_btn)
        
        self.upload_btn = QPushButton("📤 Upload")
        self.upload_btn.clicked.connect(self.upload_file)
        self.upload_btn.setEnabled(False)
        layout.addWidget(self.upload_btn)
        
        return group
    
    def create_summary_section(self):
        """Create summary statistics section"""
        group = QGroupBox("📊 Summary Statistics")
        layout = QHBoxLayout(group)
        layout.setSpacing(16)
        
        self.stat_labels = {}
        stats = [
            ("total", "📦 Total Equipment", "0"),
            ("flowrate", "💨 Avg Flowrate", "0"),
            ("pressure", "🔥 Avg Pressure", "0"),
            ("temperature", "🌡️ Avg Temperature", "0°"),
        ]
        
        for key, title, default in stats:
            stat_frame = QFrame()
            stat_frame.setStyleSheet("""
                QFrame {
                    background-color: rgba(99, 102, 241, 0.1);
                    border: 1px solid rgba(99, 102, 241, 0.3);
                    border-radius: 8px;
                    padding: 12px;
                }
            """)
            stat_layout = QVBoxLayout(stat_frame)
            
            value_label = QLabel(default)
            value_label.setFont(QFont("Segoe UI", 24, QFont.Bold))
            value_label.setStyleSheet("color: #818cf8;")
            value_label.setAlignment(Qt.AlignCenter)
            stat_layout.addWidget(value_label)
            
            title_label = QLabel(title)
            title_label.setStyleSheet("color: #8892a8; font-size: 11px;")
            title_label.setAlignment(Qt.AlignCenter)
            stat_layout.addWidget(title_label)
            
            self.stat_labels[key] = value_label
            layout.addWidget(stat_frame)
        
        return group
    
    def create_table_section(self):
        """Create data table section"""
        group = QGroupBox("📋 Equipment Data")
        layout = QVBoxLayout(group)
        
        self.data_table = QTableWidget()
        self.data_table.setColumnCount(5)
        self.data_table.setHorizontalHeaderLabels([
            "Equipment Name", "Type", "Flowrate", "Pressure", "Temperature"
        ])
        self.data_table.horizontalHeader().setStretchLastSection(True)
        self.data_table.setAlternatingRowColors(True)
        self.data_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.data_table.setSelectionBehavior(QTableWidget.SelectRows)
        
        layout.addWidget(self.data_table)
        return group
    
    def create_history_section(self):
        """Create upload history section"""
        group = QGroupBox("📜 Upload History")
        layout = QVBoxLayout(group)
        
        self.history_list = QListWidget()
        self.history_list.itemClicked.connect(self.on_history_select)
        layout.addWidget(self.history_list)
        
        return group
    
    def browse_file(self):
        """Open file browser dialog"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select CSV File", "", "CSV Files (*.csv)"
        )
        if file_path:
            self.selected_file = file_path
            self.file_label.setText(os.path.basename(file_path))
            self.file_label.setStyleSheet("color: #10b981;")
            self.upload_btn.setEnabled(True)
    
    def upload_file(self):
        """Upload selected file to backend"""
        if not hasattr(self, 'selected_file'):
            return
        
        self.upload_btn.setEnabled(False)
        self.upload_btn.setText("⏳ Uploading...")
        
        self.upload_thread = UploadThread(self.selected_file)
        self.upload_thread.success.connect(self.on_upload_success)
        self.upload_thread.error.connect(self.on_upload_error)
        self.upload_thread.start()
    
    def on_upload_success(self, result):
        """Handle successful upload"""
        self.upload_btn.setText("📤 Upload")
        self.upload_btn.setEnabled(True)
        
        self.active_upload_id = result.get("upload_id")
        self.summary_data = result.get("summary", {})
        
        self.update_summary()
        self.load_history()
        self.load_equipment_data(self.active_upload_id)
        self.pdf_btn.setEnabled(True)
        
        QMessageBox.information(
            self, "Success", 
            f"Successfully uploaded {result.get('records', 0)} equipment records!"
        )
    
    def on_upload_error(self, error):
        """Handle upload error"""
        self.upload_btn.setText("📤 Upload")
        self.upload_btn.setEnabled(True)
        QMessageBox.warning(self, "Upload Failed", error)
    
    def load_history(self):
        """Load upload history from backend"""
        try:
            self.history_data = api_client.get_history()
            self.history_list.clear()
            
            for item in self.history_data:
                list_item = QListWidgetItem()
                list_item.setText(f"📄 {item['filename']}\n   📊 {item['total_records']} records")
                list_item.setData(Qt.UserRole, item['id'])
                self.history_list.addItem(list_item)
            
            if self.history_data and not self.active_upload_id:
                first_id = self.history_data[0]['id']
                self.load_equipment_data(first_id)
                self.history_list.setCurrentRow(0)
        except Exception as e:
            print(f"Error loading history: {e}")
    
    def on_history_select(self, item):
        """Handle history item selection"""
        upload_id = item.data(Qt.UserRole)
        self.load_equipment_data(upload_id)
    
    def load_equipment_data(self, upload_id):
        """Load equipment data for selected upload"""
        try:
            self.active_upload_id = upload_id
            self.equipment_data = api_client.get_equipment(upload_id)
            self.summary_data = api_client.get_summary(upload_id)
            
            self.update_table()
            self.update_summary()
            self.chart_widget.update_charts(self.equipment_data, self.summary_data)
            self.pdf_btn.setEnabled(True)
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def update_table(self):
        """Update the data table with equipment data"""
        self.data_table.setRowCount(len(self.equipment_data))
        
        for row, eq in enumerate(self.equipment_data):
            self.data_table.setItem(row, 0, QTableWidgetItem(eq.get('name', '')))
            self.data_table.setItem(row, 1, QTableWidgetItem(eq.get('type', '')))
            self.data_table.setItem(row, 2, QTableWidgetItem(f"{eq.get('flowrate', 0):.1f}"))
            self.data_table.setItem(row, 3, QTableWidgetItem(f"{eq.get('pressure', 0):.1f}"))
            self.data_table.setItem(row, 4, QTableWidgetItem(f"{eq.get('temperature', 0):.1f}°"))
    
    def update_summary(self):
        """Update summary statistics display"""
        self.stat_labels['total'].setText(str(self.summary_data.get('total_count', 0)))
        self.stat_labels['flowrate'].setText(f"{self.summary_data.get('avg_flowrate', 0):.1f}")
        self.stat_labels['pressure'].setText(f"{self.summary_data.get('avg_pressure', 0):.1f}")
        self.stat_labels['temperature'].setText(f"{self.summary_data.get('avg_temperature', 0):.1f}°")
    
    def download_pdf(self):
        """Download PDF report"""
        if not self.active_upload_id:
            return
        
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF Report", f"equipment_report_{self.active_upload_id}.pdf",
            "PDF Files (*.pdf)"
        )
        
        if save_path:
            try:
                api_client.download_pdf(self.active_upload_id, save_path)
                QMessageBox.information(self, "Success", f"PDF saved to:\n{save_path}")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to download PDF: {e}")
    
    def show_login(self):
        """Show login dialog"""
        dialog = LoginDialog(self)
        if dialog.exec_() == QDialog.Accepted and dialog.user_data:
            self.user = dialog.user_data
            self.user_label.setText(f"👤 {self.user.get('username', '')}")
            self.login_btn.setText("Logout")
            self.login_btn.clicked.disconnect()
            self.login_btn.clicked.connect(self.logout)
            self.load_history()
    
    def logout(self):
        """Logout current user"""
        api_client.logout()
        self.user = None
        self.user_label.setText("")
        self.login_btn.setText("🔐 Login")
        self.login_btn.clicked.disconnect()
        self.login_btn.clicked.connect(self.show_login)
        self.load_history()

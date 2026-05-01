import pyqtgraph as pg
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QComboBox, QPushButton, QTextEdit, QLineEdit, QCheckBox,
    QGroupBox, QSplitter, QSpinBox, QTabWidget, QFormLayout
)
from PyQt6.QtCore import Qt

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setWindowTitle("Serial Terminal")
        MainWindow.resize(1000, 700)

        # Main widget and layout
        self.centralwidget = QWidget(MainWindow)
        MainWindow.setCentralWidget(self.centralwidget)
        self.main_layout = QVBoxLayout(self.centralwidget)

        # Connection Group Box
        self.connection_group = QGroupBox("Connection Settings")
        self.connection_layout = QHBoxLayout(self.connection_group)
        
        # Port
        self.lbl_port = QLabel("Port:")
        self.cb_port = QComboBox()
        self.btn_refresh = QPushButton("Refresh")
        
        # Baudrate
        self.lbl_baud = QLabel("Baud Rate:")
        self.cb_baud = QComboBox()
        self.cb_baud.addItems(["9600", "14400", "19200", "38400", "57600", "115200", "230400", "460800", "921600"])
        self.cb_baud.setCurrentText("115200")
        
        # Advanced (Data bits, Stop bits, Parity) - simplified for UI
        self.lbl_bytesize = QLabel("Data Bits:")
        self.cb_bytesize = QComboBox()
        self.cb_bytesize.addItems(["5", "6", "7", "8"])
        self.cb_bytesize.setCurrentText("8")

        self.lbl_parity = QLabel("Parity:")
        self.cb_parity = QComboBox()
        self.cb_parity.addItems(["None", "Even", "Odd", "Mark", "Space"])

        self.lbl_stopbits = QLabel("Stop Bits:")
        self.cb_stopbits = QComboBox()
        self.cb_stopbits.addItems(["1", "1.5", "2"])
        
        self.btn_connect = QPushButton("Connect")
        self.btn_connect.setMinimumWidth(100)

        # Add to connection layout
        for w in [self.lbl_port, self.cb_port, self.btn_refresh, self.lbl_baud, self.cb_baud, 
                  self.lbl_bytesize, self.cb_bytesize, self.lbl_parity, self.cb_parity, 
                  self.lbl_stopbits, self.cb_stopbits]:
            self.connection_layout.addWidget(w)
        self.connection_layout.addStretch()
        self.connection_layout.addWidget(self.btn_connect)

        self.main_layout.addWidget(self.connection_group)

        # Splitter for Tabs and Sidebar if needed, or just Tabs
        self.tabs = QTabWidget()
        
        # --- Terminal Tab ---
        self.tab_terminal = QWidget()
        self.terminal_layout = QVBoxLayout(self.tab_terminal)
        
        self.text_output = QTextEdit()
        self.text_output.setReadOnly(True)
        self.text_output.setStyleSheet("font-family: Consolas, monospace;")
        
        # Terminal controls
        self.terminal_ctrl_layout = QHBoxLayout()
        self.chk_autoscroll = QCheckBox("Auto-scroll")
        self.chk_autoscroll.setChecked(True)
        self.chk_hex_view = QCheckBox("HEX View")
        self.chk_show_time = QCheckBox("Timestamps")
        self.btn_clear = QPushButton("Clear")
        
        self.terminal_ctrl_layout.addWidget(self.chk_autoscroll)
        self.terminal_ctrl_layout.addWidget(self.chk_hex_view)
        self.terminal_ctrl_layout.addWidget(self.chk_show_time)
        self.terminal_ctrl_layout.addStretch()
        self.terminal_ctrl_layout.addWidget(self.btn_clear)

        # Transmit Layout
        self.transmit_layout = QHBoxLayout()
        self.input_send = QLineEdit()
        self.input_send.setPlaceholderText("Enter message to send...")
        self.btn_send = QPushButton("Send")
        self.cb_newline = QComboBox()
        self.cb_newline.addItems(["No Line Ending", "Newline (\\n)", "Carriage Return (\\r)", "Both (\\r\\n)"])
        self.cb_newline.setCurrentText("Both (\\r\\n)")
        
        self.transmit_layout.addWidget(self.input_send)
        self.transmit_layout.addWidget(self.cb_newline)
        self.transmit_layout.addWidget(self.btn_send)

        self.terminal_layout.addWidget(self.text_output)
        self.terminal_layout.addLayout(self.terminal_ctrl_layout)
        self.terminal_layout.addLayout(self.transmit_layout)
        
        self.tabs.addTab(self.tab_terminal, "Terminal")

        # --- Plotter Tab ---
        self.tab_plotter = QWidget()
        self.plotter_layout = QVBoxLayout(self.tab_plotter)
        
        # Plot widget
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('default') # Will pick up dark theme
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.setLabel('left', 'Value')
        self.plot_widget.setLabel('bottom', 'Samples')
        
        # Plot controls
        self.plot_ctrl_layout = QHBoxLayout()
        self.lbl_points = QLabel("Max Points:")
        self.spin_points = QSpinBox()
        self.spin_points.setRange(100, 100000)
        self.spin_points.setValue(1000)
        self.btn_clear_plot = QPushButton("Clear Plot")
        self.chk_pause_plot = QCheckBox("Pause Plotting")
        
        self.plot_ctrl_layout.addWidget(self.lbl_points)
        self.plot_ctrl_layout.addWidget(self.spin_points)
        self.plot_ctrl_layout.addWidget(self.btn_clear_plot)
        self.plot_ctrl_layout.addWidget(self.chk_pause_plot)
        self.plot_ctrl_layout.addStretch()

        self.plotter_layout.addWidget(self.plot_widget)
        self.plotter_layout.addLayout(self.plot_ctrl_layout)
        
        self.tabs.addTab(self.tab_plotter, "Real-time Plotter")

        self.main_layout.addWidget(self.tabs)

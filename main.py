import sys
import datetime
import traceback
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt6.QtCore import pyqtSlot, QByteArray
from PyQt6.QtGui import QPalette, QColor, QFont
from PyQt6.QtSerialPort import QSerialPortInfo

from ui_main import Ui_MainWindow
from serial_worker import SerialWorker

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        
        # Plotting variables
        self.plot_data_x = []
        self.plot_data_y = []
        self.plot_curve = self.ui.plot_widget.plot(pen='y')
        self.sample_count = 0
        self.is_plotting_paused = False

        # Serial Worker
        self.serial_worker = SerialWorker()
        self.serial_worker.data_received.connect(self.on_data_received)
        self.serial_worker.error_occurred.connect(self.on_error)
        self.serial_worker.connection_status.connect(self.on_connection_status_changed)

        # UI Connections
        self.ui.btn_refresh.clicked.connect(self.refresh_ports)
        self.ui.btn_connect.clicked.connect(self.toggle_connection)
        self.ui.btn_send.clicked.connect(self.send_data)
        self.ui.btn_clear.clicked.connect(self.ui.text_output.clear)
        self.ui.btn_clear_plot.clicked.connect(self.clear_plot)
        self.ui.input_send.returnPressed.connect(self.send_data)
        self.ui.chk_pause_plot.stateChanged.connect(self.toggle_plot_pause)

        # Buffer for parsing lines
        self.rx_buffer = bytearray()

        self.refresh_ports()

    def refresh_ports(self):
        self.ui.cb_port.clear()
        ports = QSerialPortInfo.availablePorts()
        for port in ports:
            self.ui.cb_port.addItem(port.portName())

    def toggle_connection(self):
        if self.serial_worker.is_running:
            self.serial_worker.disconnect()
        else:
            port = self.ui.cb_port.currentText()
            if not port:
                QMessageBox.warning(self, "Warning", "No port selected!")
                return
            baudrate = int(self.ui.cb_baud.currentText())
            bytesize = self.ui.cb_bytesize.currentText()
            parity = self.ui.cb_parity.currentText()
            stopbits = self.ui.cb_stopbits.currentText()
            
            self.ui.btn_connect.setText("Connecting...")
            self.ui.btn_connect.setEnabled(False)
            self.serial_worker.connect(port, baudrate, bytesize, parity, stopbits)

    @pyqtSlot(bool)
    def on_connection_status_changed(self, connected):
        self.ui.btn_connect.setEnabled(True)
        if connected:
            self.ui.btn_connect.setText("Disconnect")
            self.ui.cb_port.setEnabled(False)
            self.ui.btn_refresh.setEnabled(False)
            # Disable other connection settings
            self.ui.cb_baud.setEnabled(False)
        else:
            self.ui.btn_connect.setText("Connect")
            self.ui.cb_port.setEnabled(True)
            self.ui.btn_refresh.setEnabled(True)
            self.ui.cb_baud.setEnabled(True)

    @pyqtSlot(str)
    def on_error(self, message):
        QMessageBox.critical(self, "Error", message)

    @pyqtSlot(bytes)
    def on_data_received(self, data):
        # Handle Terminal Display
        display_text = ""
        if self.ui.chk_hex_view.isChecked():
            display_text = " ".join([f"{b:02X}" for b in data]) + " "
        else:
            try:
                display_text = data.decode('utf-8')
            except UnicodeDecodeError:
                display_text = data.decode('ascii', errors='replace')

        if self.ui.chk_show_time.isChecked() and (not self.rx_buffer or self.rx_buffer.endswith(b'\n')):
             time_str = datetime.datetime.now().strftime("[%H:%M:%S.%f]")[:-3] + "] "
             display_text = time_str + display_text

        # Append to text output
        cursor = self.ui.text_output.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.insertText(display_text)
        
        if self.ui.chk_autoscroll.isChecked():
            self.ui.text_output.verticalScrollBar().setValue(
                self.ui.text_output.verticalScrollBar().maximum()
            )

        # Handle Plotter parsing
        if not self.is_plotting_paused:
            self.rx_buffer.extend(data)
            self.process_plot_buffer()

    def process_plot_buffer(self):
        while b'\n' in self.rx_buffer:
            line_end = self.rx_buffer.find(b'\n')
            line = self.rx_buffer[:line_end].strip()
            self.rx_buffer = self.rx_buffer[line_end+1:]
            
            if not line:
                continue
                
            try:
                # Try to parse as a float (basic CSV or single value)
                decoded_line = line.decode('utf-8')
                # If comma separated, take the first value for now
                if ',' in decoded_line:
                    val_str = decoded_line.split(',')[0]
                else:
                    val_str = decoded_line
                    
                val = float(val_str)
                self.sample_count += 1
                self.plot_data_x.append(self.sample_count)
                self.plot_data_y.append(val)
                
                max_points = self.ui.spin_points.value()
                if len(self.plot_data_x) > max_points:
                    self.plot_data_x = self.plot_data_x[-max_points:]
                    self.plot_data_y = self.plot_data_y[-max_points:]
                    
                self.plot_curve.setData(self.plot_data_x, self.plot_data_y)
            except ValueError:
                pass # Not a number, ignore

    def send_data(self):
        text = self.ui.input_send.text()
        if not text:
            return
            
        newline_opt = self.ui.cb_newline.currentText()
        if "Newline" in newline_opt:
            text += '\n'
        elif "Carriage" in newline_opt:
            text += '\r'
        elif "Both" in newline_opt:
            text += '\r\n'
            
        self.serial_worker.write(text.encode('utf-8'))
        self.ui.input_send.clear()

    def clear_plot(self):
        self.plot_data_x = []
        self.plot_data_y = []
        self.plot_curve.setData([], [])
        
    def toggle_plot_pause(self, state):
        self.is_plotting_paused = (state == Qt.CheckState.Checked.value)

    def closeEvent(self, event):
        if self.serial_worker.is_running:
            self.serial_worker.disconnect()
        event.accept()

def set_dark_palette(app):
    app.setStyle("Fusion")
    dark_palette = QPalette()
    dark_palette.setColor(QPalette.ColorRole.Window, QColor(45, 45, 45))
    dark_palette.setColor(QPalette.ColorRole.WindowText, QColor(208, 208, 208))
    dark_palette.setColor(QPalette.ColorRole.Base, QColor(25, 25, 25))
    dark_palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 45))
    dark_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(208, 208, 208))
    dark_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(208, 208, 208))
    dark_palette.setColor(QPalette.ColorRole.Text, QColor(208, 208, 208))
    dark_palette.setColor(QPalette.ColorRole.Button, QColor(45, 45, 45))
    dark_palette.setColor(QPalette.ColorRole.ButtonText, QColor(208, 208, 208))
    dark_palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
    dark_palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
    dark_palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
    dark_palette.setColor(QPalette.ColorRole.HighlightedText, QColor(0, 0, 0))
    app.setPalette(dark_palette)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    set_dark_palette(app)
    
    # Set a nice modern font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

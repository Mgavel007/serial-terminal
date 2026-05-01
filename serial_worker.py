import serial
import time
from PyQt6.QtCore import QThread, pyqtSignal

class SerialWorker(QThread):
    data_received = pyqtSignal(bytes)
    error_occurred = pyqtSignal(str)
    connection_status = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self.serial_port = serial.Serial()
        self.is_running = False

    def connect(self, port, baudrate, bytesize, parity, stopbits):
        try:
            self.serial_port.port = port
            self.serial_port.baudrate = baudrate
            
            # Map bytesize
            if bytesize == '5': self.serial_port.bytesize = serial.FIVEBITS
            elif bytesize == '6': self.serial_port.bytesize = serial.SIXBITS
            elif bytesize == '7': self.serial_port.bytesize = serial.SEVENBITS
            else: self.serial_port.bytesize = serial.EIGHTBITS
            
            # Map parity
            if parity == 'Even': self.serial_port.parity = serial.PARITY_EVEN
            elif parity == 'Odd': self.serial_port.parity = serial.PARITY_ODD
            elif parity == 'Mark': self.serial_port.parity = serial.PARITY_MARK
            elif parity == 'Space': self.serial_port.parity = serial.PARITY_SPACE
            else: self.serial_port.parity = serial.PARITY_NONE
            
            # Map stopbits
            if stopbits == '1.5': self.serial_port.stopbits = serial.STOPBITS_ONE_POINT_FIVE
            elif stopbits == '2': self.serial_port.stopbits = serial.STOPBITS_TWO
            else: self.serial_port.stopbits = serial.STOPBITS_ONE

            self.serial_port.timeout = 0.1 # Small timeout for non-blocking read loop
            self.serial_port.open()
            
            if self.serial_port.is_open:
                self.is_running = True
                self.start() # Start the thread
                self.connection_status.emit(True)
                return True
        except Exception as e:
            self.error_occurred.emit(str(e))
            self.connection_status.emit(False)
            return False

    def disconnect(self):
        self.is_running = False
        self.wait() # Wait for thread to finish
        if self.serial_port.is_open:
            self.serial_port.close()
        self.connection_status.emit(False)

    def write(self, data: bytes):
        if self.serial_port.is_open:
            try:
                self.serial_port.write(data)
            except Exception as e:
                self.error_occurred.emit(str(e))

    def run(self):
        while self.is_running and self.serial_port.is_open:
            try:
                # Read all available bytes in the buffer
                if self.serial_port.in_waiting > 0:
                    data = self.serial_port.read(self.serial_port.in_waiting)
                    if data:
                        self.data_received.emit(data)
                else:
                    time.sleep(0.01) # Yield to prevent CPU hogging
            except serial.SerialException as e:
                self.error_occurred.emit(f"Connection lost: {str(e)}")
                self.is_running = False
                self.serial_port.close()
                self.connection_status.emit(False)
                break
            except Exception as e:
                self.error_occurred.emit(str(e))
                break

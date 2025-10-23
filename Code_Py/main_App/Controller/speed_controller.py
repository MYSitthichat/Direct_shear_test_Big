from PySide6.QtCore import QThread, Signal, QObject
import serial
from pymodbus.client import ModbusSerialClient
import time 


# client.write_coil(address=10, value=True, device_id=1)
# Configure the serial port and Modbus settings
class Speed_motor_Thread(QThread, QObject):
    data_received = Signal(list)
    status_port = Signal(str)

    def __init__(self, lvdt_device, parent=None):
        super().__init__(parent)
        self.lvdt_device = lvdt_device
        self.running = True
        self.baudrate = 115200  # Set your baud rate here
        self.timeout = 1  # Set your timeout here
        self.write_state = False
        self.write_success = False
        self.read_state = True
        self.delay_time_for_write = 50
        
    def connect_comport_open(self, speed_device):
        self.speed_device = speed_device
        client = ModbusSerialClient(
            port=speed_device,
            baudrate=4800,
            bytesize=8,
            parity='N',
            stopbits=1,
            timeout=1
        )
        if client.connect():
            self.status_port.emit("true")
            self.speed_device = client
            self.running = True

    def disconnect_comport(self):
        if self.speed_device:
            self.speed_device.close()
            self.status_port.emit("false")
        self.running = False

    def motor_Y_speed(self):
        pass
            
    def motor_X_speed(self):
        pass
    
        

            
    def run(self):
        while self.running:
            if self.write_state == True:
                # print("write plc")
                if self.write_success == True:
                    # print("write success")
                    self.write_state = False
                    self.write_success = False
                    self.msleep(self.delay_time_for_write)
                    self.read_state = True
                
            if self.read_state == True:
                # print("read plc")
                try:
                    pass
                except Exception as e:
                    pass
            self.msleep(100)  

    def stop(self):
        self.running = False
        self.wait()
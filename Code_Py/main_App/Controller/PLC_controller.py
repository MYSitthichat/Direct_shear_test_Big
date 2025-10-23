from PySide6.QtCore import QThread, Signal, QObject
import serial
from pymodbus.client import ModbusSerialClient
import time 


# client.write_coil(address=10, value=True, device_id=1)
# Configure the serial port and Modbus settings
class Read_PLC_Thread(QThread, QObject):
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
        
    def connect_comport_open(self, plc_device):
        self.plc_device_device = plc_device
        client = ModbusSerialClient(
            port=plc_device,
            baudrate=4800,
            bytesize=8,
            parity='N',
            stopbits=1,
            timeout=1
        )
        if client.connect():
            self.status_port.emit("true")
            self.plc_device_device = client
            self.running = True

    def disconnect_comport(self):
        if self.plc_device_device:
            self.plc_device_device.close()
            self.status_port.emit("false")
        self.running = False

    def up_motor(self):
        if self.plc_device_device:
            self.read_state = False
            self.write_state = True
            self.plc_device_device.write_coil(address=15, value=False, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=10, value=True, device_id=1)
            # print("up motor")
            self.write_success = True
            
    def down_motor(self):
        if self.plc_device_device:
            self.read_state = False
            self.write_state = True
            self.plc_device_device.write_coil(address=10, value=False, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=15, value=True, device_id=1)
            # print("down motor")
            self.write_success = True
    
    def in_motor(self):
        if self.plc_device_device:
            self.read_state = False
            self.write_state = True
            self.plc_device_device.write_coil(address=20, value=False, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=25, value=True, device_id=1)
            # print("in motor")
            self.write_success = True
            
    def out_motor(self):
        if self.plc_device_device:
            self.read_state = False
            self.write_state = True
            self.plc_device_device.write_coil(address=25, value=False, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=20, value=True, device_id=1)
            # print("out motor")
            self.write_success = True
        
    def stop_motor(self):
        if self.plc_device_device:
            self.read_state = False
            self.write_state = True
            self.plc_device_device.write_coil(address=150, value=True, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=200, value=True, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=150, value=False, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=200, value=False, device_id=1)
            # print("stop motor")
            self.write_success = True
            
    def stop_motor_y(self):
            self.plc_device_device.write_coil(address=150, value=True, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=150, value=False, device_id=1)
            
    def stop_motor_x(self):
            self.plc_device_device.write_coil(address=200, value=True, device_id=1)
            self.msleep(self.delay_time_for_write)
            self.plc_device_device.write_coil(address=200, value=False, device_id=1)
            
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
                    lvdt_X = self.plc_device_device.read_holding_registers(address=0, count=1, device_id=1)
                    lvdt_Y = self.plc_device_device.read_holding_registers(address=2, count=1, device_id=1)
                    if not lvdt_X.isError() and not lvdt_Y.isError():
                        dis_x = float(lvdt_X.registers[0])
                        dis_y = float(lvdt_Y.registers[0])
                        self.data_received.emit([dis_x, dis_y])
                except Exception as e:
                    pass
            self.msleep(100)  

    def stop(self):
        self.running = False
        self.wait()
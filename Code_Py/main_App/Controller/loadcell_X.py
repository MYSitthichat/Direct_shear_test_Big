from PySide6.QtCore import QThread, Signal, QObject
import serial

class Read_loadcell_X_Thread(QThread, QObject):
    data_received = Signal(float)
    status_port = Signal(str)
    # PACKET_HEADER = b'\xcc\xff\xfe' 
    # PACKET_LENGTH = 12             
    # WEIGHT_BYTE_INDEX = 9    
    # DECIMAL_PLACES = 0
    DECIMAL_PLACES = 0  # ตั้งค่าจุดทศนิยม (ถ้ามี)

    PACKET_FOOTER = b'\xcf\xfc\xcc\xff' # ใช้ Footer เป็นตัวค้นหาแพ็กเกจ
    PACKET_LENGTH = 11              # ความยาวแพ็กเกจที่ถูกต้องคือ 11 ไบต์
    WEIGHT_START_INDEX = 5          # ตำแหน่งเริ่มต้นของข้อมูลน้ำหนัก (index 5)
    WEIGHT_LENGTH = 2               # ข้อมูลน้ำหนักมีความยาว 2 ไบต์
    

    def __init__(self, loadcell_x_device, parent=None):
        super().__init__(parent)
        self.loadcell_x_device = loadcell_x_device
        self.running = True
        self.baudrate = 115200  # Set your baud rate here
        self.timeout = 1  # Set your timeout here

    def connect_comport_open(self, loadcell_x_device):
        self.loadcell_x_device = loadcell_x_device
        self.loadcell_x_device = serial.Serial(port=loadcell_x_device, baudrate=self.baudrate, timeout=self.timeout)
        if self.loadcell_x_device.is_open:
            # print("Loadcell X connected")
            self.status_port.emit("true")
            self.running = True

    def disconnect_comport(self):
        if self.loadcell_x_device and self.loadcell_x_device.is_open:
            self.loadcell_x_device.close()
            if not self.loadcell_x_device.is_open:
                # print("Loadcell X disconnected")
                self.status_port.emit("false")

    def run(self):
        # buffer = b''
        # self.lasted_weight = None
        while self.running:
            try:
                data = self.loadcell_x_device.readline().decode('utf-8').strip()
                # print(f"Raw Loadcell X data: {data}")  # Debug: print raw data
                loadcell_x = float(data)
                # print(f"Loadcell X: {loadcell_x}")
                # print(f"Loadcell X: {loadcell_x}")
                if data is not None:
                        self.data_received.emit(loadcell_x)
            except Exception as e:
                pass
            self.msleep(100)  

    def stop(self):
        self.running = False
        self.wait()
from PySide6.QtCore import QThread, Signal, QObject
import serial

class Read_loadcell_Y_Thread(QThread, QObject):
    data_received = Signal(float)
    status_port = Signal(str)
    DECIMAL_PLACES = 0  # ตั้งค่าจุดทศนิยม (ถ้ามี)

    PACKET_FOOTER = b'\xcf\xfc\xcc\xff' # ใช้ Footer เป็นตัวค้นหาแพ็กเกจ
    PACKET_LENGTH = 11              # ความยาวแพ็กเกจที่ถูกต้องคือ 11 ไบต์
    WEIGHT_START_INDEX = 5          # ตำแหน่งเริ่มต้นของข้อมูลน้ำหนัก (index 5)
    WEIGHT_LENGTH = 2               # ข้อมูลน้ำหนักมีความยาว 2 ไบต์
    
    def __init__(self, loadcell_y_device, parent=None):
        super().__init__(parent)
        self.loadcell_y_device = loadcell_y_device
        self.running = True
        self.baudrate = 115200  # Set your baud rate here
        self.timeout = 1  # Set your timeout here

    def connect_comport_open(self, loadcell_y_device):
        self.loadcell_y_device = loadcell_y_device
        self.loadcell_y_device = serial.Serial(port=loadcell_y_device, baudrate=self.baudrate, timeout=self.timeout)
        if self.loadcell_y_device.is_open:
            self.status_port.emit("true")
            self.running = True

    def disconnect_comport(self):
        if self.loadcell_y_device and self.loadcell_y_device.is_open:
            self.loadcell_y_device.close()
            if not self.loadcell_y_device.is_open:
                self.status_port.emit("false")

    def run(self):
        buffer = b''
        self.lasted_weight = None
        while self.running:
            try:
                new_data = self.loadcell_y_device.read_all()
                if new_data:
                    buffer += new_data
                footer_index = buffer.find(self.PACKET_FOOTER)
                if footer_index != -1 and footer_index >= (self.PACKET_LENGTH - len(self.PACKET_FOOTER)):
                    start_of_packet = footer_index - (self.PACKET_LENGTH - len(self.PACKET_FOOTER))
                    packet = buffer[start_of_packet : footer_index + len(self.PACKET_FOOTER)]
                    weight_bytes = packet[self.WEIGHT_START_INDEX : self.WEIGHT_START_INDEX + self.WEIGHT_LENGTH]
                    weight_raw = int.from_bytes(weight_bytes, byteorder='big', signed=True)
                    final_weight = weight_raw / (10 ** self.DECIMAL_PLACES)
                    buffer = buffer[footer_index + len(self.PACKET_FOOTER):]
                    self.lasted_weight = float(final_weight)
                if self.lasted_weight is not None:
                    self.data_received.emit(self.lasted_weight)
            # try:
            #     data = self.loadcell_y_device.readline().decode('utf-8').strip()
            #     # print(f"Raw Loadcell Y data: {data}")  # Debug: print raw data
            #     loadcell_y = float(data)
            #     # print(f"Loadcell Y: {loadcell_y}")
            #     # print(f"Loadcell Y: {loadcell_y}")
            #     if data is not None:
            #             self.data_received.emit(loadcell_y)
            except Exception as e:
                pass
            self.msleep(100)  

    def stop(self):
        self.running = False
        self.wait()
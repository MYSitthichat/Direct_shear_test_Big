import serial
import time

# --- การตั้งค่าที่ถูกต้อง ---
SERIAL_PORT = 'COM9'
BAUD_RATE = 115200
DECIMAL_PLACES = 0  # ตั้งค่าจุดทศนิยม (ถ้ามี)

PACKET_FOOTER = b'\xcf\xfc\xcc\xff' # ใช้ Footer เป็นตัวค้นหาแพ็กเกจ
PACKET_LENGTH = 11              # ความยาวแพ็กเกจที่ถูกต้องคือ 11 ไบต์
WEIGHT_START_INDEX = 5          # ตำแหน่งเริ่มต้นของข้อมูลน้ำหนัก (index 5)
WEIGHT_LENGTH = 2               # ข้อมูลน้ำหนักมีความยาว 2 ไบต์

def read_loadcell_weight(port, baud, decimals):
    """
    ฟังก์ชันสำหรับเปิด Serial port, อ่านข้อมูลด้วยวิธี Buffer, และแปลงค่าน้ำหนัก
    """
    try:
        ser = serial.Serial(port, baud, timeout=0.1)
        print(f"กำลังเชื่อมต่อพอร์ต {port} ที่ Baud rate {baud}...")
    except serial.SerialException as e:
        print(f"เกิดข้อผิดพลาด: ไม่สามารถเปิดพอร์ต {port} ได้\n{e}")
        return

    buffer = b''
    try:
        while True:
            new_data = ser.read_all()
            if new_data:
                buffer += new_data
            footer_index = buffer.find(PACKET_FOOTER)
            if footer_index != -1 and footer_index >= (PACKET_LENGTH - len(PACKET_FOOTER)):
                start_of_packet = footer_index - (PACKET_LENGTH - len(PACKET_FOOTER))
                packet = buffer[start_of_packet : footer_index + len(PACKET_FOOTER)]
                weight_bytes = packet[WEIGHT_START_INDEX : WEIGHT_START_INDEX + WEIGHT_LENGTH]
                weight_raw = int.from_bytes(weight_bytes, byteorder='big')
                final_weight = weight_raw / (10 ** decimals)
                print(f"ค่าน้ำหนักที่อ่านได้: {final_weight:.{decimals}f} kg")
                buffer = buffer[footer_index + len(PACKET_FOOTER):]
            time.sleep(0.02)
            
    except KeyboardInterrupt:
        print("\nหยุดการทำงาน...")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print(f"ปิดการเชื่อมต่อพอร์ต {port}")

if __name__ == '__main__':
    read_loadcell_weight(SERIAL_PORT, BAUD_RATE, DECIMAL_PLACES)
import serial
import time

SERIAL_PORT = 'COM8'
BAUD_RATE = 115200

def run_loadcell_filter(port, baud):
    last_good_value = None

    try:
        ser = serial.Serial(port, baud, timeout=0.1)
        print(f"กำลังเชื่อมต่อพอร์ต {port} ที่ Baud Rate {baud}...")
        time.sleep(2)
        if ser.is_open:
            print("เชื่อมต่อสำเร็จ! เริ่มต้นการอ่านค่า...")
        else:
            print("ไม่สามารถเปิดพอร์ตได้!")
            return

    except serial.SerialException as e:
        print(f"เกิดข้อผิดพลาดร้ายแรง: ไม่สามารถเปิดพอร์ต {port} ได้")
        print(f"สาเหตุ: {e}")
        return

    try:
        while True:
            raw_data_str = ser.readline().decode('utf-8', errors='ignore')
            numeric_str = "".join(char for char in raw_data_str if char.isdigit())
            if numeric_str:
                last_good_value = int(numeric_str)
            if last_good_value is not None:
                print(f"ค่าที่แสดงผล: {last_good_value}")
            time.sleep(0.1)

    except KeyboardInterrupt:
        print("\nหยุดการทำงาน...")
    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print(f"\nปิดการเชื่อมต่อพอร์ต {port}")
if __name__ == '__main__':
    run_loadcell_filter(SERIAL_PORT, BAUD_RATE)
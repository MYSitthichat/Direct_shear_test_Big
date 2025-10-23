from pymodbus.client import ModbusSerialClient
import time 

# Configure the serial port and Modbus settings
client = ModbusSerialClient(
    port='COM7',
    baudrate=4800,
    bytesize=8,
    parity='N',
    stopbits=1,
    timeout=1
)
time.sleep(2)
# Example: Write value to coil 0 (turn ON)
# client.write_register(address=10, value=4000, device_id=1)
# client.write_coil(address=10, value=True, device_id=1)
# client.write_coil(address=0, value=True, device_id=1)

# Point 1 (Low Point)
MM_1 = 0.0
RAW_1 = 15  # ค่าดิบที่อ่านได้ ณ 0.0 mm
# Point 2 (High Point)
MM_2 = 100.0
RAW_2 = 4015 # ค่าดิบที่อ่านได้ ณ 100.0 mm

def convert_to_mm(raw_value):
    final_mm = (raw_value * scale) + offset
    return final_mm

if client.connect():
    try:
        # Read holding register 2 (addressed as 2)
        while True:
            result_X = client.read_holding_registers(address=0, count=1, device_id=1)
            result_Y = client.read_holding_registers(address=2, count=1, device_id=1)
            result_Ofset = client.read_holding_registers(address=10, count=1, device_id=1)
            if (RAW_2 - RAW_1) == 0:
                scale = 0
            else:
                scale = (MM_2 - MM_1) / (RAW_2 - RAW_1)

            # คำนวณหาค่า Offset (ค่า mm ณ ตอนที่ค่าดิบเป็น 0)
            offset = MM_1 - (RAW_1 * scale)

            current_raw_x = result_X.registers[0]
            current_raw_y = result_Y.registers[0]
            x_mm = convert_to_mm(current_raw_x)
            y_mm = convert_to_mm(current_raw_y)
            print(f"X: {current_raw_x} ({x_mm:.3f} mm), Y: {current_raw_y} ({y_mm:.3f} mm)")
            # if not result_X.isError() and not result_Y.isError() and not result_Ofset.isError():
            #     # Transform data: 0.5mm = 20 data => 1 data = 0.025mm
            #     x_mm = result_X.registers[0] * 0.025
            #     y_mm = result_Y.registers[0] * 0.025
            #     ofset_mm = result_Ofset.registers[0] * 0.025
            #     print(f"X: {result_X.registers[0]} ({x_mm:.3f} mm), Y: {result_Y.registers[0]} ({y_mm:.3f} mm), Ofset: {result_Ofset.registers[0]} ({ofset_mm:.3f} mm)")
            #     time.sleep(0.1)
            # else:
            #     print(f"Error reading Modbus: {result_X} {result_Y}")
    except Exception as e:
        print(f"Exception: {e}")
    finally:
        client.close()
else:
    print("Unable to connect to Modbus device.")


from pymodbus.client import ModbusSerialClient as ModbusClient 
from pymodbus.exceptions import ModbusIOException
import time

# comport = '/dev/ttyS0'
# comport = '/dev/ttyUSB0'
comport = 'COM7'  # สำหรับ Windows
# สังเกตว่าแก้ stopbitd เป็น stopbits
client = ModbusClient(port=comport,baudrate=9600,bytesize=8,parity='N',stopbits=1,timeout=1)
connection = client.connect()

if not connection:
    print("Failed to connect!")
else:
    print("Connected to Modbus device.")
    main_state = 0
    while True:
        if main_state == 0:
            print("state 0: Reading holding registers...")
            
            # อ่านค่าจาก Modbus device
            modbus_result = client.read_holding_registers(address=0, count=1, device_id=5)
            # --- จุดสำคัญ: ตรวจสอบ Error ก่อนใช้งาน ---
            # isError() จะคืนค่า True หากการสื่อสารล้มเหลว
            if modbus_result.isError():
                print(f"Modbus Error: {modbus_result}")
                # อาจจะลองใหม่ในรอบถัดไป
            else:
                # ถ้าไม่ Error ถึงจะเข้ามาทำงานส่วนนี้
                while True:
                    print("Read successful!")
                    print(f"Raw Register Value: {modbus_result.registers[0]}")
                    print(f"Calculated Value: {modbus_result.registers[0] / 52}")
                    print(f"All Registers: {modbus_result.registers}")
                    time.sleep(1)
        time.sleep(2)

    print("exit loop")
    client.close() # อย่าลืมปิดการเชื่อมต่อเมื่อใช้งานเสร็จ
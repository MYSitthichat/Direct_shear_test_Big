from pymodbus.client import ModbusSerialClient as ModbusClient 

# Initialize Modbus client
client = ModbusClient(port='COM7',baudrate=9600,bytesize=8,parity='N',stopbits=1,timeout=1)
client.connect()

# Read coil at address 0 from unit 1
result = client.read_coils(address=0,count=1, device_id=1)
if result.isError():
    print("Error reading coil")
else:
    print(f"Coil value: {result.bits[0]}")

client.close()


import serial
import time

START_BYTE = 0xAA

def calculate_checksum(data: bytes) -> int:
    checksum = 0
    for byte in data:
        checksum ^= byte
    return checksum

def build_frame(payload: bytes) -> bytes:
    length = len(payload)
    checksum = calculate_checksum(bytes([length]) + payload)
    return bytes([START_BYTE, length]) + payload + bytes([checksum])

# Replace 'COM3' or '/dev/ttyACM0' with your board's serial port
with serial.Serial('COM3', 115200, timeout=1) as ser:
    time.sleep(1)  # Allow port to settle
    
    # Pack arbitrary binary data (e.g. three 16-bit integers: [0x1234, 0x5678, 0xABCD])
    test_binary_data = bytes([0x12, 0x34, 0x56, 0x78, 0xAB, 0xCD])
    
    print("Sending frame:", test_binary_data.hex())
    ser.write(build_frame(test_binary_data))
    
    # Read response
    start = ser.read(1)
    if start and start[0] == START_BYTE:
        length = ser.read(1)[0]
        payload_and_crc = ser.read(length + 1)
        payload = payload_and_crc[:length]
        
        print("Received response frame:", payload.hex())
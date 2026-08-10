import sys
import uselect

START_BYTE = 0xAA

def calculate_checksum(data: bytes) -> int:
    """Simple XOR checksum over bytes."""
    checksum = 0
    for byte in data:
        checksum ^= byte
    return checksum

def send_frame(payload: bytes):
    """Encodes and sends a binary frame over USB serial."""
    length = len(payload)
    if length > 255:
        raise ValueError("Payload exceeds maximum frame size (255 bytes)")
        
    checksum = calculate_checksum(bytes([length]) + payload)
    frame = bytes([START_BYTE, length]) + payload + bytes([checksum])
    
    # Write raw binary directly to stdout USB stream
    sys.stdout.buffer.write(frame)
    sys.stdout.buffer.flush()

def read_exact(poller, count: int, timeout_ms: int = 1000) -> bytes:
    """Helper to reliably read an exact number of bytes from stdin."""
    buf = bytearray()
    while len(buf) < count:
        events = poller.poll(timeout_ms)
        if not events:
            return None  # Timeout
        
        # Read available bytes without blocking
        chunk = sys.stdin.buffer.read(count - len(buf))
        if chunk:
            buf.extend(chunk)
    return bytes(buf)

def receive_frame(poller, timeout_ms: int = 1000):
    """Receives and validates a binary frame."""
    # 1. Look for START_BYTE
    while True:
        header = read_exact(poller, 1, timeout_ms)
        if header is None:
            return None  # No data received
        if header[0] == START_BYTE:
            break

    # 2. Read length byte
    length_bytes = read_exact(poller, 1, timeout_ms)
    if length_bytes is None:
        return None
    length = length_bytes[0]

    # 3. Read payload and checksum
    data = read_exact(poller, length + 1, timeout_ms)
    if data is None:
        return None

    payload = data[:length]
    received_checksum = data[length]

    # 4. Verify checksum
    expected_checksum = calculate_checksum(length_bytes + payload)
    if received_checksum != expected_checksum:
        print("Frame error: Checksum mismatch", file=sys.stderr)
        return None

    return payload

def main():
    # Set up non-blocking input listener on stdin
    poller = uselect.poll()
    poller.register(sys.stdin.buffer, uselect.POLLIN)
    
    print("MicroPython binary USB frame listener ready...", file=sys.stderr)

    while True:
        # Blocking poll with timeout so CPU can idle/sleep
        payload = receive_frame(poller, timeout_ms=500)
        
        if payload is not None:
            # Example Processing: Reverse payload bytes and send back
            response_payload = bytes(reversed(payload))
            send_frame(response_payload)

if __name__ == "__main__":
    main()
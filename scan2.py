from bleak import BleakScanner
from datetime import datetime
import asyncio

# def decode_govee_h5104(payload: bytes):
#     if len(payload) != 6:
#         return None
#     temp_raw = payload[3]
#     humidity_raw = payload[4]
#     temperature = round(temp_raw / 3.0, 1)
#     humidity = humidity_raw - 163
#     return temperature, humidity

def decode_govee_h5104(payload: bytes):
    if len(payload) != 6:
        return None
    temp_byte = payload[3]
    humidity_byte = payload[4]
    print(f"Temp byte: {temp_byte}")
    print(f"Humidity byte: {humidity_byte}")
    temperature = round(temp_byte / 1.72, 1)
    humidity = humidity_byte - 212
    return temperature, humidity

def handle_device(device, advertisement_data):
    mfg_data = advertisement_data.manufacturer_data
    payload = mfg_data.get(0x0001)
    
    if payload:
        print (payload.hex())
        result = decode_govee_h5104(payload)
        if result:
            temperature, humidity = result
            rssi = advertisement_data.rssi
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] Temp: {temperature} C | Humidity: {humidity}% | RSSI: {rssi} dBm")

async def main():
    scanner = BleakScanner()
    scanner.register_detection_callback(handle_device)
    await scanner.start()
    print("Scanning for Govee H5104 broadcasts...\n")
    try:
        while True:
            await asyncio.sleep(5)
    except KeyboardInterrupt:
        await scanner.stop()
        print("Scan stopped.")

if __name__ == "__main__":
    asyncio.run(main())
    
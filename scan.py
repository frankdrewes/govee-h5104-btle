from bleak import BleakScanner

def handle_device(device, advertisement_data):
    if  "H5104" in device.name:
        mfg_data = advertisement_data.manufacturer_data
        print(f"\nFound: {device.name} | RSSI: {device.rssi}") 
        for mfg_id, payload in mfg_data.items():
            print(f"Device Address: {device.address}")
            print(f"Device Name: {device.name}")
            print(f"RSSI: {device.rssi} dBm")
            print(f"TX Power: {advertisement_data.tx_power} dBm")
            print(f"Service UUIDs: {advertisement_data.service_uuids}")
            print(f"Service Data: {advertisement_data.service_data}")
            print(f"Manufacturer Data: {advertisement_data.manufacturer_data}")
            print(f"Advertisement Data: {advertisement_data}")
            print("----")
            print(f"Manufacturer ID: {hex(mfg_id)}")
            print(f"Payload: {payload}")

async def scan():
    scanner = BleakScanner()
    scanner.register_detection_callback(handle_device)
    await scanner.start()
    await asyncio.sleep(5)  # Adjust scan duration as needed
    await scanner.stop()

import asyncio
asyncio.run(scan())
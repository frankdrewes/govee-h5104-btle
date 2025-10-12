
# Name GVH5104_375F
# Device Address E1:3D:04:46:37:5F
# Signal -60
# Local Name GVH5104_375F
# Manufacturer_data {1: b'\x01\x01\x04O\x12c', 76: b'\x02\x15INTELLI_ROCKS_HWPu\xf2\xff\x0c'}
# Service_uuid ['0000ec88-0000-1000-8000-00805f9b34fb']

#!/usr/bin/env python3

import sqlite3
import time
import struct
import asyncio
import os
from datetime import datetime
from bleak import BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.scanner import AdvertisementData
from rich.progress import Progress, BarColumn, TextColumn, TimeRemainingColumn
from rich.table import Table
from rich.console import Console

console = Console()

# Flag to stop scanning once a value is found
found = asyncio.Event()

DB_PATH = "/databases/sensordata.sqlite"  

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')
   
def detection_callback(device: BLEDevice, data: AdvertisementData):
    """
        Summary:
            Called when an update is received from the bluetooth device.
        Parameters:
            BLEDevice: 
                The BLE device.
            AdvertisementData: 
                The advertisement data.
        Returns:
            A dictionary with the sensor data if the device is a Govee H5104, otherwise None.
    """
        
    if not data.local_name or not data.local_name.startswith('GVH5104_'):
        return

    device_data = data.manufacturer_data.get(1) # Govee's manufacturer ID
    if not device_data :   
        return
    
    temperature, humidity = decode_data(device_data[0:5])
    
    signal = data.rssi
    sensor_id=device.name
    battery = int(device_data[5])
    
    table = Table(show_header=False,  title="H5104 BLE Sensor Telemetry")
    table.add_column("Field", style="cyan", no_wrap=True)
    table.add_column("Value", style="magenta")
    table.add_row("Name", device.name)
    table.add_row("Device Address", device.address)
    table.add_row("Sensor ID", sensor_id)
    table.add_row("Temperature", f"{temperature:.2f} °C")
    table.add_row("Humidity", f"{humidity:.2f} %")
    table.add_row("Battery", f"{battery} %")
    table.add_row("Signal", f"{signal} dBm")
    console.print(table)

    # Signal that we're done
    found.set()   
    
def decode_data(bytes) -> 'tuple[float,float,int]':
    """ 
    summary_ 
    Decode temperature, humidity and battery from Govee H5075 advertisement packet.
    Returns temperature in Celsius, relative humidity in percent and battery in percent
    """
    
    # Assuming Data is a bytes object or list of integers
    iTemp = (int(bytes[2]) << 16) | (int(bytes[3]) << 8) | int(bytes[4])

    # Check sign bit (bit 23)
    bNegative = bool(iTemp & 0x800000)

    # Mask off sign bit (keep lower 23 bits)
    iTemp = iTemp & 0x7FFFFF

    # Decode temperature and humidity
    temperature = float(iTemp) / 10000.0
    humidity = float(iTemp % 1000) / 10.0

    if bNegative:
        temperature = -temperature

    # Battery level
    
    #battery = 77

    # if len(bytes) != 5:
    #     raise ValueError("Invalid data length - check #1")
    # # get the battery percentage from byte 4
    # battery = bytes[4] 
    
    # # resize down to 4 bytes so the unpack works
    # bytes=bytes[0:4]
    # if len(bytes) != 4:
    #     raise ValueError("Invalid data length - check #2")
    # else:
    #     # integer values requires 4 bytes (pad with 00 if needed), e.g. 0x112233 --> 0x00112233
    #     raw = struct.unpack(">I", bytes)[0]
    #     if raw & 0x800000:
    #         is_negative_temperature = True
    #         raw = raw ^ 0x800000
    #     else:
    #         is_negative_temperature = False

    #     temperature = int(raw / 1000) / 10
    #     if is_negative_temperature:
    #         temperature = 0 - temperature

    #     humidity = (raw % 1000) / 10
        
    return temperature, humidity

def log_to_sqlite(temperature, humidity, battery, signal, sensor_id):
    print(f"writing to DB @ {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            temperature REAL,
            humidity REAL,
            battery INTEGER,
            signal INTEGER,
            sensor_id TEXT
        )
    """)
    
    cursor.execute("""
        INSERT INTO data (
            timestamp,
            temperature,
            humidity,
            battery,
            signal,
            sensor_id ) 
            VALUES (?, ?, ?, ?, ?, ?) """, 
            (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            temperature,
            humidity,
            battery,
            signal,
            sensor_id
            ) 
                )

    conn.commit()
    conn.close()
    print(f"DB update done")

async def main():
    clear_screen()
    scanner = BleakScanner(detection_callback)
    await scanner.start()

    # Countdown from 60 seconds
    with Progress(
        TextColumn("[cyan]Scanning for Govee H5075 BLE devices..."),
        BarColumn(),
        TextColumn("[progress.remaining] {task.remaining} sec left"),
    ) as progress:
        task = progress.add_task("scan", total=60)
        for remaining in reversed(range(60)):
            if found.is_set():
                break
            await asyncio.sleep(1)
            progress.update(task, completed=60 - remaining)

    await scanner.stop()
    
    if not found.is_set() :
        print(f"Timeout without finding device")
        
asyncio.run(main())
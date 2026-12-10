import threading
import time

import numpy as np
import serial
from serial.tools import list_ports

import config

PORT_HINTS = ("usbmodem", "usbserial", "Arduino", "CH340", "ttyACM", "ttyUSB", "COM")


def find_port():
    if config.PORT:
        return config.PORT
    for port in list_ports.comports():
        text = f"{port.device} {port.description}"
        if any(hint in text for hint in PORT_HINTS):
            return port.device
    raise RuntimeError("No Arduino found. Plug it in, or set PORT in dhwani/config.py.")


class EMGReader:
    """Reads numbers from the Arduino in the background and keeps them in a buffer."""

    def __init__(self, port=None):
        self.serial = serial.Serial(port or find_port(), config.BAUD, timeout=1)
        time.sleep(2)
        self.serial.reset_input_buffer()
        self._buffer = []
        self._lock = threading.Lock()
        self._running = True
        self._thread = threading.Thread(target=self._read_forever, daemon=True)
        self._thread.start()

    def _read_forever(self):
        while self._running:
            line = self.serial.readline()
            try:
                value = int(line.strip())
            except ValueError:
                continue
            with self._lock:
                self._buffer.append(value)

    def clear(self):
        with self._lock:
            self._buffer.clear()

    def take(self):
        """Return everything read since the last clear() or take(), and empty the buffer."""
        with self._lock:
            samples = np.array(self._buffer, dtype=np.int16)
            self._buffer.clear()
        return samples

    def close(self):
        self._running = False
        self._thread.join(timeout=2)
        self.serial.close()

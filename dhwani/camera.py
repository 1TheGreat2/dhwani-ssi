import time

import cv2
import numpy as np

import config

WINDOW = "Dhwani"


class Camera:
    def __init__(self, index=config.CAMERA_INDEX):
        self.cap = cv2.VideoCapture(index)
        if not self.cap.isOpened():
            raise RuntimeError(f"Camera {index} did not open. Check permissions or CAMERA_INDEX.")

    def read(self):
        ok, frame = self.cap.read()
        return frame if ok else None

    def close(self):
        self.cap.release()
        cv2.destroyAllWindows()


def small_gray(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return cv2.resize(gray, config.FRAME_SIZE)


def show(frame, text, color=(255, 255, 255)):
    view = cv2.flip(frame, 1)
    cv2.putText(view, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 6)
    cv2.putText(view, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 2)
    cv2.imshow(WINDOW, view)
    return cv2.waitKey(1) & 0xFF


def wait_for_key(camera, text):
    """Show the live camera with a message until a key is pressed. Returns the key."""
    while True:
        frame = camera.read()
        if frame is None:
            continue
        key = show(frame, text)
        if key != 255:
            return key


def capture_take(emg, camera, prompt):
    """Count down, then record TAKE_SECONDS of EMG and video. Returns (emg, frames, fps)."""
    end = time.time() + config.COUNTDOWN_SECONDS
    while time.time() < end:
        frame = camera.read()
        if frame is not None:
            show(frame, f"{prompt}  ready...", (0, 200, 255))

    emg.clear()
    frames = []
    start = time.time()
    while time.time() - start < config.TAKE_SECONDS:
        frame = camera.read()
        if frame is None:
            continue
        frames.append(small_gray(frame))
        show(frame, f"{prompt}  GO", (0, 255, 0))
    elapsed = time.time() - start
    signal = emg.take()
    return signal, np.stack(frames), len(frames) / elapsed

import sys

import config
from camera import Camera, capture_take, wait_for_key
from emg_reader import EMGReader
from speak import speak

try:
    from model import load_model
except ImportError:
    sys.exit("dhwani/model.py does not exist yet: see GUIDE.md, part 5.")


def main():
    if not config.MODEL_PATH.exists():
        sys.exit(f"No trained model at {config.MODEL_PATH}. Write and run dhwani/train.py first.")
    model = load_model(config.MODEL_PATH)
    emg = EMGReader()
    camera = Camera()
    last = ""
    try:
        while True:
            key = wait_for_key(camera, f"{last}   SPACE: mouth a word   q: quit")
            if key == ord("q"):
                break
            signal, frames, _ = capture_take(emg, camera, "MOUTH IT")
            word, confidence = model.predict(signal, frames)
            last = f"{word} ({confidence:.0%})"
            print(last)
            speak(word)
    finally:
        emg.close()
        camera.close()


if __name__ == "__main__":
    main()

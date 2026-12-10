import random
import sys
import time

import numpy as np

import config
from camera import Camera, capture_take, wait_for_key
from emg_reader import EMGReader


def main():
    person = sys.argv[1] if len(sys.argv) > 1 else "me"
    plan = [word for word in config.WORDS for _ in range(config.TAKES_PER_WORD)]
    random.shuffle(plan)

    emg = EMGReader()
    camera = Camera()
    saved = 0
    try:
        for number, word in enumerate(plan, 1):
            key = wait_for_key(camera, f"{number}/{len(plan)}  next: {word.upper()}  (SPACE, q quits)")
            if key == ord("q"):
                break
            signal, frames, fps = capture_take(emg, camera, word.upper())
            folder = config.DATA_DIR / person / word
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / f"{int(time.time() * 1000)}.npz"
            np.savez_compressed(
                path, emg=signal, frames=frames, word=word, fs=config.SAMPLE_HZ, fps=fps
            )
            saved += 1
            print(f"saved {path.relative_to(config.ROOT)}  emg={len(signal)} samples  video={len(frames)} frames")
    finally:
        emg.close()
        camera.close()
    print(f"done: {saved} takes")


if __name__ == "__main__":
    main()

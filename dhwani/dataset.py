from collections import Counter

import numpy as np

import config


def load_takes(person=None):
    """Load every saved take. Each take is a dict with emg, frames, word, fs, fps, person, path."""
    pattern = f"{person}/*/*.npz" if person else "*/*/*.npz"
    takes = []
    for path in sorted(config.DATA_DIR.glob(pattern)):
        with np.load(path) as file:
            takes.append(
                {
                    "emg": file["emg"],
                    "frames": file["frames"],
                    "word": str(file["word"]),
                    "fs": int(file["fs"]),
                    "fps": float(file["fps"]),
                    "person": path.parent.parent.name,
                    "path": path,
                }
            )
    return takes


if __name__ == "__main__":
    takes = load_takes()
    print(f"{len(takes)} takes")
    for (person, word), count in sorted(Counter((t["person"], t["word"]) for t in takes).items()):
        print(f"  {person:10s} {word:10s} {count}")

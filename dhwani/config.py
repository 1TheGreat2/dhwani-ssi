from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PORT = None
BAUD = 115200
SAMPLE_HZ = 500

CAMERA_INDEX = 0
FRAME_SIZE = (320, 240)

WORDS = ["yes", "no", "water", "help", "stop"]
TAKES_PER_WORD = 10
COUNTDOWN_SECONDS = 1.0
TAKE_SECONDS = 2.0

DATA_DIR = ROOT / "data"
MODEL_PATH = ROOT / "model.bin"

# Dhwani

Dhwani is a **silent-speech interface**. A person mouths a word without making
a sound, and the computer works out which word it was and says it out loud.
It reads two things at once:

- **the jaw and face muscles**, through one EMG sensor (AD8232) on an Arduino;
- **the lips**, through an ordinary webcam.

The project is in progress. The hardware, recording and speech output work.
The recognizer (lip features, the model and its training) is the next stage
and isn't built yet.

## What's here

| Path | What it is | State |
|---|---|---|
| `firmware/emg_stream/emg_stream.ino` | Arduino sketch: sends the EMG signal to the computer, 500 numbers a second | Works |
| `dhwani/config.py` | Every setting in one place: port, camera, word list, take length | Works |
| `dhwani/emg_reader.py` | Reads the Arduino's numbers in the background | Works |
| `dhwani/camera.py` | Opens the webcam, shows the preview, records one take | Works |
| `dhwani/plot_emg.py` | Live graph of the EMG signal, to check the electrodes | Works |
| `dhwani/record.py` | Records a set of takes: every word, several times each, in random order | Works |
| `dhwani/dataset.py` | Loads all saved takes and counts them | Works |
| `dhwani/features.py` | `emg_features` works; `lip_features` not written yet | Half |
| `dhwani/model.py` | The recognizer | Not built yet |
| `dhwani/train.py` | Trains and tests the recognizer | Not built yet |
| `dhwani/live.py` | The live demo: press SPACE, mouth a word, hear it spoken | Waits on the model |
| `dhwani/speak.py` | Text to speech (Mac, Windows, Linux) | Works |
| `HARDWARE.md` | Parts, wiring, electrode placement, **safety** | |
| `ROADMAP.md` | How the system should work at minimum, and where it could go | |
| `GUIDE.md` | Long explanation of every file and every term | |

## Quick start

1. Read `HARDWARE.md`, all of the safety section included. Wire the board.
2. Flash `firmware/emg_stream/emg_stream.ino` with the Arduino IDE.
3. Install Python 3.10 or newer, then:
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Check the signal: `python dhwani/plot_emg.py`. Clench your jaw; the line should jump.
5. Check the voice: `python dhwani/speak.py hello`.
6. Record: `python dhwani/record.py yourname`. Takes are saved in `data/`.
7. Count what you recorded: `python dhwani/dataset.py`.
8. Once `model.py` and `train.py` exist: `python dhwani/live.py`. What they
   need to do is in `GUIDE.md`, part 5.

Recordings of faces and muscles are personal data. `data/` is in
`.gitignore`, so it never goes into git.

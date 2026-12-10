# Guide: what everything does and what everything means

This is the long version. Read it once from top to bottom, then come back to
it as a reference.

- Part 1: the idea in plain words
- Part 2: how a signal travels through the system
- Part 3: every file, every function
- Part 4: the data you record
- Part 5: what isn't built yet, and what it needs to do
- Part 6: glossary (every term, A to Z)
- Part 7: when things go wrong
- Part 8: explaining it to judges

---

## Part 1: the idea in plain words

When you speak, your brain sends signals to the muscles of your jaw, lips,
tongue and throat. Those muscles move **even if no sound comes out**. If a
computer can watch those movements closely enough, it can work out what you
were trying to say. That is **silent speech**.

Dhwani watches the movement two ways:

1. **Electrically.** Muscles make tiny electrical voltages when they
   contract. Electrodes stuck on the skin pick them up. This is **EMG**
   (electromyography). The AD8232 board amplifies these tiny voltages so the
   Arduino can measure them.
2. **Visually.** A webcam films the mouth. The shape of the lips changes
   with each word.

Neither is perfect on its own. EMG sees muscles the camera can't (inside the
cheek, under the chin) but our sensor has only one channel. The camera sees
the lips clearly but can't see the tongue, and words like "pat" and "bat"
look the same. Using both is the point.

Then a **model** (a small piece of machine learning) learns from examples:
"when the numbers look like *this*, the word was *water*". Once it has
learned, the live demo records you, asks the model, and speaks the answer.

---

## Part 2: how a signal travels through the system

```
skin ─► electrodes ─► AD8232 ─► Arduino A0 ─► USB serial ─► emg_reader.py ─┐
                                                                         ├─► capture_take() ─► .npz file
face ─► webcam ──────────────────────────────────────────► camera.py ───┘
                                                                                │
                .npz files ─► dataset.py ─► features.py ─► train.py ─► model.bin
                                                                                │
SPACE ─► capture_take() ─► model.predict() ─► word ─► speak.py ─► loudspeaker
```

Step by step:

1. **Muscle to voltage.** A contracting muscle makes a voltage of a few
   millionths to a few thousandths of a volt on the skin.
2. **AD8232.** Takes the *difference* between the two measuring electrodes,
   multiplies it about a thousand times, filters out some noise, and centres
   it around 1.65 V. Its output is a voltage between 0 and 3.3 V.
3. **Arduino.** Every 2 milliseconds (500 times a second), `analogRead(A0)`
   turns that voltage into a whole number from 0 to 1023. The Arduino prints
   the number as a line of text over USB. If an electrode has come off, it
   prints `-1` instead.
4. **emg_reader.py.** Runs in the background on the computer, reads those
   lines, and keeps the numbers in a list.
5. **camera.py.** Grabs frames from the webcam, shows them on screen with a
   message, and keeps a small grey copy of each frame.
6. **capture_take().** Counts down for 1 second, empties the EMG list, then
   for exactly 2 seconds keeps every camera frame. At the end it collects the
   EMG numbers that arrived in those 2 seconds. That pair (EMG + frames) is
   one **take**.
7. **record.py.** Repeats that for every word, several times, and saves each
   take as a `.npz` file in `data/<person>/<word>/`.
8. **Next stage (not built yet).** Load the takes, turn each into numbers
   (**features**), teach a model, save it.
9. **live.py.** Records one take, gives it to the model, gets back a word
   and how sure the model is, and speaks the word.

---

## Part 3: every file, every function

### `firmware/emg_stream/emg_stream.ino`

The program that runs on the Arduino.

- **Pins.** `A0` is the signal. `D2` and `D3` are the AD8232's "lead off"
  outputs: they go HIGH when an electrode isn't touching skin.
- **`setup()`** runs once at power-on. Starts the serial link at 115200 baud
  and sets D2/D3 as inputs.
- **`loop()`** runs over and over. It checks the clock (`micros()`), and every
  2000 microseconds it reads one sample and prints it. Using
  `nextSampleUs += SAMPLE_PERIOD_US` (instead of "wait 2 ms") keeps the timing
  steady even if one loop runs late.
- **Output.** One number per line: `0`–`1023` is the signal, `-1` means an
  electrode is off.
- **SDN** is not connected to the Arduino at all. It is held on by a resistor
  (see `HARDWARE.md`).

### `dhwani/config.py`

All the settings, so you change them in one place.

| Setting | Meaning |
|---|---|
| `ROOT` | The repo folder, worked out automatically |
| `PORT` | The Arduino's serial port. `None` means "find it automatically". If that fails, set it, e.g. `"/dev/cu.usbmodem1101"` on Mac or `"COM3"` on Windows |
| `BAUD` | Serial speed, must match the sketch: 115200 |
| `SAMPLE_HZ` | How many EMG numbers arrive per second: 500 |
| `CAMERA_INDEX` | Which camera. `0` is the built-in one; try `1` for a USB webcam |
| `FRAME_SIZE` | Size of the grey frames that are saved: 320 × 240 pixels |
| `WORDS` | The vocabulary: the words the system can recognise |
| `TAKES_PER_WORD` | How many times each word is recorded per session |
| `COUNTDOWN_SECONDS` | Time to get ready before each take |
| `TAKE_SECONDS` | Length of every take. Every take has the same length |
| `DATA_DIR` | Where takes are saved: `data/` |
| `MODEL_PATH` | Where your trained model should be saved: `model.bin` |

### `dhwani/emg_reader.py`

Talks to the Arduino.

- **`find_port()`** looks through the serial ports for one that looks like an
  Arduino (names containing `usbmodem`, `usbserial`, `CH340`, `COM` and so
  on). Returns `config.PORT` if you set one.
- **`EMGReader`** is a class (a bundle of data plus functions).
  - `__init__` opens the port, waits 2 seconds (an Uno restarts when the port
    opens), throws away anything half-received, and starts a **background
    thread** that keeps reading.
  - `_read_forever` is that thread: read a line, turn it into a number, add it
    to the buffer. Lines that aren't numbers are skipped.
  - `clear()` empties the buffer.
  - `take()` returns everything collected since the last `clear()`/`take()`
    as a numpy array, and empties the buffer.
  - `close()` stops the thread and closes the port.
- **Why a thread?** The Arduino sends 500 lines a second whether or not we're
  listening. If the program stopped to draw a camera frame, the lines would
  pile up. The thread keeps reading while the rest of the program does other
  things. The **lock** (`threading.Lock`) stops the two from touching the
  buffer at the same moment.

### `dhwani/camera.py`

Talks to the webcam (with OpenCV, `cv2`).

- **`Camera`** opens the camera (`read()` gives one frame, `close()` releases
  it).
- **`small_gray(frame)`** turns a colour frame into a smaller grey one. This
  is what gets saved. Grey keeps files small, and colour adds little for lip
  shape.
- **`show(frame, text)`** mirrors the frame (so it moves like a mirror), writes
  the text on it, and shows it in a window. Returns the key pressed, or 255
  if none.
- **`wait_for_key(camera, text)`** shows the live camera with a message until
  you press a key.
- **`capture_take(emg, camera, prompt)`** is the heart of recording: countdown
  (orange text), clear the EMG buffer, then 2 seconds of "GO" (green text)
  while keeping every frame, then collect the EMG. Returns
  `(emg_samples, frames, fps)`. **fps** is how many frames per second the
  camera actually delivered (often 15–30, depends on the camera and light).

### `dhwani/plot_emg.py`

A live graph of the last 3 seconds of EMG. Use it every time you put the
electrodes on, to check the signal before recording. The title turns red and
says "ELECTRODE OFF" if the board reports a loose electrode.

### `dhwani/record.py`

Records a session. Run `python dhwani/record.py anika` (the name is used as
the folder name).

- Makes a list with every word repeated `TAKES_PER_WORD` times, and
  **shuffles** it. Shuffling matters: if you record all the "yes" takes first
  and you get tired later, the model might learn "tired" instead of "yes".
- For each item: shows "next: WATER", waits for SPACE (or `q` to stop),
  calls `capture_take`, saves the result.
- The file name is the time in milliseconds, so names never clash.
- Prints how many EMG samples and video frames each take got. About 1000
  samples (2 s × 500) and 30–60 frames is normal. Far fewer means something
  is wrong.

### `dhwani/dataset.py`

- **`load_takes(person=None)`** reads every `.npz` file and returns a list of
  dicts. Give a name to load only that person.
- Run it directly (`python dhwani/dataset.py`) to see how many takes there are
  of each word for each person.

### `dhwani/features.py`

Turns a take into a fixed-length list of numbers.

- **`emg_features(signal)`** (done):
  1. Replaces any `-1` (electrode off) with the typical value.
  2. Subtracts the mean, so the signal wobbles around 0.
  3. Takes the absolute value (**rectifying**): muscle activity shows as size,
     not direction.
  4. Smooths with a 50 ms moving average, which gives the **envelope**: a
     smooth curve of "how active was the muscle right now".
  5. Cuts the envelope into 20 equal pieces and averages each, so every take
     becomes exactly 20 numbers.
- **`lip_features(frames)`**: not written yet. See part 5.

### `dhwani/model.py` and `dhwani/train.py`

Not built yet. See part 5.

### `dhwani/live.py`

The demo.

1. Tries to import `load_model` from `model.py`. If the file isn't there, it
   stops with a message.
2. Loads the model from `model.bin`.
3. Loop: show the camera, wait for SPACE, record one take, ask
   `model.predict(emg, frames)`, show and print the word and confidence,
   speak it. `q` quits.

### `dhwani/speak.py`

Text to speech using what the computer already has: `say` on Mac, the
built-in Windows speech engine through PowerShell, `espeak` on Linux. Test it
with `python dhwani/speak.py hello there`.

### `requirements.txt`

The Python libraries to install: `numpy` (arrays and maths), `pyserial`
(serial port), `opencv-python` (camera and windows), `matplotlib` (graphs).
The model will add its own.

### `.gitignore`

Tells git which files to never upload: `data/` (recordings: personal data),
`model.bin`, caches and virtual environments.

---

## Part 4: the data you record

Each take is one `.npz` file (numpy's compressed format) at
`data/<person>/<word>/<time>.npz`, holding:

| Key | Shape / type | Meaning |
|---|---|---|
| `emg` | 1-D array of int16, about 1000 long | The raw EMG numbers (0–1023, or −1 for electrode off) |
| `frames` | 3-D array, (n_frames, 240, 320), uint8 | Grey video, 0 = black, 255 = white |
| `word` | string | The word that was mouthed: the **label** |
| `fs` | int | EMG samples per second (500) |
| `fps` | float | Video frames per second actually achieved |

Open one yourself:

```python
import numpy as np
take = np.load("data/anika/water/1765432100000.npz")
print(take["emg"].shape, take["frames"].shape, take["word"])
```

---

## Part 5: what isn't built yet, and what it needs to do

`live.py` already fixes how the recognizer plugs in. Three pieces sit between
the recordings and `live.py`.

### 5.1 `lip_features(frames)` in `features.py`

- **In:** `frames`, shape `(n_frames, 240, 320)`. `n_frames` changes from take
  to take.
- **Out:** a 1-D numpy array that **always has the same length**.
- **Must:** describe how the mouth moved during the take.
- Things to think about: the frame shows the whole face, not just the
  mouth; people move their heads; the number of frames differs between takes.

### 5.2 `model.py`

Must contain a function:

```python
def load_model(path):
    ...
    return model
```

and the object it returns must have:

```python
model.predict(emg, frames)  # -> (word, confidence)
```

- `emg`: the raw EMG numbers of one take (1-D numpy array).
- `frames`: the grey frames of one take.
- `word`: one of the words in `config.WORDS`, as a string.
- `confidence`: a number from 0 to 1, how sure the model is.

So `predict` has to do the feature step itself, then ask the trained model.

### 5.3 `train.py`

Must:

1. load the takes (`dataset.load_takes()`),
2. turn each into features,
3. split them into **training** and **test** takes,
4. train a model on the training takes,
5. print the accuracy on the **test** takes,
6. save the model to `config.MODEL_PATH` so `load_model` can read it.

Which split, which model, and how to combine EMG and lips are still open.
Keep a note of what is tried and what accuracy each gave; that note is the
most valuable thing to show judges.

---

## Part 6: glossary

**Accuracy.** The fraction of test takes the model got right. 45 right out of
50 is 90%.

**ADC (analog-to-digital converter).** The part of the Arduino that turns a
voltage into a number. The Uno's is **10-bit**: 2¹⁰ = 1024 steps, numbers 0
to 1023.

**AD8232.** A chip made to measure heartbeats (ECG). We use it for muscles
because it is cheap and does the amplifying and filtering for us.

**Ag/AgCl electrode.** Silver / silver-chloride electrode with gel: the
standard sticky pad used in hospitals for ECG.

**Amplifier / gain.** Makes a small signal bigger. Gain 1000 means 1 mV in,
1 V out.

**analogRead.** The Arduino function that reads a voltage on an analog pin
through the ADC.

**Array (numpy).** A grid of numbers. 1-D is a list, 2-D a table, 3-D a stack
of tables (like video frames).

**Baud.** Serial link speed in signals per second; 115200 baud is about 11,500
characters per second.

**Classifier.** A model that picks one answer from a fixed list (our words).

**Confidence.** How sure the model is about its answer, from 0 to 1.

**Dataset.** All the takes together.

**Differential measurement.** Measuring the *difference* between two points.
Noise that hits both electrodes equally (like mains hum) cancels out.

**ECG.** Electrocardiogram: the heart's electrical signal. It can leak into
neck and jaw recordings.

**Electrode.** The sticky pad that touches the skin and picks up the voltage.

**EMG (electromyography).** Recording the electrical activity of muscles.
**sEMG** is surface EMG, from the skin (no needles).

**Envelope.** A smooth curve that follows the "size" of a wiggly signal. It
shows when the muscle was active and how strongly.

**Feature.** A number that describes something useful about a take. A
**feature vector** is the list of them.

**Filter.** Removes parts of a signal: a **low-pass** keeps slow changes and
removes fast ones; a **high-pass** does the opposite; a **notch** removes one
frequency, like 50 Hz mains hum.

**Firmware.** The program that runs on the Arduino.

**fps (frames per second).** How many pictures the camera takes each second.

**Frame.** One picture from the camera.

**Frequency / Hz.** How many times per second something repeats. 500 Hz =
500 times a second.

**Ground / reference electrode (RL).** The electrode on bone, behind the ear,
that gives the sensor a "zero" to measure against.

**Label.** The right answer for a take: the word that was mouthed.

**Leads-off detection.** The AD8232 notices when an electrode isn't touching
skin and raises LO+ or LO−. The sketch prints `-1` then.

**Machine learning.** Teaching a computer from examples instead of writing
rules by hand.

**Mains.** The electricity from the wall socket. Never connect a person with
electrodes to anything plugged into it.

**Model.** The thing that, after training, takes a feature vector and gives a
word.

**Moving average.** Replace each point with the average of its neighbours:
smooths a signal.

**Noise.** Everything in the signal you don't want: hum, movement, heartbeat,
cable wobble.

**.npz.** numpy's file format for saving several arrays together, compressed.

**Overfitting.** When a model memorises the training takes instead of
learning the pattern. It scores very well on training takes and badly on new
ones. Testing on held-back takes catches it.

**Pixel.** One dot of an image. In a grey image, a number from 0 (black) to
255 (white).

**Port / serial port.** The USB connection the Arduino uses to send text to
the computer.

**Rectify.** Take the absolute value: turn negative values positive.

**Sample.** One measurement. **Sample rate** is how many per second (500 Hz
here).

**SDN.** The AD8232's shutdown pin. LOW = off. Held HIGH by a 10 kΩ resistor
to 3.3 V.

**Silent speech.** Speaking without sound: mouthing words.

**Take.** One recording of one word: 2 seconds of EMG and video.

**Test set.** Takes held back and never used for training, only for measuring
accuracy.

**Thread.** A part of a program that runs at the same time as the rest.

**Training.** Showing the model the training takes and their labels so it
can learn.

**Training set.** The takes the model learns from.

**TTS (text to speech).** The computer reading text aloud.

**Virtual environment (venv).** A private folder of Python libraries for one
project, so projects don't clash.

**Vocabulary.** The fixed list of words the system can recognise
(`config.WORDS`).

---

## Part 7: when things go wrong

| Problem | Likely cause | Fix |
|---|---|---|
| "No Arduino found" | Not plugged in, or an unusual port name | Set `PORT` in `config.py`. On Mac, `ls /dev/cu.*` lists ports |
| "could not open port" / "Resource busy" | Arduino IDE Serial Monitor/Plotter is open | Close it. Only one program can use the port |
| Signal is flat | SDN not pulled up, or 3.3V wire loose | Check the 10 kΩ resistor from SDN to 3.3V |
| Signal is always `-1` | Electrodes off or cable not plugged in | Press the pads on firmly, check the 3.5 mm plug |
| Signal is a huge regular wave | Mains hum: laptop plugged in | Unplug the charger |
| Regular bumps about once a second | Heartbeat leaking in | Move electrodes up, away from the neck |
| Camera doesn't open | Permission, or wrong index | Mac: System Settings → Privacy → Camera, allow Terminal. Try `CAMERA_INDEX = 1` |
| Very few frames per take | Dark room or slow camera | More light, face the window |
| Far fewer than 1000 EMG samples | Port too slow or USB hub | Plug straight into the laptop |
| No voice on Linux | espeak not installed | `sudo apt install espeak` |

---

## Part 8: explaining it to judges

- **The problem.** People who can't use their voice still move their speech
  muscles. Dhwani reads those movements and speaks for them.
- **What makes it interesting.** It combines two kinds of sensing: muscle
  electricity and lip video. Each covers the other's blind spots.
- **What it costs.** The AD8232, an Arduino and a webcam: a tiny fraction of
  a lab system.
- **The honest number.** Accuracy on takes the model never saw, compared
  with chance (20% for 5 words). Say how many takes and how many people.
- **What you learned.** What worked, what didn't, and why. Judges value an
  honest "this didn't work, and here's what we found out" over a demo that
  only works once.

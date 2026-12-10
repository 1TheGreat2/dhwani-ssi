# Hardware

## Parts

| Part | Notes |
|---|---|
| AD8232 heart-rate breakout board | Red board with a 3.5 mm jack and pins GND, 3.3V, OUTPUT, LO−, LO+, SDN |
| Arduino Uno (or a clone) | Any 5 V Uno-type board with a 3.3V pin |
| Electrode cable | The 3-lead cable with a 3.5 mm plug that comes with the AD8232 |
| Gel electrodes | Disposable Ag/AgCl snap electrodes. Use each one once |
| 10 kΩ resistor | For the SDN pin (see below) |
| Jumper wires, USB cable | |
| Laptop with a webcam | Running on **battery** during recording |

## Wiring

```
AD8232      Arduino Uno
GND    ───  GND
3.3V   ───  3.3V          (never 5V)
OUTPUT ───  A0
LO−    ───  D3
LO+    ───  D2
SDN    ───  10 kΩ ─── 3.3V
```

**About SDN:** SDN is the board's "off switch". LOW means off. On many of
these boards the resistor that should hold it HIGH is missing, so the chip
sits switched off and the output is flat. The 10 kΩ resistor to 3.3V fixes
that. **Never wire SDN to an Arduino pin**: a Uno pin puts out 5 V, and the
AD8232 is only rated up to 3.6 V.

## Electrodes

The cable has three leads, usually coloured and labelled:

| Lead | Where | Role |
|---|---|---|
| RA (often red) | On the muscle, e.g. the cheek over the jaw muscle | Measuring electrode 1 |
| LA (often yellow) | On the same muscle, 2–3 cm from the first | Measuring electrode 2 |
| RL (often green) | On bone with no muscle: behind the ear | Reference |

The sensor measures the **difference** between RA and LA, so both go on the
same muscle. Try the cheek (masseter), under the chin, or beside the mouth,
and use `plot_emg.py` to see which spot gives the clearest signal when you
mouth words. Wipe the skin with an alcohol swab first and let it dry.

## Safety: read every time

1. **The laptop runs on battery and is unplugged from the wall** whenever
   electrodes are on a person. No chargers, no mains-powered monitors or hubs.
2. The AD8232 gets **3.3 V only**.
3. Electrodes go on the face, jaw and neck only, never on or across the chest.
4. Never put electrodes on broken or irritated skin. Stop if the skin itches
   or burns.
5. This is a student project, **not a medical device**.
6. Ask everyone you record for permission before recording, and get a
   parent's permission too if they are under 18. Keep their recordings private.

## Checking it works

1. Flash the sketch, open the Arduino IDE's **Serial Plotter** at 115200 baud.
2. With no electrodes on, it shows `-1` (the electrodes are "off").
3. With electrodes on, it shows a wavy line around 300–350. Clench your jaw:
   it should burst up and down. If it stays flat, check SDN and the 3.3V wire.
4. Close the Serial Plotter before running any Python script: only one
   program can use the port at a time.

// Dhwani: stream one EMG channel from an AD8232 to the computer.
//
// Wiring (see HARDWARE.md):
//   AD8232 3.3V   -> Arduino 3.3V   (never 5V)
//   AD8232 GND    -> Arduino GND
//   AD8232 OUTPUT -> Arduino A0
//   AD8232 LO+    -> Arduino D2
//   AD8232 LO-    -> Arduino D3
//   AD8232 SDN    -> 10 kOhm resistor -> 3.3V   (never to an Arduino pin)
//
// Output: one number per line, 500 lines per second, at 115200 baud.
//   0..1023 = the signal level
//   -1      = an electrode is off the skin

const int PIN_SIGNAL = A0;
const int PIN_LO_PLUS = 2;
const int PIN_LO_MINUS = 3;
const unsigned long BAUD = 115200;
const unsigned long SAMPLE_PERIOD_US = 2000;

unsigned long nextSampleUs;

void setup() {
  Serial.begin(BAUD);
  pinMode(PIN_LO_PLUS, INPUT);
  pinMode(PIN_LO_MINUS, INPUT);
  nextSampleUs = micros();
}

void loop() {
  if ((long)(micros() - nextSampleUs) < 0) {
    return;
  }
  nextSampleUs += SAMPLE_PERIOD_US;

  if (digitalRead(PIN_LO_PLUS) == HIGH || digitalRead(PIN_LO_MINUS) == HIGH) {
    Serial.println(-1);
  } else {
    Serial.println(analogRead(PIN_SIGNAL));
  }
}

// ALII filter test on the breadboards (Arduino used only as a signal source and voltmeter)
// Wiring: D8 -> 10k -> node X -> 10k -> GND; node X -> buffer input (LM358P pin 5, LDR divider removed);
//         A1 -> filter output (LM358P pin 1); Arduino GND -> circuit GND.
// Serial Plotter at 115200 baud. Send '1'=2 Hz, '2'=10.2 Hz, '3'=15.9 Hz, '4'=50 Hz, '5'=100 Hz, 'r'=retake.
// Each capture: square wave runs 0.6 s to settle, then 50 samples over 2.5 cycles are stored and plotted once.

const int OUT_PIN = 8;
const int N = 50;

uint8_t bufIn[N];
int bufOut[N];
unsigned long halfPeriodUs = 250000UL; // 2 Hz

void captureAndPlot(unsigned long halfUs) {
  unsigned long sampleStepUs = halfUs / 10UL; // 20 samples per cycle
  bool outState = false;
  digitalWrite(OUT_PIN, LOW);

  // 1. let the filter settle for 600 ms
  unsigned long startUs = micros();
  unsigned long lastToggle = startUs;
  while (micros() - startUs < 600000UL) {
    unsigned long now = micros();
    if (now - lastToggle >= halfUs) {
      lastToggle += halfUs;
      outState = !outState;
      digitalWrite(OUT_PIN, outState);
    }
  }

  // 2. record 50 samples
  int idx = 0;
  unsigned long lastSample = micros();
  while (idx < N) {
    unsigned long now = micros();
    if (now - lastToggle >= halfUs) {
      lastToggle += halfUs;
      outState = !outState;
      digitalWrite(OUT_PIN, outState);
    }
    if (now - lastSample >= sampleStepUs) {
      lastSample += sampleStepUs;
      bufIn[idx] = outState ? 1 : 0;
      analogRead(A1);            // dummy read lets the ADC input settle
      bufOut[idx] = analogRead(A1);
      idx++;
    }
  }

  // 3. plot (Min/Max fix the plotter scale)
  for (int i = 0; i < N; i++) {
    float vOut = bufOut[i] * (5.0 / 1023.0);
    Serial.print("Min:0,Max:3,In_Ref:");
    Serial.print(bufIn[i] ? 2.50 : 0.00);
    Serial.print(",Filter_Out:");
    Serial.println(vOut, 3);
    delay(10);
  }
}

void setup() {
  pinMode(OUT_PIN, OUTPUT);
  Serial.begin(115200);
  delay(1200);
  captureAndPlot(halfPeriodUs);
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    bool trigger = false;
    if (c == '1') { halfPeriodUs = 250000UL; trigger = true; } // 2 Hz
    if (c == '2') { halfPeriodUs = 49020UL;  trigger = true; } // 10.2 Hz (-3 dB)
    if (c == '3') { halfPeriodUs = 31446UL;  trigger = true; } // 15.9 Hz (f0)
    if (c == '4') { halfPeriodUs = 10000UL;  trigger = true; } // 50 Hz
    if (c == '5') { halfPeriodUs = 5000UL;   trigger = true; } // 100 Hz
    if (c == 'r' || c == 'R') { trigger = true; }
    if (trigger) captureAndPlot(halfPeriodUs);
  }
}

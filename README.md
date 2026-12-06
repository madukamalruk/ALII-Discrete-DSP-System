<p align="center">
  <img src="docs/images/alii-signal-path.gif" width="100%" alt="ALII signal path animation: sense ambient light, filter the voltage, encode a 3-bit level, and display four readings.">
</p>

# Advanced Light Intensity Indicator (ALII)

![Course](https://img.shields.io/badge/course-EE3024%20Digital%20Signal%20Processing-1f6feb)
![University](https://img.shields.io/badge/University%20of%20Moratuwa-Dept.%20of%20Electrical%20Engineering-8250df)
![Simulation](https://img.shields.io/badge/simulation-Proteus%20%7C%20LTspice-2da44e)
![Build](https://img.shields.io/badge/hardware-breadboard%20prototype-bf8700)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**A breadboard light-level indicator built entirely with analog circuitry and 74-series / CD4000 logic: no microcontroller, no ADC chip.** A light-dependent resistor senses ambient light. A custom 3-bit flash ADC quantizes the signal to a level from **0 to 7**, and four seven-segment displays show how the same reading behaves with different timing and averaging.

**EE3024 Digital Signal Processing** · Department of Electrical Engineering · University of Moratuwa, Sri Lanka · December 2026

[Project report](report/ALII_Report.pdf) · [Circuit schematic](simulation/proteus_main/alii_main_schematic.pdf) · [Demo video (v1.0 release)](https://github.com/madukamalruk/ALII-Discrete-DSP-System/releases/latest) · [Demo frames](#four-views-of-the-same-light-level) · [Reproduce the tests](#reproduce-the-tests)

<p align="center">
  <img src="docs/images/hardware_overview.jpg" alt="The completed ALII breadboard prototype, with its analog front end and four seven-segment displays." width="100%">
</p>

## Four views of the same light level

| Display | Location on the prototype | Intended behavior |
| :-- | :-- | :-- |
| **Real time** | Top left | Shows the current ADC level (`0`–`7`) immediately as the light changes. |
| **Stable level** | Middle left | Keeps its previous reading until the sampled level stays unchanged for the configured delay. |
| **Block average** | Middle right | Averages 16 samples and holds the rounded result until the next block completes. The recorded prototype did not hold this result. |
| **Moving average** | Bottom right | Smooths the 16 most recent rounded block averages (256 samples) and updates once per block. |

In the demonstration video (attached to the [latest release](https://github.com/madukamalruk/ALII-Discrete-DSP-System/releases/latest)), the light sensor was shaded with a cloth at about **01:07**. The raw display had already dropped to **2** in both frames. Display **A** held **7** and switched to **2** about **55 s** after shading. Display **B** is the moving average, which falls gradually. The timestamps are from the source footage, which was sped up in parts for the submitted video.

| 02:01 · Stable display still at 7 | 02:05 · Stable display now at 2 |
| :-- | :-- |
| ![Before the stable display updates](docs/images/demo_0201.jpg) | ![After the stable display updates](docs/images/demo_0205.jpg) |

## How ALII works

![Original system diagram showing the sensor, filter, flash ADC, digital processing branches, and displays](docs/images/block_diagram.png)

1. **Sense.** The LDR and a 100 kΩ potentiometer form a voltage divider on the 5 V rail. More light lowers the LDR resistance and raises the divider voltage. The potentiometer adjusts the range of light that maps to the eight levels.
2. **Filter.** An LM358P on the breadboard provides a unity-gain input buffer and a second-order Sallen–Key low-pass stage. The filter uses two 100 kΩ resistors and two 100 nF capacitors. Its nominal natural frequency is **15.9 Hz**, its quality factor is **0.5**, and its sinusoidal −3 dB point is **10.2 Hz**.
3. **Quantize.** A ladder with one 4.7 kΩ resistor and seven 1 kΩ resistors sets seven thresholds, nominally **0.43 V to 2.99 V**. Seven comparators (two LM339N) and an active-low 74LS148 priority encoder directly produce the 3-bit level. The flash converter runs without a conversion clock.
4. **Process.** The stability branch uses 74LS273 registers, a 74LS86 XOR compare, and cascaded 74LS161 counters to restart the delay on a change. The averaging branch uses 74HC83 adders for the block total and 74HC595 shift registers to store block results for the running sum. Two adjustable NE555 clocks on the breadboards set the stability and averaging rates independently.
5. **Display.** CD4511BE decoders drive four common-cathode seven-segment displays. The ALII circuit contains no microcontroller or dedicated ADC IC. An Arduino Uno is used only in the separate filter test fixture.

### The averaging logic

Each block adds 16 unsigned 3-bit readings. The intended circuit rounds the block mean using `(sum + 8) >> 4`. The moving stage adds the incoming block result and subtracts the oldest one from its running sum, then applies the same rounding operation. The history represents **256 input samples** and advances in **16-sample steps**. It stores just **16 block results**, so the intermediate rounding can make the displayed value differ from a direct average of 256 raw samples.

In the Proteus circuit, the block latch and moving stage share an update edge, so the moving stage receives the previous block result. The history starts with zero entries and fills over 16 blocks.

## Results

### Analog filter simulation

The LTspice netlists use an idealized op-amp. With a 1 V AC input, the output magnitude gives the filter gain. For the transient test, the input steps from **2 V to 3 V** with injected tones at **50 Hz** and **100 Hz**.

| Frequency response | Transient response |
| :-- | :-- |
| ![Simulated filter gain versus frequency](docs/images/filter_gain.png) | ![Simulated input and output during the 2 V to 3 V step with interference](docs/images/filter_step.png) |

| Frequency | Simulated gain |
| :-- | --: |
| 1 Hz | −0.03 dB |
| 10 Hz | −2.9 dB |
| 50 Hz | −20.7 dB |
| 100 Hz | −32.1 dB |

The report gives about **0.52 Vpp** ripple at the transient input and **0.04 Vpp** at the output after the step.

### Analog filter breadboard test

The Arduino fixture applied a nominal **0–2.5 V square wave** at the buffer input. Expected peak-to-peak output accounts for the square wave’s harmonics and uses the measured **2 Hz** swing as the amplitude reference. The measured voltages agree within **4% at the reported precision**.

| Test frequency | Measured output | Expected output |
| :-- | --: | --: |
| 2 Hz | 2.34 Vpp | 2.34 Vpp (reference) |
| 10.2 Hz | 2.08 Vpp | 2.14 Vpp |
| 15.9 Hz | 1.56 Vpp | 1.60 Vpp |
| 50 Hz | 0.26 Vpp | 0.27 Vpp |
| 100 Hz | 0.08 Vpp | 0.08 Vpp |

[View all five bench captures](hardware_test/filter_test_all_frequencies.png) · [Open the Arduino test sketch](hardware_test/filter_square_wave_test/filter_square_wave_test.ino)

### Whole-system demo

| Check | Recorded observation |
| :-- | :-- |
| Real-time response | ✅ Level 7 in room light and 2 after shading, then 1 later in the run. |
| Stability delay | ✅ The stable display held 7 while the cloth was placed, then switched to 2 after about 55 s. |
| Moving-average trend | ✅ The display rose from 0 to 6 before falling gradually to 1, showing smooth averaging. |
| Block-average hold | ❌ The display followed a running total and returned to 0 at the block boundary. |
| Reset buttons | ⚪ Not pressed in the recorded run; all registers start at 0 at power-on. |

## Prototype limitations

| Area | What the report found |
| :-- | :-- |
| **Block-average latch** | The latch and accumulator clear share an edge. The report proposes separating those events and checking the breadboard latch clock. |
| **Averaging window** | The nominal clock components imply **18–54 s** for 256 samples, compared with the assignment’s **300–900 s** target. The recorded behavior was slower than the nominal calculation. A divide-by-16 stage is a proposed improvement. |
| **Reset and stability control** | The averaging reset omits the accumulator, so a partial block can carry over. The stability section has no working bypass switch. |
| **Thresholds and supply** | The comparator inputs have no hysteresis. Noise near a threshold can toggle the raw code. The low-pass stage filters the sensor signal, while the reference ladder is powered directly from the 5 V rail. |
| **Logic and display drive** | The report flags the 74LS-to-CD4511BE high-level margin and the need for individual segment current-limiting resistors. |

The [project report](report/ALII_Report.pdf) provides the full circuit description, timing and wiring differences (Table 7), captured observations (Table 10), and proposed changes (Section 10).

## Reproduce the tests

### Proteus · full circuit

1. Open [alii_main.pdsprj](simulation/proteus_main/alii_main.pdsprj) in Proteus 8.13 or later.
2. Adjust the simulated sensor source **V3** and run the simulation. The main sheet has **two displays** for the stable and moving-average outputs. It uses different op-amps, counters, and display decoders from the breadboard, so its timing and outputs should be interpreted using the schematic.
3. To inspect the circuit without Proteus, open the [schematic PDF](simulation/proteus_main/alii_main_schematic.pdf) or [SVG export](simulation/proteus_main/alii_main.svg).

### LTspice · analog filter

1. Open [filter_ac.cir](simulation/ltspice_filter/filter_ac.cir) for the gain curve or [filter_step.cir](simulation/ltspice_filter/filter_step.cir) for the step experiment.
2. Run the netlist. Plot `V(out)` for the AC sweep. For the transient test, plot `V(vs)` and `V(out)` to compare the input and output.
3. Open the SPICE Error Log for the `.meas` results.

### Arduino Uno · filter measurement fixture

1. Disconnect the LDR divider from the buffer input. Wire **D8 → 10 kΩ → midpoint → 10 kΩ → GND**, connect the midpoint to **LM358P pin 5**, and wire **LM358P pin 1 → A1**. Connect the Uno and ALII grounds.
2. Upload [filter_square_wave_test.ino](hardware_test/filter_square_wave_test/filter_square_wave_test.ino) and open the serial interface at **115200 baud**. Commands `1` through `5` select **2, 10.2, 15.9, 50, and 100 Hz**, respectively. Send `r` to repeat a capture.
3. Each capture sends 50 output samples over approximately 2.5 cycles, along with the nominal square-wave input reference.

## Repository guide

| Location | What you’ll find |
| :-- | :-- |
| [`report/`](report) | [PDF](report/ALII_Report.pdf) and [editable Word report](report/ALII_Report.docx) (14 pages). |
| [`simulation/proteus_main/`](simulation/proteus_main) | Complete circuit project, schematic exports, netlist, and reusable clips. |
| [`simulation/proteus_blocks/`](simulation/proteus_blocks) | Development sheets for the stability and averaging stages. |
| [`simulation/ltspice_filter/`](simulation/ltspice_filter) | AC and transient filter test circuits. |
| [`hardware_test/`](hardware_test) | Arduino filter test fixture and five frequency captures. |
| [`docs/images/`](docs/images) | Breadboard photography, demo frames, block diagram, plots, and README animation. |

The demonstration video (3 min, 48 MB) and report PDF are attached to the [latest release](https://github.com/madukamalruk/ALII-Discrete-DSP-System/releases/latest).

## Team

| Member | Index | Main responsibility |
| :-- | :-- | :-- |
| Malruk G.M. | 240417B | Analog filter, flash ADC and real-time display |
| Madusanka T.U.N. | 240409D | Stability output |
| Munasinghe M.A.A.K. | 240440M | Block-average output |
| Madhusankha H.S. | 240401V | Moving average and clocks |
| Nadil B.G.D. | 240446L | Moving average and clocks |

All five members contributed to the design, the Proteus simulation, building and debugging the boards, and writing the report. Section 11 of the report details individual contributions and the use of AI tools.

Department of Electrical Engineering, University of Moratuwa, Sri Lanka.

## License

Released under the [MIT License](LICENSE).

# ALII: Advanced Light Intensity Indicator

**A light meter built entirely from discrete analog parts and 74-series / CD4000 logic: no microcontroller, no ADC chip.**

![Course](https://img.shields.io/badge/course-EE3024%20Digital%20Signal%20Processing-1f6feb)
![University](https://img.shields.io/badge/University%20of%20Moratuwa-Dept.%20of%20Electrical%20Engineering-8250df)
![Simulation](https://img.shields.io/badge/simulation-Proteus%20%7C%20LTspice-2da44e)
![Build](https://img.shields.io/badge/hardware-breadboard%20prototype-bf8700)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

ALII reads room light with an LDR, turns it into a level from 0 to 7 with a flash ADC, and processes that level with plain logic ICs. Four 7-segment displays show the raw reading and three processed versions of it. It was designed and built by a team of five students for the EE3024 Digital Signal Processing module at the University of Moratuwa, Sri Lanka (December 2026).

![The complete circuit on breadboards](docs/images/hardware_overview.jpg)

## What it does

| Display | What it shows | How it is made |
|---|---|---|
| Real time | the current light level, 0 to 7 | flash ADC: 7 comparators and a priority encoder |
| Stable value | changes only after the level has stayed the same for a set time | register, XOR compare and counters |
| Block average | the average of each block of 16 samples | adders and a result latch |
| Moving average | the average of the last 16 block averages (256 samples) | shift registers and a running-sum adder |

The two frames below come from the demonstration video. The sensor was shaded with a cloth at about 01:07. Display A (the stable value) is still 7 at 02:01, and changes to the new level 2 at 02:05, once the level has held long enough. Display B is the moving average, which falls slowly.

| 02:01 | 02:05 |
|---|---|
| ![Stable display still at 7](docs/images/demo_0201.jpg) | ![Stable display changed to 2](docs/images/demo_0205.jpg) |

## How it works

![Block diagram](docs/images/block_diagram.png)

1. **Sensor.** An LDR in a divider with a 100 kΩ potentiometer, from a 5 V rail. The potentiometer sets the sensitivity.
2. **Analog front end.** A unity-gain buffer, then a unity-gain Sallen-Key low-pass filter (100 kΩ, 0.1 µF, Q = 0.5, f₀ = 15.9 Hz, −3 dB at 10.2 Hz). Both op-amps are in one LM358P. The filter cuts 50 Hz mains hum by 20.7 dB and 100 Hz lamp flicker by 32.1 dB.
3. **Flash ADC.** A resistor ladder (4.7 kΩ + 7 × 1 kΩ) sets seven thresholds. Seven comparators (two LM339N) and a 74LS148 priority encoder give a 3-bit level.
4. **Stability section.** 74LS273 registers, a 74LS86 XOR compare and 74LS161 counters. The displayed value is updated only when the new level has not changed for the stable time.
5. **Averaging.** 74HC83 adders for the block average. 74HC595 shift registers and adders keep a running sum of the last 16 block averages for the moving average.
6. **Clocks and displays.** Two NE555 timers supply the sample and averaging clocks. CD4511BE decoders drive common-cathode 7-segment displays.

## Results

### Filter, simulated

| Gain against frequency | Light step with 50 Hz and 100 Hz interference |
|---|---|
| ![Filter gain](docs/images/filter_gain.png) | ![Filter step response](docs/images/filter_step.png) |

### Filter, measured on the breadboards

A 0 to 2.5 V square wave was applied to the buffer input, and the filter output was read with an Arduino Uno. The Arduino was used only as a signal source and voltmeter, not as part of ALII. Every value is within 4% of the expected one.

| Test frequency | Measured p-p | Expected p-p |
|---|---|---|
| 2 Hz | 2.34 V | 2.34 V (reference) |
| 10.2 Hz (−3 dB point) | 2.08 V | 2.14 V |
| 15.9 Hz (f₀) | 1.56 V | 1.60 V |
| 50 Hz (mains) | 0.26 V | 0.27 V |
| 100 Hz (lamp flicker) | 0.08 V | 0.08 V |

![Filter test captures](hardware_test/filter_test_all_frequencies.png)

### Whole system, on the breadboards

| Check | Result |
|---|---|
| Real-time display follows the light | ✅ 7 in room light, 2 when shaded |
| Stable display waits before changing | ✅ changed from 7 to 2 about 55 s after shading |
| Brief changes are ignored | ✅ stayed at 7 while the cloth was being placed |
| Moving average follows slowly | ✅ rose from 0 to 6, then fell to 1 after shading |
| Block average holds each result | ❌ follows the running total instead of holding the latched value |
| Reset buttons | ⚪ not pressed in the recorded run; all registers start at 0 at power-on |

## Known limitations

Section 10 of the report covers each of these in detail, with a proposed fix.

- The averaging window on the boards is 18 s to 54 s, well below the 300 to 900 s the task asked for. One more 74LS161 dividing the averaging clock by 16 would cover nearly all of it.
- The block-average latch and the accumulator clear share one clock edge, which is the likely cause of the block-average result not holding.
- There is no switch to turn off the stability feature, and no comparator hysteresis.
- The filter acts on the sensor signal, not on the supply rail that also feeds the reference ladder.

## Repository contents

| Folder | Contents |
|---|---|
| [`report/`](report) | The full project report (PDF and Word, 14 pages) |
| [`simulation/proteus_main/`](simulation/proteus_main) | Complete Proteus schematic (`alii_main.pdsprj`), PDF and SVG exports, netlist, ADC and clock clips |
| [`simulation/proteus_blocks/`](simulation/proteus_blocks) | Smaller Proteus sheets used while developing the stability, block and moving-average sections |
| [`simulation/ltspice_filter/`](simulation/ltspice_filter) | LTspice netlists: filter frequency response, and step response with 50/100 Hz interference |
| [`hardware_test/`](hardware_test) | Arduino sketch and serial-plotter captures of the filter test |
| [`docs/images/`](docs/images) | Figures used in this README |

The demonstration video (3 min, 48 MB) is attached to the [latest release](https://github.com/madukamalruk/ALII-Discrete-DSP-System/releases/latest), together with the report PDF.

## Running the simulations

- **LTspice:** open a `.cir` file in `simulation/ltspice_filter/`, press Run, and plot `V(vs)` (input) and `V(out)`.
- **Proteus:** open `simulation/proteus_main/alii_main.pdsprj` in Proteus 8.13 or later and start the simulation. If you only want to look at the circuit, `alii_main_schematic.pdf` needs no software.

The breadboard build differs from the Proteus sheet in a few places (CD4511BE decoders instead of 7448, 74LS161 counters instead of the 74HC4040, LM358P instead of LM741). Table 7 of the report lists every difference.

## Team

| Member | Index | Main responsibility |
|---|---|---|
| Malruk G.M. | 240417B | Flash ADC and filter |
| Madusanka T.U.N. | 240409D | Stability output |
| Munasinghe M.A.A.K. | 240440M | Block average |
| Madhusankha H.S. | 240401V | Moving average and clocks |
| Nadil B.G.D. | 240446L | Moving average and clocks |

All members took part in the design, the Proteus simulation, building and debugging the boards, and writing the report. The use of AI tools is described in Section 11 of the report.

Department of Electrical Engineering, University of Moratuwa, Sri Lanka.

## License

Released under the [MIT License](LICENSE).

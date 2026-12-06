# Advanced Light Intensity Indicator (ALII)

EE3024 Digital Signal Processing group project, Department of Electrical Engineering, University of Moratuwa (December 2026).

ALII measures room light with an LDR and shows it as a level from 0 to 7 on four 7-segment displays. The whole design uses discrete analog parts and 74-series / CD4000 logic ICs, with no microcontroller:

| Display | What it shows |
|---|---|
| Real time | the current level from the flash ADC |
| Stable value | updates only after the level has stayed the same for a set time |
| Block average | the average of each block of 16 samples |
| Moving average | the average of the last 16 block averages (256 samples) |

![Block diagram](docs/images/block_diagram.png)

## Signal path

1. **Sensor:** LDR in a divider with a 100 kΩ potentiometer, from a 5 V rail.
2. **Analog front end:** unity-gain buffer, then a unity-gain Sallen-Key low-pass filter (100 kΩ, 0.1 µF, Q = 0.5, f₀ = 15.9 Hz, −3 dB at 10.2 Hz). Both op-amps are in one LM358P. The filter reduces 50 Hz mains hum by 20.7 dB and 100 Hz lamp flicker by 32.1 dB.
3. **Flash ADC:** a resistor ladder (4.7 kΩ + 7 × 1 kΩ), seven comparators (two LM339N) and a 74LS148 priority encoder give a 3-bit level.
4. **Digital processing:** 74LS273 registers, 74LS86 XOR compare and 74LS161 counters for the stable value; 74HC83 adders for the block average; 74HC595 shift registers and adders for the moving average. Two NE555 timers supply the clocks.
5. **Displays:** CD4511BE decoders (7448 in Proteus) and common-cathode 7-segment displays.

## Filter measured on the breadboards

A 0 to 2.5 V square wave was applied to the buffer input, and the filter output was read with an Arduino (used only as a signal source and voltmeter). Every value is within 4% of the expected one.

| Test frequency | Measured p-p | Expected p-p |
|---|---|---|
| 2 Hz | 2.34 V | 2.34 V (reference) |
| 10.2 Hz (−3 dB) | 2.08 V | 2.14 V |
| 15.9 Hz (f₀) | 1.56 V | 1.60 V |
| 50 Hz | 0.26 V | 0.27 V |
| 100 Hz | 0.08 V | 0.08 V |

![Filter test](hardware_test/filter_test_all_frequencies.png)

## Repository contents

| Folder | Contents |
|---|---|
| `report/` | Project report (PDF and Word) |
| `simulation/proteus_main/` | Complete Proteus schematic (`alii_main.pdsprj`), PDF and SVG exports, netlist, ADC and clock clips |
| `simulation/proteus_blocks/` | Smaller Proteus sheets used while developing the stability, block and moving-average sections |
| `simulation/ltspice_filter/` | LTspice netlists: filter frequency response and step response with 50/100 Hz interference |
| `hardware_test/` | Arduino sketch and serial plotter captures of the filter test |
| `docs/images/` | Figures used in this README |

To run the filter simulations, open a `.cir` file in LTspice, press Run, and plot `V(vs)` and `V(out)`. The Proteus project needs Proteus 8.13 or later.

The breadboard build differs from the Proteus sheet in a few places (CD4511BE decoders, 74LS161 counters instead of the 74HC4040, LM358P instead of LM741). Table 7 of the report lists every difference, and Section 10 lists the known limitations.

The demonstration video was submitted with the report and is not stored in this repository.

## Team

| Member | Index | Main responsibility |
|---|---|---|
| Malruk G.M. | 240417B | Flash ADC and filter |
| Madusanka T.U.N. | 240409D | Stability output |
| Munasinghe M.A.A.K. | 240440M | Block average |
| Madhusankha H.S. | 240401V | Moving average and clocks |
| Nadil B.G.D. | 240446L | Moving average and clocks |

All members took part in the design, the Proteus simulation, building and debugging the boards, and writing the report. The use of AI tools is stated in the report.

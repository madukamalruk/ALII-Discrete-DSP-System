# ALII Rev B: Breadboard Wiring and Viva Guide

This guide covers the breadboard build, the bring-up tests and viva preparation for the **Ambient Light Intensity Indicator (ALII), Rev B**.
Every pin table in Part 3 is generated from `netlist/alii_netlist.py`. That is the same netlist that draws `ALII_Master_Schematic.pdf` and that passes the gate-level simulation in `netlist/alii_sim.py`. If you change a wire, change it in the netlist and regenerate everything:

```bash
python netlist/alii_sim.py
python netlist/gen_schematic.py
python netlist/gen_wiring_guide.py
```

---

## Part 1: Before you start

### 1.1 Rules that prevent most faults
1. **Power.** Use a regulated **5.0 V supply rated at least 1 A**. Put one **100 nF** ceramic capacitor across VCC and GND at *every* IC, legs shorter than 1 cm. Put one **100 µF** capacitor where power enters each breadboard.
2. **Pin 1 orientation.** Check it on every chip before you power up. LS83 is the odd one: **VCC is pin 5 and GND is pin 12**.
3. **No floating CMOS inputs.** Every unused input of a 74HC or CD4075 gate goes to GND. The tables mark these.
4. **LS to CMOS pull-ups (†).** Fourteen nets go from a 74LS output into a 74HC or CD40xx input. Each one gets a **4.7 kΩ resistor to +5 V**. Without it, an LS high level (about 3.4 V) is below the CMOS threshold (3.5 V).
5. **CD4075 drives only one LS input.** Its outputs are weak. Do not add LS loads to DIFF, CLRQ or EN.
6. **Build and test one stage at a time**, in the order of Part 2. Do not wire the whole board and then switch on.

### 1.2 Parts to collect (57 ICs)
| Part | Qty | Refs |
|---|---|---|
| LM358 | 1 | U1 |
| LM339 | 2 | U2, U3 |
| 74HC04 | 5 | U4, U44, U45, U51, U52 |
| 74HC08 | 5 | U5, U47, U48, U54, U55 |
| 74HC32 | 5 | U6, U49, U50, U56, U57 |
| 74HC86 | 2 | U46, U53 |
| NE555 | 2 | U7, U8 |
| 74HC14 | 1 | U9 |
| 74LS74 | 9 | U10, U11, U12, U20, U21, U40, U41, U42, U43 |
| 74LS86 | 1 | U13 |
| CD4075 | 1 | U14 |
| 74LS04 | 2 | U15, U24 |
| 74LS161 | 5 | U16, U17, U18, U22, U23 |
| 74LS08 | 3 | U19, U25, U26 |
| 74LS32 | 1 | U27 |
| 74LS83 | 5 | U28, U29, U37, U38, U39 |
| 74LS273 | 1 | U30 |
| 74HC595 | 6 | U31 to U36 |
| 5161AS display | 2 | DS1, DS2 |

**Passives:** GL5528 LDR; BC547 (Q1); two 1N4148 diodes; pots RV301 50 k and RV311 200 k (linear); SPST toggles SW301 and SW311 (fast demo); SPDT SW331 (hold on/off); push button SW321 (AVG RESET). For resistors and capacitors, see Part 1.3 and schematic sheet 1.

### 1.3 Non-IC connections (not in the pin tables)
| Ref | Value | From | To | Sheet |
|---|---|---|---|---|
| LDR1 | GL5528 | +5V | V_LDR | 2 |
| R201 | **1 k** (calibration resistor) | V_LDR | GND | 2 |
| R202 / C201 | 10 k / 1 µF film | V_LDR to V_RC / V_RC to GND | | 2 |
| R203, R204 | 10 k | V_BUF to N_X / N_X to N_Y | | 2 |
| C202 | 10 µF **non-polar** | N_X | V_FILT (U1 pin 1) | 2 |
| C203 | 10 µF | N_Y | GND | 2 |
| R218 to R211 | 3.9k, 2.2k, 1.5k, 820, 560, 330, 220, 560 (1 %) | +5V, then VTH7 down to VTH1, then GND (in that order) | | 2 |
| R221 to R227 | 10 k | V_FILT | IP1 to IP7 (comparator IN+) | 2 |
| R231 to R237 | 1 M | Ck (output) | IPk (IN+) | 2 |
| R241 to R247 | 3.3 k | Ck | +5V | 2 |
| R301 / R302 / RV301 | 4.7 k / 2.7 k / 50 k (rheostat) | +5V to DIS_S / DIS_S to the pot / the pot to TH_S | | 3 |
| C302 / C301 + SW301 | 10 nF / 1 µF film through SW301 | TH_S | GND | 3 |
| C303 | 10 nF | CV_S | GND | 3 |
| R311 / R312 / RV311 | 10 k / 47 k / 200 k (rheostat) | +5V to DIS_A / DIS_A to the pot / the pot to TH_A | | 3 |
| C312 / C311 + SW311 | 10 nF / 1 µF film through SW311 | TH_A | GND | 3 |
| C313 | 10 nF | CV_A | GND | 3 |
| R321, C321, D321 | 10 k, 10 µF, 1N4148 | R: +5V to POR_S; C: POR_S to GND; D: anode POR_S, cathode +5V | | 3 |
| R322, C322, D322 | 10 k, 10 µF, 1N4148 | the same, on POR_A | | 3 |
| SW321 + R323 | button + 100 Ω | POR_A | GND | 3 |
| SW331, R331, Q1, R332 | SPDT, 1 k, BC547, 1 k | SW331 common to R331 to Q1 base; Q1 emitter to GND; Q1 collector = BYP_n; R332 from BYP_n to +5V. SW331 throws: +5V = OFF (bypass), GND = ON | | 3 |
| R401 to R407 † | 4.7 k to +5V | DF2, DF1, DF0, DONE, D1A, D1B, D1C | | 4 |
| R501 to R507 † | 4.7 k to +5V | P4, P5, P6, DCLK, S4, S5, S6 | | 5 |
| R601 to R607 | 330 Ω | D1_a to D1_g | DS1 a to g | 6 |
| R611 to R617 | 330 Ω | D2_a to D2_g | DS2 a to g | 6 |
| R620 | 470 Ω | WAIT (U4 pin 8) | DS1 pin 5 (DP) | 6 |

---

## Part 2: Build order and bring-up tests

Use the **fast-demo position** (SW301 and SW311 open) while testing. Every period is then 100 times shorter.

| Step | Build | Test (expected result) |
|---|---|---|
| 1 | Power rails, all decoupling caps | 5.00 V ± 0.1 V at every IC socket. Current with no chips: about 0 mA. |
| 2 | LDR, R201, RC, U1 (both halves), Sallen-Key | V_LDR rises with light. V_FILT = V_LDR (DC) and never exceeds about 3.5 V. Optional: inject a 50 Hz, 1 Vpp sine at V_LDR; V_FILT ripple should be below 1 mV. |
| 3 | Ladder R211 to R218 | Measure with a DMM: VTH1 to VTH7 = **0.28, 0.39, 0.55, 0.83, 1.23, 1.98, 3.07 V** (±2 %). |
| 4 | U2, U3 with R221 to R247 | Cover and uncover the LDR. C1 to C7 fill up like a thermometer (0 V or 5 V). Slowly move a hand near a threshold: the output must not buzz. |
| 5 | Encoder U4 to U6 | X2 X1 X0 (put temporary LEDs on them) count 0 to 7 as the light rises. |
| 6 | U9 and the reset networks | At power-on, RSTn_A to RSTn_D are low for about 0.1 s, then high. SW321 pulls only RSTn_C and RSTn_D low. |
| 7 | U7, U8 clocks | Normal mode: U7 pin 3 period 7.0 to 76 ms (pot); U8 pin 3 period 72 to 349 ms. Fast mode: 100 times shorter. |
| 8 | Display 1 decoder (U44 to U50) + DS1 | Temporarily tie D1A, D1B, D1C to 0/1 and check digits 0 to 7 against the table on sheet 6. |
| 9 | Stability block U10 to U21 | SW331 OFF: Display 1 follows the light within one tick. SW331 ON: the DP lights after any change and the new level appears after the hold (0.29 to 3.1 s in fast mode). A short flash does not change the display. |
| 10 | Display 2 decoder (U51 to U57) + DS2 | Same digit test with S6, S5, S4. |
| 11 | Feature 4 U22 to U43 | Fast mode, steady light: Display 2 climbs to the Display 1 level within one window (3 to 14 s) and then stays. Press AVG RESET: Display 2 goes to 0 and climbs again. Scope DCLK: one short pulse per 16 CLK_A periods. |

### 2.1 Calibration
* **R201 (light range).** Under the brightest light you want to show as 7, V_FILT should be just above 3.07 V. Increase R201 for dimmer places and decrease it for brighter ones.
* **RV301 (hold time).** In normal mode, put a scope on U7 pin 3. A period of **7.32 ms gives 30 s** and **73.2 ms gives 300 s** (hold = 4096 × T). Mark the two pot positions.
* **RV311 (average window).** On U8 pin 3, **73.2 ms gives 300 s** and **219.7 ms gives 900 s** (T_avg = 4096 × T). Mark the two pot positions.

### 2.2 Common faults
| Symptom | Likely cause |
|---|---|
| Display shows random segments | Floating CMOS input, or a missing 4.7 k † pull-up |
| Level never reaches 6 or 7 | Not enough light for this R201: raise R201 to make the scale more sensitive, or check the ladder order (3.9 k must be at the +5V end) |
| Digit flickers between two levels | Hysteresis resistor (1 M) missing on that comparator |
| Display 1 never updates (DP always lit) | Counter clear stuck: check that CLRQ to U15 to CNT_CLRn is low in steady light; check the RCO to ENT chain U16 to U18 |
| Display 2 stuck at 0 | DCLK never pulses: check that U23 RCO (BLK_END) goes high once per 16 CLK_A periods, and check U25 pin 3 |
| Display 2 always one level low | U27 (+8 OR gate) or U41 pin 10 (PRE) miswired |
| Everything resets randomly | Missing decoupling, or a long reset wire picking up noise; keep RSTn wires short |
| LS83 runs hot | VCC/GND swapped: the LS83 uses pins 5 and 12 |

---

## Part 3: IC-by-IC pin checklist
Tick each pin as you wire it. "Also connected to" lists the other IC pins on the same net, so you can check continuity with a meter.
"n.c." = no connection. Power and ground pins go to the rails.


### Sheet 2: analog front end and flash ADC

#### U1: LM358, Buffer + Sallen-Key

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | OUT1 | `V_FILT` | U1.2 |
| ☐ | 2 | IN1- | `V_FILT` | U1.1 |
| ☐ | 3 | IN1+ | `N_Y` | passive network (Part 1.3) |
| ☐ | 4 | GND | **GND** | rail |
| ☐ | 5 | IN2+ | `V_RC` | R202, C201 |
| ☐ | 6 | IN2- | `V_BUF` | U1.7 |
| ☐ | 7 | OUT2 | `V_BUF` | U1.6 |
| ☐ | 8 | VCC | **+5V** | rail |

#### U2: LM339, Comparators 1-4

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | OUT2 | `C2` | U4.1, U5.1 |
| ☐ | 2 | OUT1 | `C1` | U5.12 |
| ☐ | 3 | VCC | **+5V** | rail |
| ☐ | 4 | IN1- | `VTH1` | passive network (Part 1.3) |
| ☐ | 5 | IN1+ | `IP1` | passive network (Part 1.3) |
| ☐ | 6 | IN2- | `VTH2` | passive network (Part 1.3) |
| ☐ | 7 | IN2+ | `IP2` | passive network (Part 1.3) |
| ☐ | 8 | IN3- | `VTH3` | passive network (Part 1.3) |
| ☐ | 9 | IN3+ | `IP3` | passive network (Part 1.3) |
| ☐ | 10 | IN4- | `VTH4` | passive network (Part 1.3) |
| ☐ | 11 | IN4+ | `IP4` | passive network (Part 1.3) |
| ☐ | 12 | GND | **GND** | rail |
| ☐ | 13 | OUT4 | `C4` | U4.3, U10.2, U28.3 |
| ☐ | 14 | OUT3 | `C3` | U5.9 |

#### U3: LM339, Comparators 5-7

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | OUT2 | `C6` | U4.5, U6.1 |
| ☐ | 2 | OUT1 | `C5` | U5.4 |
| ☐ | 3 | VCC | **+5V** | rail |
| ☐ | 4 | IN1- | `VTH5` | passive network (Part 1.3) |
| ☐ | 5 | IN1+ | `IP5` | passive network (Part 1.3) |
| ☐ | 6 | IN2- | `VTH6` | passive network (Part 1.3) |
| ☐ | 7 | IN2+ | `IP6` | passive network (Part 1.3) |
| ☐ | 8 | IN3- | `VTH7` | U3.10 |
| ☐ | 9 | IN3+ | `IP7` | passive network (Part 1.3) |
| ☐ | 10 | IN4- | `VTH7` | U3.8 |
| ☐ | 11 | IN4+ | **GND** | rail |
| ☐ | 12 | GND | **GND** | rail |
| ☐ | 13 | OUT4 | n.c. |  |
| ☐ | 14 | OUT3 | `C7` | U6.4 |


### Sheet 3: encoder, clocks and reset

#### U4: 74HC04, Encoder NOT + DP + bypass

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `C2` | U2.1, U5.1 |
| ☐ | 2 | 1Y | `nC2` | U5.13 |
| ☐ | 3 | 2A | `C4` | U2.13, U10.2, U28.3 |
| ☐ | 4 | 2Y | `nC4` | U5.2, U5.10 |
| ☐ | 5 | 3A | `C6` | U3.1, U6.1 |
| ☐ | 6 | 3Y | `nC6` | U5.5 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 4Y | `WAIT` | DS1.5 |
| ☐ | 9 | 4A | `EN` | U14.10, U19.2 |
| ☐ | 10 | 5Y | `BYPASS` | U14.12 |
| ☐ | 11 | 5A | `BYP_n` | passive network (Part 1.3) |
| ☐ | 12 | 6Y | n.c. |  |
| ☐ | 13 | 6A | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U5: 74HC08, Encoder AND

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `C2` | U2.1, U4.1 |
| ☐ | 2 | 1B | `nC4` | U4.4, U5.10 |
| ☐ | 3 | 1Y | `T1` | U6.2 |
| ☐ | 4 | 2A | `C5` | U3.2 |
| ☐ | 5 | 2B | `nC6` | U4.6 |
| ☐ | 6 | 2Y | `T2` | U6.5 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `T3` | U6.9 |
| ☐ | 9 | 3A | `C3` | U2.14 |
| ☐ | 10 | 3B | `nC4` | U4.4, U5.2 |
| ☐ | 11 | 4Y | `T4` | U6.10 |
| ☐ | 12 | 4A | `C1` | U2.2 |
| ☐ | 13 | 4B | `nC2` | U4.2 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U6: 74HC32, Encoder OR

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `C6` | U3.1, U4.5 |
| ☐ | 2 | 1B | `T1` | U5.3 |
| ☐ | 3 | 1Y | `X1` | U10.12, U28.8 |
| ☐ | 4 | 2A | `C7` | U3.14 |
| ☐ | 5 | 2B | `T2` | U5.6 |
| ☐ | 6 | 2Y | `O1` | U6.12 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `O2` | U6.13 |
| ☐ | 9 | 3A | `T3` | U5.8 |
| ☐ | 10 | 3B | `T4` | U5.11 |
| ☐ | 11 | 4Y | `X0` | U11.2, U28.10 |
| ☐ | 12 | 4A | `O1` | U6.6 |
| ☐ | 13 | 4B | `O2` | U6.8 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U7: NE555, Stability clock

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | GND | **GND** | rail |
| ☐ | 2 | TRIG | `TH_S` | U7.6 |
| ☐ | 3 | OUT | `CLK_S` | U10.3, U10.11, U11.3, U11.11, U12.3, U12.11 +4 more |
| ☐ | 4 | /RESET | **+5V** | rail |
| ☐ | 5 | CTRL | `CV_S` | passive network (Part 1.3) |
| ☐ | 6 | THR | `TH_S` | U7.2 |
| ☐ | 7 | DIS | `DIS_S` | passive network (Part 1.3) |
| ☐ | 8 | VCC | **+5V** | rail |

#### U8: NE555, Averaging clock

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | GND | **GND** | rail |
| ☐ | 2 | TRIG | `TH_A` | U8.6 |
| ☐ | 3 | OUT | `CLK_555A` | U22.2 |
| ☐ | 4 | /RESET | **+5V** | rail |
| ☐ | 5 | CTRL | `CV_A` | passive network (Part 1.3) |
| ☐ | 6 | THR | `TH_A` | U8.2 |
| ☐ | 7 | DIS | `DIS_A` | passive network (Part 1.3) |
| ☐ | 8 | VCC | **+5V** | rail |

#### U9: 74HC14, Reset buffers (Schmitt)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `POR_S` | passive network (Part 1.3) |
| ☐ | 2 | 1Y | `RST_S` | U9.3, U9.5, U14.4 |
| ☐ | 3 | 2A | `RST_S` | U9.2, U9.5, U14.4 |
| ☐ | 4 | 2Y | `RSTn_A` | U10.1, U10.13, U11.1, U11.13 |
| ☐ | 5 | 3A | `RST_S` | U9.2, U9.3, U14.4 |
| ☐ | 6 | 3Y | `RSTn_B` | U12.1, U12.13, U20.1, U20.13, U21.1 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 4Y | `RST_A` | U9.11, U9.13 |
| ☐ | 9 | 4A | `POR_A` | passive network (Part 1.3) |
| ☐ | 10 | 5Y | `RSTn_C` | U30.1, U40.1, U40.13, U41.1, U41.10 |
| ☐ | 11 | 5A | `RST_A` | U9.8, U9.13 |
| ☐ | 12 | 6Y | `RSTn_D` | U22.1, U23.1, U31.10, U32.10, U33.10, U34.10 +5 more |
| ☐ | 13 | 6A | `RST_A` | U9.8, U9.11 |
| ☐ | 14 | VCC | **+5V** | rail |


### Sheet 4: Feature 3 stability hold

#### U10: 74LS74, Sample reg XS2, XS1

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_A` | U9.4, U10.13, U11.1, U11.13 |
| ☐ | 2 | 1D | `X2` (same wire as `C4`) | U2.13, U4.3, U28.3 |
| ☐ | 3 | 1CLK | `CLK_S` | U7.3, U10.11, U11.3, U11.11, U12.3, U12.11 +4 more |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `XS2` | U11.12, U13.1, U20.2 |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | `XS1` | U12.2, U13.4, U20.12 |
| ☐ | 10 | /2PRE | **+5V** | rail |
| ☐ | 11 | 2CLK | `CLK_S` | U7.3, U10.3, U11.3, U11.11, U12.3, U12.11 +4 more |
| ☐ | 12 | 2D | `X1` | U6.3, U28.8 |
| ☐ | 13 | /2CLR | `RSTn_A` | U9.4, U10.1, U11.1, U11.13 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U11: 74LS74, XS0 + previous XP2

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_A` | U9.4, U10.1, U10.13, U11.13 |
| ☐ | 2 | 1D | `X0` | U6.11, U28.10 |
| ☐ | 3 | 1CLK | `CLK_S` | U7.3, U10.3, U10.11, U11.11, U12.3, U12.11 +4 more |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `XS0` | U12.12, U13.9, U21.2 |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | `XP2` | U13.2 |
| ☐ | 10 | /2PRE | **+5V** | rail |
| ☐ | 11 | 2CLK | `CLK_S` | U7.3, U10.3, U10.11, U11.3, U12.3, U12.11 +4 more |
| ☐ | 12 | 2D | `XS2` | U10.5, U13.1, U20.2 |
| ☐ | 13 | /2CLR | `RSTn_A` | U9.4, U10.1, U10.13, U11.1 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U12: 74LS74, Previous reg XP1, XP0

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_B` | U9.6, U12.13, U20.1, U20.13, U21.1 |
| ☐ | 2 | 1D | `XS1` | U10.9, U13.4, U20.12 |
| ☐ | 3 | 1CLK | `CLK_S` | U7.3, U10.3, U10.11, U11.3, U11.11, U12.11 +4 more |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `XP1` | U13.5 |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | `XP0` | U13.10 |
| ☐ | 10 | /2PRE | **+5V** | rail |
| ☐ | 11 | 2CLK | `CLK_S` | U7.3, U10.3, U10.11, U11.3, U11.11, U12.3 +4 more |
| ☐ | 12 | 2D | `XS0` | U11.5, U13.9, U21.2 |
| ☐ | 13 | /2CLR | `RSTn_B` | U9.6, U12.1, U20.1, U20.13, U21.1 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U13: 74LS86, Change detector XOR

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `XS2` | U10.5, U11.12, U20.2 |
| ☐ | 2 | 1B | `XP2` | U11.9 |
| ☐ | 3 | 1Y | `DF2` † | U14.1 |
| ☐ | 4 | 2A | `XS1` | U10.9, U12.2, U20.12 |
| ☐ | 5 | 2B | `XP1` | U12.5 |
| ☐ | 6 | 2Y | `DF1` † | U14.2 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `DF0` † | U14.8 |
| ☐ | 9 | 3A | `XS0` | U11.5, U12.12, U21.2 |
| ☐ | 10 | 3B | `XP0` | U12.9 |
| ☐ | 11 | 4Y | n.c. |  |
| ☐ | 12 | 4A | **GND** | rail |
| ☐ | 13 | 4B | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U14: CD4075, DIFF / counter clear / EN

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | A | `DF2` † | U13.3 |
| ☐ | 2 | B | `DF1` † | U13.6 |
| ☐ | 3 | D | `DIFF` | U14.9 |
| ☐ | 4 | E | `RST_S` | U9.2, U9.3, U9.5 |
| ☐ | 5 | F | **GND** | rail |
| ☐ | 6 | K out | `CLRQ` | U15.1 |
| ☐ | 7 | VSS | **GND** | rail |
| ☐ | 8 | C | `DF0` † | U13.8 |
| ☐ | 9 | J out | `DIFF` | U14.3 |
| ☐ | 10 | L out | `EN` | U4.9, U19.2 |
| ☐ | 11 | I | **GND** | rail |
| ☐ | 12 | H | `BYPASS` | U4.10 |
| ☐ | 13 | G | `DONE` † | U15.5, U18.15 |
| ☐ | 14 | VDD | **+5V** | rail |

#### U15: 74LS04, Stability NOT

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `CLRQ` | U14.6 |
| ☐ | 2 | 1Y | `CNT_CLRn` | U16.1, U17.1, U18.1 |
| ☐ | 3 | 2A | `CLK_S` | U7.3, U10.3, U10.11, U11.3, U11.11, U12.3 +4 more |
| ☐ | 4 | 2Y | `CLK_Sn` | U19.1 |
| ☐ | 5 | 3A | `DONE` † | U14.13, U18.15 |
| ☐ | 6 | 3Y | `DONE_n` | U16.7, U17.7, U18.7 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 4Y | n.c. |  |
| ☐ | 9 | 4A | **GND** | rail |
| ☐ | 10 | 5Y | n.c. |  |
| ☐ | 11 | 5A | **GND** | rail |
| ☐ | 12 | 6Y | n.c. |  |
| ☐ | 13 | 6A | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U16: 74LS161, Hold counter bits 0-3

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /CLR | `CNT_CLRn` | U15.2, U17.1, U18.1 |
| ☐ | 2 | CLK | `CLK_S` | U7.3, U10.3, U10.11, U11.3, U11.11, U12.3 +4 more |
| ☐ | 3 | A | **GND** | rail |
| ☐ | 4 | B | **GND** | rail |
| ☐ | 5 | C | **GND** | rail |
| ☐ | 6 | D | **GND** | rail |
| ☐ | 7 | ENP | `DONE_n` | U15.6, U17.7, U18.7 |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | /LOAD | **+5V** | rail |
| ☐ | 10 | ENT | **+5V** | rail |
| ☐ | 11 | QD | n.c. |  |
| ☐ | 12 | QC | n.c. |  |
| ☐ | 13 | QB | n.c. |  |
| ☐ | 14 | QA | n.c. |  |
| ☐ | 15 | RCO | `RCO_1` | U17.10 |
| ☐ | 16 | VCC | **+5V** | rail |

#### U17: 74LS161, Hold counter bits 4-7

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /CLR | `CNT_CLRn` | U15.2, U16.1, U18.1 |
| ☐ | 2 | CLK | `CLK_S` | U7.3, U10.3, U10.11, U11.3, U11.11, U12.3 +4 more |
| ☐ | 3 | A | **GND** | rail |
| ☐ | 4 | B | **GND** | rail |
| ☐ | 5 | C | **GND** | rail |
| ☐ | 6 | D | **GND** | rail |
| ☐ | 7 | ENP | `DONE_n` | U15.6, U16.7, U18.7 |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | /LOAD | **+5V** | rail |
| ☐ | 10 | ENT | `RCO_1` | U16.15 |
| ☐ | 11 | QD | n.c. |  |
| ☐ | 12 | QC | n.c. |  |
| ☐ | 13 | QB | n.c. |  |
| ☐ | 14 | QA | n.c. |  |
| ☐ | 15 | RCO | `RCO_2` | U18.10 |
| ☐ | 16 | VCC | **+5V** | rail |

#### U18: 74LS161, Hold counter bits 8-11

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /CLR | `CNT_CLRn` | U15.2, U16.1, U17.1 |
| ☐ | 2 | CLK | `CLK_S` | U7.3, U10.3, U10.11, U11.3, U11.11, U12.3 +4 more |
| ☐ | 3 | A | **GND** | rail |
| ☐ | 4 | B | **GND** | rail |
| ☐ | 5 | C | **GND** | rail |
| ☐ | 6 | D | **GND** | rail |
| ☐ | 7 | ENP | `DONE_n` | U15.6, U16.7, U17.7 |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | /LOAD | **+5V** | rail |
| ☐ | 10 | ENT | `RCO_2` | U17.15 |
| ☐ | 11 | QD | n.c. |  |
| ☐ | 12 | QC | n.c. |  |
| ☐ | 13 | QB | n.c. |  |
| ☐ | 14 | QA | n.c. |  |
| ☐ | 15 | RCO | `DONE` † | U14.13, U15.5 |
| ☐ | 16 | VCC | **+5V** | rail |

#### U19: 74LS08, Display-load clock gate

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `CLK_Sn` | U15.4 |
| ☐ | 2 | 1B | `EN` | U4.9, U14.10 |
| ☐ | 3 | 1Y | `CLK_DISP` | U20.3, U20.11, U21.3 |
| ☐ | 4 | 2A | **GND** | rail |
| ☐ | 5 | 2B | **GND** | rail |
| ☐ | 6 | 2Y | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | n.c. |  |
| ☐ | 9 | 3A | **GND** | rail |
| ☐ | 10 | 3B | **GND** | rail |
| ☐ | 11 | 4Y | n.c. |  |
| ☐ | 12 | 4A | **GND** | rail |
| ☐ | 13 | 4B | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U20: 74LS74, Display 1 reg D1A, D1B

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_B` | U9.6, U12.1, U12.13, U20.13, U21.1 |
| ☐ | 2 | 1D | `XS2` | U10.5, U11.12, U13.1 |
| ☐ | 3 | 1CLK | `CLK_DISP` | U19.3, U20.11, U21.3 |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `D1A` † | U44.1, U46.1, U46.9, U47.4, U48.4, U49.4 |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | `D1B` † | U44.3, U46.4, U46.10, U47.5, U48.1, U48.12 +1 more |
| ☐ | 10 | /2PRE | **+5V** | rail |
| ☐ | 11 | 2CLK | `CLK_DISP` | U19.3, U20.3, U21.3 |
| ☐ | 12 | 2D | `XS1` | U10.9, U12.2, U13.4 |
| ☐ | 13 | /2CLR | `RSTn_B` | U9.6, U12.1, U12.13, U20.1, U21.1 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U21: 74LS74, Display 1 reg D1C

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_B` | U9.6, U12.1, U12.13, U20.1, U20.13 |
| ☐ | 2 | 1D | `XS0` | U11.5, U12.12, U13.9 |
| ☐ | 3 | 1CLK | `CLK_DISP` | U19.3, U20.3, U20.11 |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `D1C` † | U44.5, U46.2, U46.5, U47.10, U48.2, U49.10 |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | n.c. |  |
| ☐ | 10 | /2PRE | **+5V** | rail |
| ☐ | 11 | 2CLK | **GND** | rail |
| ☐ | 12 | 2D | **GND** | rail |
| ☐ | 13 | /2CLR | **+5V** | rail |
| ☐ | 14 | VCC | **+5V** | rail |


### Sheet 5: Feature 4 cascaded CIC average

#### U22: 74LS161, Prescaler /16

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /CLR | `RSTn_D` | U9.12, U23.1, U31.10, U32.10, U33.10, U34.10 +5 more |
| ☐ | 2 | CLK | `CLK_555A` | U8.3 |
| ☐ | 3 | A | **GND** | rail |
| ☐ | 4 | B | **GND** | rail |
| ☐ | 5 | C | **GND** | rail |
| ☐ | 6 | D | **GND** | rail |
| ☐ | 7 | ENP | **+5V** | rail |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | /LOAD | **+5V** | rail |
| ☐ | 10 | ENT | **+5V** | rail |
| ☐ | 11 | QD | `CLK_A` | U23.2, U24.1, U30.11 |
| ☐ | 12 | QC | n.c. |  |
| ☐ | 13 | QB | n.c. |  |
| ☐ | 14 | QA | n.c. |  |
| ☐ | 15 | RCO | n.c. |  |
| ☐ | 16 | VCC | **+5V** | rail |

#### U23: 74LS161, Block counter /16

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /CLR | `RSTn_D` | U9.12, U22.1, U31.10, U32.10, U33.10, U34.10 +5 more |
| ☐ | 2 | CLK | `CLK_A` | U22.11, U24.1, U30.11 |
| ☐ | 3 | A | **GND** | rail |
| ☐ | 4 | B | **GND** | rail |
| ☐ | 5 | C | **GND** | rail |
| ☐ | 6 | D | **GND** | rail |
| ☐ | 7 | ENP | **+5V** | rail |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | /LOAD | **+5V** | rail |
| ☐ | 10 | ENT | **+5V** | rail |
| ☐ | 11 | QD | n.c. |  |
| ☐ | 12 | QC | n.c. |  |
| ☐ | 13 | QB | n.c. |  |
| ☐ | 14 | QA | n.c. |  |
| ☐ | 15 | RCO | `BLK_END` | U24.3, U25.1, U27.2 |
| ☐ | 16 | VCC | **+5V** | rail |

#### U24: 74LS04, CIC NOT

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `CLK_A` | U22.11, U23.2, U30.11 |
| ☐ | 2 | 1Y | `CLK_An` | U25.2 |
| ☐ | 3 | 2A | `BLK_END` | U23.15, U25.1, U27.2 |
| ☐ | 4 | 2Y | `BLK_ENDn` | U25.5, U25.10, U25.13, U26.2, U26.5, U26.10 |
| ☐ | 5 | 3A | `XO2` | U32.9 |
| ☐ | 6 | 3Y | `XO2n` | U37.4 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 4Y | `XO1n` | U37.7 |
| ☐ | 9 | 4A | `XO1` | U34.9 |
| ☐ | 10 | 5Y | `XO0n` | U37.11 |
| ☐ | 11 | 5A | `XO0` | U36.9 |
| ☐ | 12 | 6Y | n.c. |  |
| ☐ | 13 | 6A | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U25: 74LS08, DCLK + dump gating

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `BLK_END` | U23.15, U24.3, U27.2 |
| ☐ | 2 | 1B | `CLK_An` | U24.2 |
| ☐ | 3 | 1Y | `DCLK` † | U31.11, U31.12, U32.11, U32.12, U33.11, U33.12 +13 more |
| ☐ | 4 | 2A | `P0` | U28.9 |
| ☐ | 5 | 2B | `BLK_ENDn` | U24.4, U25.10, U25.13, U26.2, U26.5, U26.10 |
| ☐ | 6 | 2Y | `G0` | U30.3 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `G1` | U30.4 |
| ☐ | 9 | 3A | `P1` | U28.6 |
| ☐ | 10 | 3B | `BLK_ENDn` | U24.4, U25.5, U25.13, U26.2, U26.5, U26.10 |
| ☐ | 11 | 4Y | `G2` | U30.7 |
| ☐ | 12 | 4A | `P2` | U28.2 |
| ☐ | 13 | 4B | `BLK_ENDn` | U24.4, U25.5, U25.10, U26.2, U26.5, U26.10 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U26: 74LS08, Dump gating

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `P4` † | U29.9, U35.14, U37.10 |
| ☐ | 2 | 1B | `BLK_ENDn` | U24.4, U25.5, U25.10, U25.13, U26.5, U26.10 |
| ☐ | 3 | 1Y | `G4` | U30.13 |
| ☐ | 4 | 2A | `P5` † | U29.6, U33.14, U37.8 |
| ☐ | 5 | 2B | `BLK_ENDn` | U24.4, U25.5, U25.10, U25.13, U26.2, U26.10 |
| ☐ | 6 | 2Y | `G5` | U30.14 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `G6` | U30.17 |
| ☐ | 9 | 3A | `P6` † | U29.2, U31.14, U37.3 |
| ☐ | 10 | 3B | `BLK_ENDn` | U24.4, U25.5, U25.10, U25.13, U26.2, U26.5 |
| ☐ | 11 | 4Y | n.c. |  |
| ☐ | 12 | 4A | **GND** | rail |
| ☐ | 13 | 4B | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U27: 74LS32, +8 preload (bit 3)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `P3` | U28.15 |
| ☐ | 2 | 1B | `BLK_END` | U23.15, U24.3, U25.1 |
| ☐ | 3 | 1Y | `G3` | U30.8 |
| ☐ | 4 | 2A | **GND** | rail |
| ☐ | 5 | 2B | **GND** | rail |
| ☐ | 6 | 2Y | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | n.c. |  |
| ☐ | 9 | 3A | **GND** | rail |
| ☐ | 10 | 3B | **GND** | rail |
| ☐ | 11 | 4Y | n.c. |  |
| ☐ | 12 | 4A | **GND** | rail |
| ☐ | 13 | 4B | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U28: 74LS83, Block adder low

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | A4 | **GND** | rail |
| ☐ | 2 | S3 | `P2` | U25.12 |
| ☐ | 3 | A3 | `X2` (same wire as `C4`) | U2.13, U4.3, U10.2 |
| ☐ | 4 | B3 | `F2` | U30.6 |
| ☐ | 5 | VCC | **+5V** | rail |
| ☐ | 6 | S2 | `P1` | U25.9 |
| ☐ | 7 | B2 | `F1` | U30.5 |
| ☐ | 8 | A2 | `X1` | U6.3, U10.12 |
| ☐ | 9 | S1 | `P0` | U25.4 |
| ☐ | 10 | A1 | `X0` | U6.11, U11.2 |
| ☐ | 11 | B1 | `F0` | U30.2 |
| ☐ | 12 | GND | **GND** | rail |
| ☐ | 13 | C0 | **GND** | rail |
| ☐ | 14 | C4 | `CY4` | U29.13 |
| ☐ | 15 | S4 | `P3` | U27.1 |
| ☐ | 16 | B4 | `F3` | U30.9 |

#### U29: 74LS83, Block adder high

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | A4 | **GND** | rail |
| ☐ | 2 | S3 | `P6` † | U26.9, U31.14, U37.3 |
| ☐ | 3 | A3 | **GND** | rail |
| ☐ | 4 | B3 | `F6` | U30.16 |
| ☐ | 5 | VCC | **+5V** | rail |
| ☐ | 6 | S2 | `P5` † | U26.4, U33.14, U37.8 |
| ☐ | 7 | B2 | `F5` | U30.15 |
| ☐ | 8 | A2 | **GND** | rail |
| ☐ | 9 | S1 | `P4` † | U26.1, U35.14, U37.10 |
| ☐ | 10 | A1 | **GND** | rail |
| ☐ | 11 | B1 | `F4` | U30.12 |
| ☐ | 12 | GND | **GND** | rail |
| ☐ | 13 | C0 | `CY4` | U28.14 |
| ☐ | 14 | C4 | n.c. |  |
| ☐ | 15 | S4 | n.c. |  |
| ☐ | 16 | B4 | **GND** | rail |

#### U30: 74LS273, Block accumulator F6..F0

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /CLR | `RSTn_C` | U9.10, U40.1, U40.13, U41.1, U41.10 |
| ☐ | 2 | 1Q | `F0` | U28.11 |
| ☐ | 3 | 1D | `G0` | U25.6 |
| ☐ | 4 | 2D | `G1` | U25.8 |
| ☐ | 5 | 2Q | `F1` | U28.7 |
| ☐ | 6 | 3Q | `F2` | U28.4 |
| ☐ | 7 | 3D | `G2` | U25.11 |
| ☐ | 8 | 4D | `G3` | U27.3 |
| ☐ | 9 | 4Q | `F3` | U28.16 |
| ☐ | 10 | GND | **GND** | rail |
| ☐ | 11 | CLK | `CLK_A` | U22.11, U23.2, U24.1 |
| ☐ | 12 | 5Q | `F4` | U29.11 |
| ☐ | 13 | 5D | `G4` | U26.3 |
| ☐ | 14 | 6D | `G5` | U26.6 |
| ☐ | 15 | 6Q | `F5` | U29.7 |
| ☐ | 16 | 7Q | `F6` | U29.4 |
| ☐ | 17 | 7D | `G6` | U26.8 |
| ☐ | 18 | 8D | **GND** | rail |
| ☐ | 19 | 8Q | n.c. |  |
| ☐ | 20 | VCC | **+5V** | rail |

#### U31: 74HC595, Delay line bit 2, stages 1-8

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | QB | n.c. |  |
| ☐ | 2 | QC | n.c. |  |
| ☐ | 3 | QD | n.c. |  |
| ☐ | 4 | QE | n.c. |  |
| ☐ | 5 | QF | n.c. |  |
| ☐ | 6 | QG | n.c. |  |
| ☐ | 7 | QH | n.c. |  |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | QH' | `XD2` | U32.14 |
| ☐ | 10 | /SRCLR | `RSTn_D` | U9.12, U22.1, U23.1, U32.10, U33.10, U34.10 +5 more |
| ☐ | 11 | SRCLK | `DCLK` † | U25.3, U31.12, U32.11, U32.12, U33.11, U33.12 +13 more |
| ☐ | 12 | RCLK | `DCLK` † | U25.3, U31.11, U32.11, U32.12, U33.11, U33.12 +13 more |
| ☐ | 13 | /OE | **+5V** | rail |
| ☐ | 14 | SER | `P6` † | U26.9, U29.2, U37.3 |
| ☐ | 15 | QA | n.c. |  |
| ☐ | 16 | VCC | **+5V** | rail |

#### U32: 74HC595, Delay line bit 2, stages 9-16

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | QB | n.c. |  |
| ☐ | 2 | QC | n.c. |  |
| ☐ | 3 | QD | n.c. |  |
| ☐ | 4 | QE | n.c. |  |
| ☐ | 5 | QF | n.c. |  |
| ☐ | 6 | QG | n.c. |  |
| ☐ | 7 | QH | n.c. |  |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | QH' | `XO2` | U24.5 |
| ☐ | 10 | /SRCLR | `RSTn_D` | U9.12, U22.1, U23.1, U31.10, U33.10, U34.10 +5 more |
| ☐ | 11 | SRCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.12, U33.11, U33.12 +13 more |
| ☐ | 12 | RCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U33.11, U33.12 +13 more |
| ☐ | 13 | /OE | **+5V** | rail |
| ☐ | 14 | SER | `XD2` | U31.9 |
| ☐ | 15 | QA | n.c. |  |
| ☐ | 16 | VCC | **+5V** | rail |

#### U33: 74HC595, Delay line bit 1, stages 1-8

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | QB | n.c. |  |
| ☐ | 2 | QC | n.c. |  |
| ☐ | 3 | QD | n.c. |  |
| ☐ | 4 | QE | n.c. |  |
| ☐ | 5 | QF | n.c. |  |
| ☐ | 6 | QG | n.c. |  |
| ☐ | 7 | QH | n.c. |  |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | QH' | `XD1` | U34.14 |
| ☐ | 10 | /SRCLR | `RSTn_D` | U9.12, U22.1, U23.1, U31.10, U32.10, U34.10 +5 more |
| ☐ | 11 | SRCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.12 +13 more |
| ☐ | 12 | RCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 13 | /OE | **+5V** | rail |
| ☐ | 14 | SER | `P5` † | U26.4, U29.6, U37.8 |
| ☐ | 15 | QA | n.c. |  |
| ☐ | 16 | VCC | **+5V** | rail |

#### U34: 74HC595, Delay line bit 1, stages 9-16

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | QB | n.c. |  |
| ☐ | 2 | QC | n.c. |  |
| ☐ | 3 | QD | n.c. |  |
| ☐ | 4 | QE | n.c. |  |
| ☐ | 5 | QF | n.c. |  |
| ☐ | 6 | QG | n.c. |  |
| ☐ | 7 | QH | n.c. |  |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | QH' | `XO1` | U24.9 |
| ☐ | 10 | /SRCLR | `RSTn_D` | U9.12, U22.1, U23.1, U31.10, U32.10, U33.10 +5 more |
| ☐ | 11 | SRCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 12 | RCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 13 | /OE | **+5V** | rail |
| ☐ | 14 | SER | `XD1` | U33.9 |
| ☐ | 15 | QA | n.c. |  |
| ☐ | 16 | VCC | **+5V** | rail |

#### U35: 74HC595, Delay line bit 0, stages 1-8

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | QB | n.c. |  |
| ☐ | 2 | QC | n.c. |  |
| ☐ | 3 | QD | n.c. |  |
| ☐ | 4 | QE | n.c. |  |
| ☐ | 5 | QF | n.c. |  |
| ☐ | 6 | QG | n.c. |  |
| ☐ | 7 | QH | n.c. |  |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | QH' | `XD0` | U36.14 |
| ☐ | 10 | /SRCLR | `RSTn_D` | U9.12, U22.1, U23.1, U31.10, U32.10, U33.10 +5 more |
| ☐ | 11 | SRCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 12 | RCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 13 | /OE | **+5V** | rail |
| ☐ | 14 | SER | `P4` † | U26.1, U29.9, U37.10 |
| ☐ | 15 | QA | n.c. |  |
| ☐ | 16 | VCC | **+5V** | rail |

#### U36: 74HC595, Delay line bit 0, stages 9-16

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | QB | n.c. |  |
| ☐ | 2 | QC | n.c. |  |
| ☐ | 3 | QD | n.c. |  |
| ☐ | 4 | QE | n.c. |  |
| ☐ | 5 | QF | n.c. |  |
| ☐ | 6 | QG | n.c. |  |
| ☐ | 7 | QH | n.c. |  |
| ☐ | 8 | GND | **GND** | rail |
| ☐ | 9 | QH' | `XO0` | U24.11 |
| ☐ | 10 | /SRCLR | `RSTn_D` | U9.12, U22.1, U23.1, U31.10, U32.10, U33.10 +5 more |
| ☐ | 11 | SRCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 12 | RCLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 13 | /OE | **+5V** | rail |
| ☐ | 14 | SER | `XD0` | U35.9 |
| ☐ | 15 | QA | n.c. |  |
| ☐ | 16 | VCC | **+5V** | rail |

#### U37: 74LS83, Subtract Xnew - Xold

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | A4 | **GND** | rail |
| ☐ | 2 | S3 | `DD2` | U38.4 |
| ☐ | 3 | A3 | `P6` † | U26.9, U29.2, U31.14 |
| ☐ | 4 | B3 | `XO2n` | U24.6 |
| ☐ | 5 | VCC | **+5V** | rail |
| ☐ | 6 | S2 | `DD1` | U38.7 |
| ☐ | 7 | B2 | `XO1n` | U24.8 |
| ☐ | 8 | A2 | `P5` † | U26.4, U29.6, U33.14 |
| ☐ | 9 | S1 | `DD0` | U38.11 |
| ☐ | 10 | A1 | `P4` † | U26.1, U29.9, U35.14 |
| ☐ | 11 | B1 | `XO0n` | U24.10 |
| ☐ | 12 | GND | **GND** | rail |
| ☐ | 13 | C0 | **+5V** | rail |
| ☐ | 14 | C4 | n.c. |  |
| ☐ | 15 | S4 | `DD3` | U38.16, U39.11, U39.7, U39.4, U39.16 |
| ☐ | 16 | B4 | **+5V** | rail |

#### U38: 74LS83, Running sum low

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | A4 | `S3` | U41.9 |
| ☐ | 2 | S3 | `N2` | U41.2 |
| ☐ | 3 | A3 | `S2` | U41.5 |
| ☐ | 4 | B3 | `DD2` | U37.2 |
| ☐ | 5 | VCC | **+5V** | rail |
| ☐ | 6 | S2 | `N1` | U40.12 |
| ☐ | 7 | B2 | `DD1` | U37.6 |
| ☐ | 8 | A2 | `S1` | U40.9 |
| ☐ | 9 | S1 | `N0` | U40.2 |
| ☐ | 10 | A1 | `S0` | U40.5 |
| ☐ | 11 | B1 | `DD0` | U37.9 |
| ☐ | 12 | GND | **GND** | rail |
| ☐ | 13 | C0 | **GND** | rail |
| ☐ | 14 | C4 | `CYR` | U39.13 |
| ☐ | 15 | S4 | `N3` | U41.12 |
| ☐ | 16 | B4 | `DD3` | U37.15, U39.11, U39.7, U39.4, U39.16 |

#### U39: 74LS83, Running sum high

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | A4 | **GND** | rail |
| ☐ | 2 | S3 | `N6` | U43.2 |
| ☐ | 3 | A3 | `S6` † | U43.5, U51.1, U53.1, U53.9, U54.4, U55.4 +1 more |
| ☐ | 4 | B3 | `DD3` | U37.15, U38.16, U39.11, U39.7, U39.16 |
| ☐ | 5 | VCC | **+5V** | rail |
| ☐ | 6 | S2 | `N5` | U42.12 |
| ☐ | 7 | B2 | `DD3` | U37.15, U38.16, U39.11, U39.4, U39.16 |
| ☐ | 8 | A2 | `S5` † | U42.9, U51.3, U53.4, U53.10, U54.5, U55.1 +2 more |
| ☐ | 9 | S1 | `N4` | U42.2 |
| ☐ | 10 | A1 | `S4` † | U42.5, U51.5, U53.2, U53.5, U54.10, U55.2 +1 more |
| ☐ | 11 | B1 | `DD3` | U37.15, U38.16, U39.7, U39.4, U39.16 |
| ☐ | 12 | GND | **GND** | rail |
| ☐ | 13 | C0 | `CYR` | U38.14 |
| ☐ | 14 | C4 | n.c. |  |
| ☐ | 15 | S4 | n.c. |  |
| ☐ | 16 | B4 | `DD3` | U37.15, U38.16, U39.11, U39.7, U39.4 |

#### U40: 74LS74, Running reg S0, S1

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_C` | U9.10, U30.1, U40.13, U41.1, U41.10 |
| ☐ | 2 | 1D | `N0` | U38.9 |
| ☐ | 3 | 1CLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `S0` | U38.10 |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | `S1` | U38.8 |
| ☐ | 10 | /2PRE | **+5V** | rail |
| ☐ | 11 | 2CLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 12 | 2D | `N1` | U38.6 |
| ☐ | 13 | /2CLR | `RSTn_C` | U9.10, U30.1, U40.1, U41.1, U41.10 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U41: 74LS74, Running reg S2, S3 (+8)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_C` | U9.10, U30.1, U40.1, U40.13, U41.10 |
| ☐ | 2 | 1D | `N2` | U38.2 |
| ☐ | 3 | 1CLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `S2` | U38.3 |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | `S3` | U38.1 |
| ☐ | 10 | /2PRE | `RSTn_C` | U9.10, U30.1, U40.1, U40.13, U41.1 |
| ☐ | 11 | 2CLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 12 | 2D | `N3` | U38.15 |
| ☐ | 13 | /2CLR | **+5V** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U42: 74LS74, Running reg S4, S5

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_D` | U9.12, U22.1, U23.1, U31.10, U32.10, U33.10 +5 more |
| ☐ | 2 | 1D | `N4` | U39.9 |
| ☐ | 3 | 1CLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `S4` † | U39.10, U51.5, U53.2, U53.5, U54.10, U55.2 +1 more |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | `S5` † | U39.8, U51.3, U53.4, U53.10, U54.5, U55.1 +2 more |
| ☐ | 10 | /2PRE | **+5V** | rail |
| ☐ | 11 | 2CLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 12 | 2D | `N5` | U39.6 |
| ☐ | 13 | /2CLR | `RSTn_D` | U9.12, U22.1, U23.1, U31.10, U32.10, U33.10 +5 more |
| ☐ | 14 | VCC | **+5V** | rail |

#### U43: 74LS74, Running reg S6

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | /1CLR | `RSTn_D` | U9.12, U22.1, U23.1, U31.10, U32.10, U33.10 +5 more |
| ☐ | 2 | 1D | `N6` | U39.2 |
| ☐ | 3 | 1CLK | `DCLK` † | U25.3, U31.11, U31.12, U32.11, U32.12, U33.11 +13 more |
| ☐ | 4 | /1PRE | **+5V** | rail |
| ☐ | 5 | 1Q | `S6` † | U39.3, U51.1, U53.1, U53.9, U54.4, U55.4 +1 more |
| ☐ | 6 | /1Q | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | /2Q | n.c. |  |
| ☐ | 9 | 2Q | n.c. |  |
| ☐ | 10 | /2PRE | **+5V** | rail |
| ☐ | 11 | 2CLK | **GND** | rail |
| ☐ | 12 | 2D | **GND** | rail |
| ☐ | 13 | /2CLR | **+5V** | rail |
| ☐ | 14 | VCC | **+5V** | rail |


### Sheet 6: 7-segment decoders and displays

#### U44: 74HC04, D1 NOT (1)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D1A` † | U20.5, U46.1, U46.9, U47.4, U48.4, U49.4 |
| ☐ | 2 | 1Y | `D1_nA` | U49.1, U50.1 |
| ☐ | 3 | 2A | `D1B` † | U20.9, U46.4, U46.10, U47.5, U48.1, U48.12 +1 more |
| ☐ | 4 | 2Y | `D1_nB` | U47.1, U47.12, U49.5 |
| ☐ | 5 | 3A | `D1C` † | U21.5, U46.2, U46.5, U47.10, U48.2, U49.10 |
| ☐ | 6 | 3Y | `D1_nC` | U47.13, U48.9, U48.13 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 4Y | `D1_BxCn` | U49.2 |
| ☐ | 9 | 4A | `D1_BxC` | U46.6 |
| ☐ | 10 | 5Y | `D1_a` | DS1.7 |
| ☐ | 11 | 5A | `D1_P` | U47.3, U49.12 |
| ☐ | 12 | 6Y | `D1_d` | DS1.2 |
| ☐ | 13 | 6A | `D1_Q` | U49.11 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U45: 74HC04, D1 NOT (2)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D1_BC` | U48.3 |
| ☐ | 2 | 1Y | `D1_BCn` | U48.5 |
| ☐ | 3 | 2A | **GND** | rail |
| ☐ | 4 | 2Y | n.c. |  |
| ☐ | 5 | 3A | **GND** | rail |
| ☐ | 6 | 3Y | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 4Y | n.c. |  |
| ☐ | 9 | 4A | **GND** | rail |
| ☐ | 10 | 5Y | n.c. |  |
| ☐ | 11 | 5A | **GND** | rail |
| ☐ | 12 | 6Y | n.c. |  |
| ☐ | 13 | 6A | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U46: 74HC86, D1 XOR

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D1A` † | U20.5, U44.1, U46.9, U47.4, U48.4, U49.4 |
| ☐ | 2 | 1B | `D1C` † | U21.5, U44.5, U46.5, U47.10, U48.2, U49.10 |
| ☐ | 3 | 1Y | `D1_AxC` | U47.2 |
| ☐ | 4 | 2A | `D1B` † | U20.9, U44.3, U46.10, U47.5, U48.1, U48.12 +1 more |
| ☐ | 5 | 2B | `D1C` † | U21.5, U44.5, U46.2, U47.10, U48.2, U49.10 |
| ☐ | 6 | 2Y | `D1_BxC` | U44.9 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D1_AxB` | U50.9 |
| ☐ | 9 | 3A | `D1A` † | U20.5, U44.1, U46.1, U47.4, U48.4, U49.4 |
| ☐ | 10 | 3B | `D1B` † | U20.9, U44.3, U46.4, U47.5, U48.1, U48.12 +1 more |
| ☐ | 11 | 4Y | n.c. |  |
| ☐ | 12 | 4A | **GND** | rail |
| ☐ | 13 | 4B | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U47: 74HC08, D1 AND (1)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D1_nB` | U44.4, U47.12, U49.5 |
| ☐ | 2 | 1B | `D1_AxC` | U46.3 |
| ☐ | 3 | 1Y | `D1_P` | U44.11, U49.12 |
| ☐ | 4 | 2A | `D1A` † | U20.5, U44.1, U46.1, U46.9, U48.4, U49.4 |
| ☐ | 5 | 2B | `D1B` † | U20.9, U44.3, U46.4, U46.10, U48.1, U48.12 +1 more |
| ☐ | 6 | 2Y | `D1_AB` | U47.9 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D1_ABC` | U49.13 |
| ☐ | 9 | 3A | `D1_AB` | U47.6 |
| ☐ | 10 | 3B | `D1C` † | U21.5, U44.5, U46.2, U46.5, U48.2, U49.10 |
| ☐ | 11 | 4Y | `D1_nBnC` | U50.4 |
| ☐ | 12 | 4A | `D1_nB` | U44.4, U47.1, U49.5 |
| ☐ | 13 | 4B | `D1_nC` | U44.6, U48.9, U48.13 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U48: 74HC08, D1 AND (2)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D1B` † | U20.9, U44.3, U46.4, U46.10, U47.5, U48.12 +1 more |
| ☐ | 2 | 1B | `D1C` † | U21.5, U44.5, U46.2, U46.5, U47.10, U49.10 |
| ☐ | 3 | 1Y | `D1_BC` | U45.1 |
| ☐ | 4 | 2A | `D1A` † | U20.5, U44.1, U46.1, U46.9, U47.4, U49.4 |
| ☐ | 5 | 2B | `D1_BCn` | U45.2 |
| ☐ | 6 | 2Y | `D1_ABCn` | U50.5 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D1_e` | DS1.1 |
| ☐ | 9 | 3A | `D1_nC` | U44.6, U47.13, U48.13 |
| ☐ | 10 | 3B | `D1_nAoB` | U50.3 |
| ☐ | 11 | 4Y | `D1_BnC` | U50.10 |
| ☐ | 12 | 4A | `D1B` † | U20.9, U44.3, U46.4, U46.10, U47.5, U48.1 +1 more |
| ☐ | 13 | 4B | `D1_nC` | U44.6, U47.13, U48.9 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U49: 74HC32, D1 OR (1)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D1_nA` | U44.2, U50.1 |
| ☐ | 2 | 1B | `D1_BxCn` | U44.8 |
| ☐ | 3 | 1Y | `D1_b` | DS1.6 |
| ☐ | 4 | 2A | `D1A` † | U20.5, U44.1, U46.1, U46.9, U47.4, U48.4 |
| ☐ | 5 | 2B | `D1_nB` | U44.4, U47.1, U47.12 |
| ☐ | 6 | 2Y | `D1_AonB` | U49.9 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D1_c` | DS1.4 |
| ☐ | 9 | 3A | `D1_AonB` | U49.6 |
| ☐ | 10 | 3B | `D1C` † | U21.5, U44.5, U46.2, U46.5, U47.10, U48.2 |
| ☐ | 11 | 4Y | `D1_Q` | U44.13 |
| ☐ | 12 | 4A | `D1_P` | U44.11, U47.3 |
| ☐ | 13 | 4B | `D1_ABC` | U47.8 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U50: 74HC32, D1 OR (2)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D1_nA` | U44.2, U49.1 |
| ☐ | 2 | 1B | `D1B` † | U20.9, U44.3, U46.4, U46.10, U47.5, U48.1 +1 more |
| ☐ | 3 | 1Y | `D1_nAoB` | U48.10 |
| ☐ | 4 | 2A | `D1_nBnC` | U47.11 |
| ☐ | 5 | 2B | `D1_ABCn` | U48.6 |
| ☐ | 6 | 2Y | `D1_f` | DS1.9 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D1_g` | DS1.10 |
| ☐ | 9 | 3A | `D1_AxB` | U46.8 |
| ☐ | 10 | 3B | `D1_BnC` | U48.11 |
| ☐ | 11 | 4Y | n.c. |  |
| ☐ | 12 | 4A | **GND** | rail |
| ☐ | 13 | 4B | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U51: 74HC04, D2 NOT (1)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `S6` † | U39.3, U43.5, U53.1, U53.9, U54.4, U55.4 +1 more |
| ☐ | 2 | 1Y | `D2_nA` | U56.1, U57.1 |
| ☐ | 3 | 2A | `S5` † | U39.8, U42.9, U53.4, U53.10, U54.5, U55.1 +2 more |
| ☐ | 4 | 2Y | `D2_nB` | U54.1, U54.12, U56.5 |
| ☐ | 5 | 3A | `S4` † | U39.10, U42.5, U53.2, U53.5, U54.10, U55.2 +1 more |
| ☐ | 6 | 3Y | `D2_nC` | U54.13, U55.9, U55.13 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 4Y | `D2_BxCn` | U56.2 |
| ☐ | 9 | 4A | `D2_BxC` | U53.6 |
| ☐ | 10 | 5Y | `D2_a` | DS2.7 |
| ☐ | 11 | 5A | `D2_P` | U54.3, U56.12 |
| ☐ | 12 | 6Y | `D2_d` | DS2.2 |
| ☐ | 13 | 6A | `D2_Q` | U56.11 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U52: 74HC04, D2 NOT (2)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D2_BC` | U55.3 |
| ☐ | 2 | 1Y | `D2_BCn` | U55.5 |
| ☐ | 3 | 2A | **GND** | rail |
| ☐ | 4 | 2Y | n.c. |  |
| ☐ | 5 | 3A | **GND** | rail |
| ☐ | 6 | 3Y | n.c. |  |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 4Y | n.c. |  |
| ☐ | 9 | 4A | **GND** | rail |
| ☐ | 10 | 5Y | n.c. |  |
| ☐ | 11 | 5A | **GND** | rail |
| ☐ | 12 | 6Y | n.c. |  |
| ☐ | 13 | 6A | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U53: 74HC86, D2 XOR

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `S6` † | U39.3, U43.5, U51.1, U53.9, U54.4, U55.4 +1 more |
| ☐ | 2 | 1B | `S4` † | U39.10, U42.5, U51.5, U53.5, U54.10, U55.2 +1 more |
| ☐ | 3 | 1Y | `D2_AxC` | U54.2 |
| ☐ | 4 | 2A | `S5` † | U39.8, U42.9, U51.3, U53.10, U54.5, U55.1 +2 more |
| ☐ | 5 | 2B | `S4` † | U39.10, U42.5, U51.5, U53.2, U54.10, U55.2 +1 more |
| ☐ | 6 | 2Y | `D2_BxC` | U51.9 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D2_AxB` | U57.9 |
| ☐ | 9 | 3A | `S6` † | U39.3, U43.5, U51.1, U53.1, U54.4, U55.4 +1 more |
| ☐ | 10 | 3B | `S5` † | U39.8, U42.9, U51.3, U53.4, U54.5, U55.1 +2 more |
| ☐ | 11 | 4Y | n.c. |  |
| ☐ | 12 | 4A | **GND** | rail |
| ☐ | 13 | 4B | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### U54: 74HC08, D2 AND (1)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D2_nB` | U51.4, U54.12, U56.5 |
| ☐ | 2 | 1B | `D2_AxC` | U53.3 |
| ☐ | 3 | 1Y | `D2_P` | U51.11, U56.12 |
| ☐ | 4 | 2A | `S6` † | U39.3, U43.5, U51.1, U53.1, U53.9, U55.4 +1 more |
| ☐ | 5 | 2B | `S5` † | U39.8, U42.9, U51.3, U53.4, U53.10, U55.1 +2 more |
| ☐ | 6 | 2Y | `D2_AB` | U54.9 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D2_ABC` | U56.13 |
| ☐ | 9 | 3A | `D2_AB` | U54.6 |
| ☐ | 10 | 3B | `S4` † | U39.10, U42.5, U51.5, U53.2, U53.5, U55.2 +1 more |
| ☐ | 11 | 4Y | `D2_nBnC` | U57.4 |
| ☐ | 12 | 4A | `D2_nB` | U51.4, U54.1, U56.5 |
| ☐ | 13 | 4B | `D2_nC` | U51.6, U55.9, U55.13 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U55: 74HC08, D2 AND (2)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `S5` † | U39.8, U42.9, U51.3, U53.4, U53.10, U54.5 +2 more |
| ☐ | 2 | 1B | `S4` † | U39.10, U42.5, U51.5, U53.2, U53.5, U54.10 +1 more |
| ☐ | 3 | 1Y | `D2_BC` | U52.1 |
| ☐ | 4 | 2A | `S6` † | U39.3, U43.5, U51.1, U53.1, U53.9, U54.4 +1 more |
| ☐ | 5 | 2B | `D2_BCn` | U52.2 |
| ☐ | 6 | 2Y | `D2_ABCn` | U57.5 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D2_e` | DS2.1 |
| ☐ | 9 | 3A | `D2_nC` | U51.6, U54.13, U55.13 |
| ☐ | 10 | 3B | `D2_nAoB` | U57.3 |
| ☐ | 11 | 4Y | `D2_BnC` | U57.10 |
| ☐ | 12 | 4A | `S5` † | U39.8, U42.9, U51.3, U53.4, U53.10, U54.5 +2 more |
| ☐ | 13 | 4B | `D2_nC` | U51.6, U54.13, U55.9 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U56: 74HC32, D2 OR (1)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D2_nA` | U51.2, U57.1 |
| ☐ | 2 | 1B | `D2_BxCn` | U51.8 |
| ☐ | 3 | 1Y | `D2_b` | DS2.6 |
| ☐ | 4 | 2A | `S6` † | U39.3, U43.5, U51.1, U53.1, U53.9, U54.4 +1 more |
| ☐ | 5 | 2B | `D2_nB` | U51.4, U54.1, U54.12 |
| ☐ | 6 | 2Y | `D2_AonB` | U56.9 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D2_c` | DS2.4 |
| ☐ | 9 | 3A | `D2_AonB` | U56.6 |
| ☐ | 10 | 3B | `S4` † | U39.10, U42.5, U51.5, U53.2, U53.5, U54.10 +1 more |
| ☐ | 11 | 4Y | `D2_Q` | U51.13 |
| ☐ | 12 | 4A | `D2_P` | U51.11, U54.3 |
| ☐ | 13 | 4B | `D2_ABC` | U54.8 |
| ☐ | 14 | VCC | **+5V** | rail |

#### U57: 74HC32, D2 OR (2)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | 1A | `D2_nA` | U51.2, U56.1 |
| ☐ | 2 | 1B | `S5` † | U39.8, U42.9, U51.3, U53.4, U53.10, U54.5 +2 more |
| ☐ | 3 | 1Y | `D2_nAoB` | U55.10 |
| ☐ | 4 | 2A | `D2_nBnC` | U54.11 |
| ☐ | 5 | 2B | `D2_ABCn` | U55.6 |
| ☐ | 6 | 2Y | `D2_f` | DS2.9 |
| ☐ | 7 | GND | **GND** | rail |
| ☐ | 8 | 3Y | `D2_g` | DS2.10 |
| ☐ | 9 | 3A | `D2_AxB` | U53.8 |
| ☐ | 10 | 3B | `D2_BnC` | U55.11 |
| ☐ | 11 | 4Y | n.c. |  |
| ☐ | 12 | 4A | **GND** | rail |
| ☐ | 13 | 4B | **GND** | rail |
| ☐ | 14 | VCC | **+5V** | rail |

#### DS1: 5161AS, Display 1 (current level)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | e | `D1_e` via resistor | U48.8 |
| ☐ | 2 | d | `D1_d` via resistor | U44.12 |
| ☐ | 3 | COM | **GND** | rail |
| ☐ | 4 | c | `D1_c` via resistor | U49.8 |
| ☐ | 5 | DP | `WAIT` via resistor | U4.8 |
| ☐ | 6 | b | `D1_b` via resistor | U49.3 |
| ☐ | 7 | a | `D1_a` via resistor | U44.10 |
| ☐ | 8 | COM | **GND** | rail |
| ☐ | 9 | f | `D1_f` via resistor | U50.6 |
| ☐ | 10 | g | `D1_g` via resistor | U50.8 |

#### DS2: 5161AS, Display 2 (average)

| ✓ | Pin | Name | Connect to | Also connected to |
|---|---|---|---|---|
| ☐ | 1 | e | `D2_e` via resistor | U55.8 |
| ☐ | 2 | d | `D2_d` via resistor | U51.12 |
| ☐ | 3 | COM | **GND** | rail |
| ☐ | 4 | c | `D2_c` via resistor | U56.8 |
| ☐ | 5 | DP | n.c. |  |
| ☐ | 6 | b | `D2_b` via resistor | U56.3 |
| ☐ | 7 | a | `D2_a` via resistor | U51.10 |
| ☐ | 8 | COM | **GND** | rail |
| ☐ | 9 | f | `D2_f` via resistor | U57.6 |
| ☐ | 10 | g | `D2_g` via resistor | U57.8 |


---

## Part 4: Viva defense, 15 questions Dr. Logee is likely to ask

> Answer in your own words; numbers are from our simulations and the schematic. Each team member should be able to answer every question.

**Q1. You call Feature 4 a "cascaded CIC". Prove it really is a 256-sample moving average.**
Stage 4A sums 16 samples: H_A(z) = (1/16)(1 − z⁻¹⁶)/(1 − z⁻¹). Stage 4B keeps a running sum S[m] = S[m−1] + y[m] − y[m−16] of the last 16 block values: H_B(z) = (1/16)(1 − z⁻²⁵⁶)/(1 − z⁻¹⁶). The (1 − z⁻¹⁶) factors cancel, so H(z) = (1 − z⁻²⁵⁶)/(256(1 − z⁻¹)) = (1/256)Σ z⁻ᵏ for k = 0 to 255. That is exactly a 256-tap moving average, read every 16 samples.
*Follow-up: "Why is that called integrator-comb?"* The 1/(1 − z⁻¹) part is the integrator (the accumulator) and (1 − z⁻ᴺ) is the comb (subtracting the delayed value).

**Q2. Why not use a Kalman filter? Where is your covariance update?**
For a constant signal with constant noise, the Kalman gain converges to a fixed K, so the steady-state Kalman filter is x̂ ← x̂ + K(z − x̂), an exponential moving average. A full Kalman filter needs a multiplier and a divider, which are not allowed. We modelled the EMA with K = 1/8 in 6-bit hardware (Fig. 3). Its noise is similar to ours (variance 1/240 vs 1/256), but it has infinite memory, so it is not "the average over T". The floor in (z − x̂)/8 also leaves it up to one level low (mean error −0.41 vs −0.01 for ours). It does need only 6 flip-flops against our 62, which is its real advantage.

**Q3. Why a low-pass filter and not a 50 Hz notch? Why third order?**
A twin-T notch needs three matched capacitors and drifts with tolerance. The grid itself moves (we measured 50.04 to 50.15 Hz), and a notch does nothing at 100 Hz lamp flicker. Our signal is below 0.5 Hz, so a low-pass removes both. The RC pole (15.9 Hz) adds 10 dB at 50 Hz and 16 dB at 100 Hz on top of the Sallen-Key: −70.2 dB at 50 Hz and −88.0 dB at 100 Hz in total, with a −60 dB/decade roll-off.

**Q4. Is there aliasing anywhere in your system?**
There are three sampling points. (a) The ADC is sampled by CLK_S and CLK_A at 13 to 140 Hz (CLK_S) and 0.18 to 0.86 Hz (CLK_A), after a filter that is already −60 dB at 50 Hz, so mains interference cannot alias down. (b) Decimation by 16 in stage 4A: every multiple of the block rate f_s/16 is a zero of the 256-tap average (zeros at k·f_s/256), so nothing folds onto DC. (c) A 64-point block averager samples only every T/64 and has a 0 dB alias image at 213 mHz (Fig. 3c), which is one reason we did not use it.

**Q5. Why Q = 0.5 in the Sallen-Key?**
With equal R and C the unity-gain Sallen-Key has Q = 0.5: two real poles, critically damped. A step in light produces no overshoot, so the filter can never show a level the light never reached. Overshoot would restart the stability timer. A Butterworth (Q = 0.707) would give about 4 % overshoot. The cost is a softer knee (−3 dB at 1.02 Hz), which does not matter for light.

**Q6. Why logarithmic thresholds?**
The eye responds to ratios (Weber–Fechner law), so equal steps in log(light) look equal. The LDR is roughly a power law, R ∝ lux^(−0.7). The ladder steps are about 1.5× apart, and with R201 = 1 k the 8 levels cover about 8 to 930 lux. There is also a hard reason: the LM358 output stops at about 3.5 V on 5 V. An equal 8 × 1 k ladder puts levels 6 and 7 at 3.75 V and 4.38 V, so they could never be displayed. Our top threshold is 3.07 V.

**Q7. Derive your hysteresis.**
V_FILT feeds IN+ through R_in = 10 k, and the output (0 V or 5 V through the 3.3 k pull-up) feeds back through R_f = 1 M. The switching points are V_on = V_TH(1 + R_in/R_f) and V_off = V_on − 5 V·R_in/R_f, giving ΔV = 50 mV. This is below the smallest gap between thresholds (110 mV). With 15 mV of noise on a threshold, hysteresis cuts level changes from 1435 to 14 in 20 s.

**Q8. How does the stability circuit decide that light is stable? Is there a race condition?**
XS holds the current sample and XP the previous one. Any difference (U13 XOR, U14 OR) clears the 12-bit counter. 4096 equal ticks in a row give DONE, which also stops the counter. The display register is loaded on the *falling* edge of CLK_S (CLK_DISP = NOT(CLK_S)·EN). That is half a period after XS, DIFF and the counter change on the rising edge, so there is no race. A Rev A rising-edge load could have latched a value that was still changing.

**Q9. How do you get 30 to 300 s from a 555 without a huge capacitor?**
Long 555 periods need a large C and a large R. Electrolytic leakage (µA) then becomes comparable to the charging current and the timing drifts. We run the 555 fast (7 to 76 ms, 1 µF film) and divide by 4096 with three 74LS161 counters: 28.7 to 312 s. The averager clock is divided by 16 (prescaler) × 16 (block) × 16 (window) = 4096: 295 to 1430 s, with the pot marked at 300 s and 900 s.

**Q10. Why do you add 8 before dividing by 16?**
Taking the top bits is floor(Σ/16), which is on average half an LSB low. Adding 8 (half of 16) first gives floor((Σ + 8)/16) = round(Σ/16). We do it in both stages: the block accumulator restarts at 8 (U27 OR gate on bit 3), and the running sum is preset to 8 (U41 PRE). Simulated mean error: −0.01 level, against −0.5 level without it.

**Q11. How do you subtract with a 74LS83, which only adds?**
Two's complement: X_new − X_old = X_new + NOT(X_old) + 1. U24 inverts X_old, U37 adds it with C0 = 1, and B4 = 1 is the sign extension of the inverted 3-bit word. The result is a 4-bit signed difference (−7 to +7). U38 and U39 add it to the 7-bit running sum, with DD3 (the sign) copied into the upper B inputs. The running sum always stays between 8 and 120, so 7 bits never overflow.

**Q12. What does Display 2 show right after AVG RESET?**
The delay line is cleared to 0 and S = 8, so Display 2 starts at 0 and rises toward the true value as the 16 blocks fill. It is correct after one full window. This is the honest behaviour of a moving average with empty history. The alternative, a block average, shows nothing new for a whole window either, and then freezes again.

**Q13. Isn't the fast-demo switch cheating?**
No. It removes the 1 µF capacitor so only the 10 nF one remains, and every period scales by exactly 1/100. The counters, the logic and the sample counts (4096, 256, 16) are identical, so the behaviour is the same, only faster. The brief limits the video to 8 minutes, and a real 900 s average would not fit.

**Q14. Why are there pull-up resistors between some chips?**
A 74LS output high level is guaranteed only at 2.7 V (typically about 3.4 V), while 74HC and CD4000 inputs need 3.5 V on a 5 V supply. A 4.7 k pull-up raises the high level to almost 5 V, and an LS output can still sink the extra 1 mA. Fourteen nets need this (marked †). In Proteus everything works without them because the digital models are ideal, but on the breadboard it would fail randomly.

**Q15. What is the frequency response and the delay of your averager?**
|H(f)| = |sin(256πf/f_s) / (256 sin(πf/f_s))|. The first zero is at f_s/256 = 1/T_avg (3.3 mHz for 300 s), the first sidelobe is −13.3 dB, and it is linear phase with a group delay of 127.5 samples ≈ T_avg/2 (150 s for 300 s). That is why a step needs about one window to show fully (236 s in Fig. 3, helped by the rounding).

**Bonus: "What would you improve?"** Replace the two 7-chip decoders with 74LS48 if allowed (saves 12 chips). Add a median-of-3 before the averager to remove single-sample spikes. Measure and calibrate the actual LDR curve for R201.

# ALII: Ambient Light Intensity Indicator, a discrete-logic DSP system

![Hardware](https://img.shields.io/badge/hardware-74LS%20%2F%2074HC%20discrete%20logic-1f63b4)
![Zero MCU](https://img.shields.io/badge/MCU-none%20(zero%20firmware)-2a9d5a)
![Verification](https://img.shields.io/badge/verification-gate--level%20netlist%20%7C%20Falstad%20%7C%20Proteus%20%7C%20Python-7a4bb0)
![Lab](https://img.shields.io/badge/lab-oscilloscope%20%2B%20FFT%20tested-d9822b)
![Revision](https://img.shields.io/badge/revision-B-555555)

An LDR-based light meter that shows the **current light level (0 to 7)** after it has been stable for an adjustable **30 to 300 s**, and the **average level over an adjustable 300 to 900 s window**. It uses **no microcontroller, no programmable logic, and no ADC, DAC or decoder IC**: only op-amps, comparators, 555 timers, gates, flip-flops, 74HC595 shift registers and 74LS83 adders.

| | |
|---|---|
| **Analog filter** | Buffered RC + Sallen-Key, 3rd order, **−70.2 dB at 50 Hz**, **−88.0 dB at 100 Hz** |
| **ADC** | 7-comparator flash ADC, log-spaced thresholds, **50 mV hysteresis**, about 8 to 930 lux |
| **Feature 3** | Stability hold, 4096-tick counter, **28.7 to 312 s**, on/off switch, DP "waiting" LED |
| **Feature 4** | **Two-stage cascaded CIC = exact 256-sample moving average**, unbiased rounding, updates every T/16 |
| **Size** | 57 ICs + 2 seven-segment displays, single 5 V supply (about 0.5 A) |

---

## 1. System architecture

```mermaid
flowchart LR
    LDR["LDR GL5528<br/>+ R201 1k"] --> RC["RC pre-filter<br/>15.9 Hz + buffer U1B"]
    RC --> SK["Sallen-Key LPF U1A<br/>1.59 Hz, Q = 0.5"]
    SK --> ADC["Log flash ADC<br/>7× LM339 + hysteresis"]
    ADC --> ENC["Gate encoder<br/>X2..X0"]
    ENC --> F3["Feature 3<br/>stability hold<br/>XOR + 12-bit counter"]
    ENC --> F4["Feature 4<br/>256-sample cascaded CIC"]
    F3 --> D1["Gate decoder<br/>Display 1 + DP"]
    F4 --> D2["Gate decoder<br/>Display 2"]
    C1["U7 555 + 3× 74LS161<br/>CLK_S, 30–300 s"] -.-> F3
    C2["U8 555 + ÷16<br/>CLK_A, 300–900 s"] -.-> F4
    RST["74HC14 power-on reset<br/>+ AVG RESET button"] -.-> F4
```

### The five stages (Rev B)
1. **Sensor and 3rd-order anti-aliasing filter.** GL5528 with R201 = 1 kΩ (sets the lux range). RC pre-filter 10 k/1 µF, **buffered by the spare LM358 half** so the stages do not load each other. Unity-gain Sallen-Key 10 k/10 µF (Q = 0.5, no overshoot).
2. **Logarithmic flash ADC.** E24 ladder (3.9k, 2.2k, 1.5k, 820, 560, 330, 220, 560 Ω) gives thresholds of 0.28, 0.39, 0.55, 0.83, 1.23, 1.98 and 3.07 V. All of them are below the 3.5 V LM358 ceiling, so all 8 levels are reachable; a linear ladder could never show 6 or 7. Each comparator has 10 k/1 M positive feedback (ΔV ≈ 49 mV; LTspice 48.9 mV). A gate thermometer-to-binary encoder produces X2..X0.
3. **Feature 3, stability hold.** The sample register and previous register feed an XOR/OR change detector that clears a 12-bit counter (3× 74LS161). At count 4095 (DONE) the counter stops, and the display register loads on the **falling** clock edge (race-free). The DP LED is lit while waiting. A switch and Q1 bypass the hold.
4. **Feature 4, cascaded CIC average.** A 16-sample block accumulator, preloaded with +8 for rounding, feeds a 3 × 16-stage 74HC595 delay line. A two's-complement comb gives `S += X_new − X_old`, and the running sum is preset to 8. Display 2 = ⌊S/16⌋. The AVG RESET button clears only this stage.
5. **Decoders and displays.** Two gate-level 0 to 7 seven-segment decoders (7 gate ICs each, no 7448/4511) drive 5161AS common-cathode displays through 330 Ω.

Clocks: two 555 timers with **1 µF film capacitors** and counter dividers (÷4096). A **fast-demo switch** removes the 1 µF capacitor, so every time constant becomes 100 times shorter and a full 900 s average fits into the 8-minute video.

---

## 2. Key equations

**Analog filter (Stage 1)**

$$
H(s)=\frac{1}{1+s/\omega_1}\cdot\frac{\omega_c^2}{s^2+\frac{\omega_c}{Q}s+\omega_c^2},\qquad
f_1=\frac{1}{2\pi\,10\,\mathrm{k}\Omega\cdot 1\,\mu\mathrm{F}}=15.9\ \mathrm{Hz},\quad
f_c=\frac{1}{2\pi\,10\,\mathrm{k}\Omega\cdot 10\,\mu\mathrm{F}}=1.59\ \mathrm{Hz},\quad Q=\tfrac12
$$

| Frequency | Sallen-Key only | Rev B (RC + buffer + SK) |
|---|---|---|
| −3 dB point | 1.02 Hz | 1.02 Hz |
| 50 Hz (mains) | −59.9 dB | **−70.2 dB** |
| 100 Hz (lamp flicker) | −71.9 dB | **−88.0 dB** |

**Hysteresis (Stage 2)**

$$
V_{on}=V_{TH}\left(1+\tfrac{R_{in}}{R_f}\right),\qquad \Delta V = 5\,\mathrm{V}\cdot\frac{R_{in}}{R_f}=5\cdot\frac{10\,\mathrm{k}}{1\,\mathrm{M}}\approx 50\ \mathrm{mV}
$$

**Cascaded CIC moving average (Stage 4)**

$$
H(z)=\underbrace{\frac{1}{16}\,\frac{1-z^{-16}}{1-z^{-1}}}_{\text{4A block sum}}\cdot\underbrace{\frac{1}{16}\,\frac{1-z^{-256}}{1-z^{-16}}}_{\text{4B comb}}
=\frac{1-z^{-256}}{256\,(1-z^{-1})}=\frac{1}{256}\sum_{k=0}^{255}z^{-k}
$$

Zeros sit at k/T_avg, and every multiple of the decimated rate is a zero, so the ÷16 decimation folds nothing onto DC. Rounding: ⌊(Σ+8)/16⌋ = round(Σ/16) in both stages.

**Timing**: `T = 0.693 (R_A + 2 R_B) C`

| Clock | R_A, R_B + pot, C | 555 period | Divider | Result | Fast demo |
|---|---|---|---|---|---|
| U7 (hold) | 4.7k, 2.7k + 50k, 1 µF | 7.0 to 76.3 ms | 4096 | **28.7 to 312 s** | 0.29 to 3.1 s |
| U8 (average) | 10k, 47k + 200k, 1 µF | 72 to 349 ms | 16 × 16 × 16 | **295 to 1430 s** | 3 to 14 s |

---

## 3. Why a cascaded CIC? (Fig. 3)

All three averagers were modelled with hardware-exact integer arithmetic on the same 3000 s noisy input (T_avg = 300 s, step at 700 s, headlight spike at 1850 s):

| | **Rev B cascaded CIC (ours)** | 64-sample block average | 1st-order IIR / steady-state Kalman, K = 1/8 |
|---|---|---|---|
| Display update | **every 18.75 s** | every 300 s (frozen in between) | every 18.75 s |
| Memory | **exactly the last 300 s** | exactly 300 s | infinite exponential tail |
| Step: time to new level | **236 s** | 499 s | 574 s |
| Mean error vs ideal average | **−0.01 level** | −0.37 | −0.41 (fixed-point floor bias) |
| RMS error | **0.38** | 0.42 | 0.43 |
| Stopband | −13 dB sidelobes, nulls at k/T | **0 dB alias at 213 mHz** | −11 dB floor |
| State flip-flops | 62 | ~18 | **6** |

The IIR filter's real advantage is size. It does not average over a defined window, and in 6-bit fixed point it settles up to one level low.

![Fig. 3](figures/fig3_average_compare.png)

---

## 4. Verification

| What | Tool | Revision | Result |
|---|---|---|---|
| Complete digital netlist (57 ICs) | `netlist/alii_sim.py` (gate-level, zero-delay) | **B** | ERC clean. Encoder 8/8 levels; both decoders 8/8 digits; hold rejects transients and accepts a change after 4097 ticks; bypass works; CIC equals the reference model on 40/40 blocks; AVG RESET gives S = 8 |
| Filter, ADC, averager, hold | `generate_dsp_plots.py` (Python models) | **B** | Figs. 1 to 4 |
| Analog filter, flash ADC, 555 clocks | LTspice XVII (`simulations/ltspice`) | **B** | Rev B: LTspice XVII verified (−70.25 dB @ 50 Hz, −88.00 dB @ 100 Hz, 48.9 mV hysteresis, 7.02 ms and 72.2 ms periods with 100x fast-demo) |
| Whole circuit, 8-sample moving average | Falstad (`rev_a_simulations/falstad`) | A | 228/228 automated checks passed |
| Display 1 + stability; 256-sample average | Proteus (`rev_a_simulations/proteus`) | A | Simulated with real IC models |
| 50 Hz interference reference | Lab oscilloscope + FFT | n/a | 50.04 to 50.15 Hz, about 4.8 Vpp (`figures/oscilloscope`) |
| Breadboard build | n/a | B | **Pending.** Follow `Breadboard_Wiring_and_Viva_Guide.md` |

> The schematic is drawn **from the same netlist file that is simulated**, so the drawn wiring is the simulated wiring.
> Rev B analog front end and clocks are verified in LTspice. The Rev B digital logic has not yet been re-entered in Proteus. Do that before recording the demo video.

![Fig. 1](figures/fig1_filter_bode.png)

---

## 5. Bill of materials (summary)

| Part | Qty | | Part | Qty |
|---|---|---|---|---|
| LM358 | 1 | | 74LS74 | 9 |
| LM339 | 2 | | 74LS161 | 5 |
| NE555 | 2 | | 74LS83 | 5 |
| 74HC04 | 5 | | 74LS08 | 3 |
| 74HC08 | 5 | | 74LS04 | 2 |
| 74HC32 | 5 | | 74LS86 / 74LS32 / 74LS273 | 1 / 1 / 1 |
| 74HC86 | 2 | | CD4075 | 1 |
| 74HC14 | 1 | | 74HC595 | 6 |
| **ICs total** | **57** | | 5161AS displays | 2 |

Also needed: GL5528 LDR, BC547, 2× 1N4148, pots 50 k and 200 k, 2 SPST + 1 SPDT switches, a push button, 14 pull-ups of 4.7 k, 15 segment/DP resistors, a 1 % ladder, film timing capacitors, and one 100 nF per IC. The full list is on sheet 1 of the schematic.

---

## 6. Repository layout

```
ALII-Discrete-DSP-System/
├── README.md
├── ALII_Master_Schematic.pdf / .tex          6 A3 sheets, pin-level (circuitikz)
├── ALII_Final_Report.pdf / .tex              project report (5 pages)
├── Breadboard_Wiring_and_Viva_Guide.md       build order, IC-by-IC checklist, 15 viva Q&As
├── generate_dsp_plots.py                     makes figures/fig1..fig4
├── figures/
│   ├── fig1_filter_bode.*  fig2_log_adc.*  fig3_average_compare.*  fig4_stability_hold.*
│   └── oscilloscope/                         lab captures (PNG) + scope_grid.png
├── netlist/
│   ├── alii_netlist.py                       single source of truth (57 ICs)
│   ├── alii_sim.py                           gate-level simulator + ERC
│   ├── gen_schematic.py                      netlist -> ALII_Master_Schematic.tex
│   ├── gen_wiring_guide.py, guide_template.md
└── rev_a_simulations/                        earlier verified models
    ├── falstad/   (circuit + 228-check verification log)
    ├── proteus/   (display 1 / stability, 8- and 256-sample averages)
    └── exports/   (SVG exports of the Proteus sheets)
```

## 7. Rebuild everything

```bash
python netlist/alii_sim.py            # expect: RESULT: ALL PASS
python netlist/gen_schematic.py       # rewrites ALII_Master_Schematic.tex
python netlist/gen_wiring_guide.py    # rewrites the wiring guide tables
python generate_dsp_plots.py          # rewrites figures/
pdflatex ALII_Master_Schematic.tex
pdflatex ALII_Final_Report.tex && pdflatex ALII_Final_Report.tex
```

Requirements: Python 3 with numpy and matplotlib; a LaTeX distribution with circuitikz.

---
*EE DSP hardware project. Rev B, November 2026.*

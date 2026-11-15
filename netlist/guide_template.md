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

<!-- IC_TABLES -->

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

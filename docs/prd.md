# PRD — ALII: Ambient Light Intensity Indicator (Rev B)

**Status:** Reverse-engineered, 2026-11-19 (from README, report, netlist and simulations). Deadline 2026-11-27.

## 1. Problem / brief
Build a light meter for the EE DSP hardware project that:
1. Removes 50–100 Hz interference with an analog filter.
2. Shows the LDR light level as 0–7 on a seven-segment display.
3. **Feature 3:** holds the displayed level until it has been stable for 30–300 s (potentiometer) with an on/off switch.
4. **Feature 4:** shows on a second display the average level over a 300–900 s window (potentiometer), with a reset button.

Constraints: no programmable ICs and no ICs that perform a complete task; gates, flip-flops, op-amps, comparators, 555s allowed.
Dr. Logee explicitly approved `74HC595` and `74LS83`. `74LS48`/`CD4511` only as an optional breadboard space-saver if approved.

## 2. Users
The project group (build, demo video, viva) and the examiner (Dr. Logee).

## 3. As-built solution
| Stage | Implementation | Key numbers |
|---|---|---|
| 1 Sensor + filter | GL5528 + R201 1 k; RC 10 k/1 µF buffered by LM358 half; unity-gain Sallen-Key 10 k/10 µF, Q = 0.5 | −3 dB 1.02 Hz; −70.2 dB @ 50 Hz; −88.0 dB @ 100 Hz |
| 2 Log flash ADC | 7× LM339 comparators, E24 log ladder, 10 k/1 M hysteresis, gate thermometer→binary encoder | thresholds 0.28–3.07 V; ΔV ≈ 50 mV; ~8–930 lux |
| 3 Stability hold | sample + previous registers, XOR/OR change detector, 12-bit counter (3× 74LS161), falling-edge display load, DP "waiting" LED, bypass switch + Q1 | 28.7–312 s |
| 4 Cascaded CIC average | 16-sample block accumulator (+8 rounding) → 3×16-stage 74HC595 delay line → two's-complement comb, S preset 8, Display = ⌊S/16⌋, AVG RESET | exact 256-sample MA, updates every T/16, 295–1430 s |
| 5 Decoders + displays | two gate-level 0–7 seven-segment decoders (7 ICs each), 5161AS CC, 330 Ω | — |
| Clocks | U7 555 + ÷4096 (hold), U8 555 + ÷16×16×16 (average), 1 µF film caps, fast-demo switch ÷100 | — |
| Reset | 74HC14 power-on reset + AVG RESET button | — |

Size: 57 ICs + 2 displays, 5 V ≈ 0.5 A.

## 4. Deliverables (exist)
`ALII_Master_Schematic.pdf/.tex`, `ALII_Fully_Wired_Schematics.pdf`, `ALII_Final_Report.pdf/.tex`,
`Breadboard_Wiring_and_Viva_Guide.md`, `ALII_Complete_Zero_to_Pro_Guide.md`, `figures/`, `netlist/`, `rev_a_simulations/`.

## 5. Acceptance / verification
- Digital Rev B: `python netlist/alii_sim.py` → ERC clean, encoder 8/8, decoders 8/8, hold behaviour, CIC = reference on 40/40 blocks, AVG RESET → S = 8, **RESULT: ALL PASS**. ✅
- Analog/DSP models: `generate_dsp_plots.py` figures 1–4. ✅
- Rev A: Falstad 228/228; Proteus display-1/stability and 256-sample average. ✅
- Rev B in Proteus and SPICE. ❌ pending
- Breadboard build working end-to-end. ❌ pending
- Demo video (fast-demo mode, ≤ 8 min) and viva. ❌ pending

## 6. Known gaps / risks
- LDR lux curve and R201/pots need calibration on the real part.
- 57 ICs is a large breadboard build (wiring errors, supply decoupling).
- After AVG RESET, Display 2 needs one full window to become valid.
- LDR response time and temperature drift not modelled.
- `alii_sim.py` is zero-delay: it does not catch propagation-delay races.

## 7. Open questions
- TBD — question for user: group member names / index numbers for `\teammembers` in the report.
- TBD — question for user: will Dr. Logee allow `CD4511`/`74LS48` on the breadboard?
- TBD — question for user: exact demo/viva format and whether a breadboard demo is mandatory by 11-27.

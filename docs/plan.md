# Plan — ALII Rev B

Deadline: **2026-11-27**. Current milestone: Rev B in Proteus / SPICE before the demo video.

## Done so far
- [x] Rev A: whole circuit with 8-sample moving average in Falstad — 228/228 automated checks.
- [x] Rev A: Proteus models (display 1 + stability, 8- and 256-sample averages).
- [x] Lab: 50 Hz interference measured on oscilloscope + FFT (50.04–50.15 Hz, ~4.8 Vpp).
- [x] Rev B design: buffered 3rd-order filter, log ADC with hysteresis, 12-bit hold, cascaded CIC.
- [x] Rev B netlist (`netlist/alii_netlist.py`, 57 ICs) + gate-level sim — ERC clean, ALL PASS.
- [x] Generated schematic, wiring guide, report, DSP figures (commit `1d61207`).
- [x] Zero-to-Pro guide and fully wired schematics PDF.
- [x] Claude onboarding docs (this file, `CLAUDE.md`, `prd.md`, `decisions.md`).

## Next up (vertical slices, each with its check)
- [x] **1. SPICE sim of the analog front end** (LTspice: LDR model, RC + buffer, Sallen-Key, ladder + 7 comparators with hysteresis).
  Verify: |H| ≈ −70 dB @ 50 Hz and ≈ −88 dB @ 100 Hz; −3 dB ≈ 1.0 Hz; 7 thresholds within ±2 % of 0.28…3.07 V; ΔV ≈ 50 mV.
  Result (2026-11-19, `simulations/ltspice/`): −70.25 dB @ 50 Hz, −88.00 dB @ 100 Hz, f₋₃dB = 1.021 Hz;
  rising trip points 0.279/0.389/0.554/0.834/1.245/1.996/3.097 V (−0.4 % … +1.2 %); hysteresis 48.8–48.9 mV.
  Ladder (static): 0.2775/0.3865/0.5501/0.8276/1.2339/1.9772/3.0674 V (exact match to hand calculation).
  Limits: ideal buffers (no LM358 model or 3.5 V ceiling), behavioural comparator, LDR not modelled.
- [x] **2. SPICE sim of the two 555 clocks** incl. fast-demo switch.
  Verify: U7 7.0–76.3 ms, U8 72–349 ms; fast-demo ≈ ÷100.
  Result (2026-11-19, LTspice NE555 model): U7 7.02–76.52 ms (×4096 → 28.8–313 s), fast 70.3 µs (99.8×);
  U8 72.23–350.05 ms (×4096 → 296–1434 s), fast 721 µs (100.1×). Fast-demo checked at min pot only.
- [ ] **3. Re-enter Rev B digital in Proteus** (encoder, Feature 3, Feature 4, decoders).
  Verify: Display 1 hold and Display 2 average match `alii_sim.py` for the same input sequence; AVG RESET → 0.
- [ ] **4. Fill in `\teammembers` on line 20 of `ALII_Final_Report.tex` and recompile.**
  Verify: names/index numbers appear on page 1 of `ALII_Final_Report.pdf`.
- [ ] **5. Update README/report verification table** with Rev B Proteus/SPICE results.
  Verify: tables say Rev B for those rows; PDFs recompile without errors.
- [ ] **6. Breadboard bring-up** stage by stage using `Breadboard_Wiring_and_Viva_Guide.md`.
  Verify: per-stage checklist in the guide (filter on scope, ADC levels 0–7, hold timing, average after one window).
- [ ] **7. Demo video** in fast-demo mode (≤ 8 min, full 900 s window shown).
- [ ] **8. Viva prep** — rehearse the Q&A in both guides.

## Later / optional
- [ ] Ask Dr. Logee whether `CD4511`/`74LS48` may replace the gate decoders on the breadboard (saves ~12 chips).

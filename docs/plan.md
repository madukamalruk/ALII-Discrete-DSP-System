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
  Detailed outline below ("Step 3 detail").

### Step 3 detail — Proteus Rev B re-entry
Rev A projects stay untouched in `rev_a_simulations/proteus/` (evidence for the Rev A rows).
Work on copies in `rev_b_simulations/proteus/`. **Use the same reference designators as `alii_netlist.py`** (U16, U27, …)
so `compare_proteus.py` can match parts.

Rev A content (part types only; the DSN is binary): `display1_stability` = 74LS74, 74LS86, 4082, 4075, 74LS161, 555,
7SEG-BCD (decoder inside the model). `sample256_moving_average` = 74LS83, 74LS74, 74HC595, 74LS273, 74LS161, 4× 7448.

**3a. `display1_stability` → Feature 3 + Display 1**
- [ ] 12-bit hold counter U16–U18 (74LS161): CLK = `CLK_S`; ~CLR = `CNT_CLRn`; ~LOAD high; A–D = GND;
      ENT chain +5V → `RCO_1` → `RCO_2`; U18 RCO = `DONE`; ENP (all three) = `DONE_n`. Remove the Rev A 4082 count detector.
- [ ] Change detector: U13 74LS86 `DF = XS ⊕ XP`; U14 CD4075 `DIFF`, `CLRQ = DIFF|RST_S`, `EN = DONE|BYPASS`;
      U15 74LS04 → `CNT_CLRn`, `CLK_Sn`, `DONE_n`.
- [ ] Falling-edge display load: U19 74LS08 `CLK_DISP = CLK_Sn·EN` → U20/U21 (`D1A..D1C ← XS2..XS0`); DP = `WAIT = ¬EN`.
- [ ] Replace 7SEG-BCD with common-cathode display + gate decoder U44–U50 + 330 Ω.
- [ ] Stimulus: 7 LOGICSTATEs on C1–C7 → encoder U4–U6; `CLK_S` from DCLOCK at fast-demo period (~70 µs); reset logicstate.

**3b. `sample256_moving_average` → Feature 4 + Display 2**
- [ ] Timing: U22 ÷16 (`CLK_A` = QD); U23 block counter, RCO = `BLK_END`.
- [ ] +8 block preload: adders U28/U29 → U30 74LS273 (CLK `CLK_A`, ~CLR `RSTn_C`);
      U25/U26 `G0-2,G4-6 = P·BLK_ENDn`; U27 **`G3 = P3 | BLK_END`**.
- [ ] Dump clock: U25 `DCLK = BLK_END·CLK_An`.
- [ ] Delay line: 6× 74HC595, chains `P6→XD2→XO2`, `P5→XD1→XO1`, `P4→XD0→XO0` via QH'; SRCLK = RCLK = `DCLK`; ~SRCLR = `RSTn_D`.
- [ ] Comb: U37 `DD = P − XO` (inverted XO, C0 = 1, DD3 = sign); U38/U39 running sum, DD3 on all U39 B inputs.
- [ ] Running register U40–U43; **U41 bit 3: CLR = +5V, PRE = `RSTn_C`** → reset gives S = 8.
- [ ] Delete the four 7448s; `S6..S4` → gate decoder U51–U57. AVG RESET: `POR_A` → U9 74HC14 → `RSTn_C/D`. `CLK_555A` from DCLOCK.

**3c. Verification (all three must pass)**
- [ ] **Structural:** export each Proteus netlist (Tango format) →
      `python netlist/compare_proteus.py <export> --scope f3|f4` → `RESULT: MATCH` (no missing / split / merged nets).
- [ ] **Behavioural:** `python netlist/gen_vectors.py` writes the stimulus + expected-display tables to `rev_b_simulations/vectors/`.
      F3: settle 3 (DP off after 4096 ticks); 300-tick jump to 6 ignored (DP on); 5 not shown at tick 4000, shown by ~4097; bypass follows at once.
      F4: 40-block sequence → expected `[0,0,0,1,…,6]`; AVG RESET → display 0. Both decoders 0–7.
- [ ] **Evidence:** projects, netlist exports, compare output and screenshots saved in `rev_b_simulations/proteus/`;
      README/report Proteus row updated to Rev B (that is Step 5).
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

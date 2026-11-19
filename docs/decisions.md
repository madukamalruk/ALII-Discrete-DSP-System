# Decision log — ALII

Entries marked *inferred* were reconstructed from the code, README and report on 2026-11-19.

## D1 — No MCU or programmable logic; discrete gates only (*inferred*, from brief)
The brief bans programmable ICs and ICs that perform a whole task. Everything is op-amps, comparators, 555s, gates, flip-flops, shift registers and adders.

## D2 — Lecturer-approved ICs (confirmed by user, 2026-11-19)
Dr. Logee **explicitly approved `74HC595`** (delay line) and **`74LS83`** (adders/comb).
`74LS48` / `CD4511` are **not** in the design. They are only an optional breadboard space-saver (~12 chips fewer) **if Dr. Logee approves**; default remains gate-level decoders.

## D3 — Gate-level 0–7 seven-segment decoders (*inferred*)
Follows from D1/D2: a BCD-to-7-segment IC "performs a task". Two decoders of 7 gate ICs each, K-map minimised.

## D4 — Logarithmic ADC ladder instead of linear (*inferred*)
LDR resistance is roughly log in lux, and LM358 output tops out ≈ 3.5 V on 5 V. A linear ladder could never reach levels 6–7; E24 log ladder puts all 7 thresholds (0.28–3.07 V) below the ceiling. 10 k/1 M hysteresis (≈ 50 mV) stops flicker at boundaries.

## D5 — Buffered RC + Sallen-Key (3rd order) anti-aliasing filter (*inferred*)
Sallen-Key alone gave −59.9 dB @ 50 Hz. Adding a 15.9 Hz RC pre-filter, buffered by the spare LM358 half so the stages don't load each other, gives −70.2 dB @ 50 Hz and −88.0 dB @ 100 Hz. Q = 0.5 → no overshoot.

## D6 — Two-stage cascaded CIC = exact 256-sample moving average (*inferred*)
Compared (hardware-exact integer models, Fig. 3) against a 64-sample block average and a 1st-order IIR/Kalman (K = 1/8):
CIC updates every T/16, has exactly the last-window memory, fastest step response (236 s), ~zero bias (−0.01 level) and lowest RMS error. Cost: 62 state flip-flops vs 6 for IIR. +8 preload gives unbiased rounding.

## D7 — Display register loads on the falling clock edge (*inferred*)
Avoids a race with the counter/registers that update on the rising edge.

## D8 — 1 µF film timing capacitors + fast-demo switch (*inferred*)
Film caps for stable 555 periods; the switch makes all time constants ~100× shorter so a 900 s average fits in the 8-minute video.

## D9 — Netlist as the single source of truth (*inferred*)
`netlist/alii_netlist.py` drives the simulator, the schematic `.tex` and the wiring guide, so the drawn wiring equals the simulated wiring.

## D10 — Keep 74LS161 counters (*inferred*, from report)
Only counter IC kept, because it was already used and verified in Rev A simulations.
